"""Tests fuer tools/cal_mirror.py (ohne Netz: Fake-Quelle/-Ziel, http_json gemockt)."""
import datetime as dt
import importlib.util
import io
import re
import sys
import urllib.error
from email.message import Message
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

spec = importlib.util.spec_from_file_location(
    "cal_mirror", Path(__file__).parent.parent / "tools" / "cal_mirror.py")
cm = importlib.util.module_from_spec(spec)
sys.modules["cal_mirror"] = cm
spec.loader.exec_module(cm)

TZ = ZoneInfo("Europe/Vienna")
NOW = dt.datetime(2026, 12, 7, 12, 0, tzinfo=dt.timezone.utc)


def ev(i="A", s="2026-12-08T09:00:00.0000000", e="2026-12-08T10:00:00.0000000", **kw):
    base = {"id": i, "isCancelled": False, "showAs": "busy", "isAllDay": False,
            "start": {"dateTime": s, "timeZone": "UTC"}, "end": {"dateTime": e, "timeZone": "UTC"},
            "responseStatus": {"response": "accepted"},
            "subject": "GEHEIM", "onlineMeeting": {"joinUrl": "https://teams"}, "attendees": [1]}
    return {**base, **kw}


class FakeSrc:
    def __init__(self, *rounds):
        self.rounds, self.calls = list(rounds), []

    def fetch(self, link, start, end):
        self.calls.append(link)
        r = self.rounds.pop(0)
        if r == "EXPIRED":
            raise cm.DeltaExpired()
        return r, f"delta{len(self.calls)}"


class FakeTgt:
    def __init__(self):
        self.items, self.writes = {}, 0

    def upsert(self, tid, body):
        self.items[tid] = body
        self.writes += 1

    def delete(self, tid):
        self.items.pop(tid, None)

    def list_marked(self):
        return [(t, b["extendedProperties"]["private"]["nexusSrc"]) for t, b in self.items.items()]


@pytest.fixture
def store(tmp_path):
    return cm.Store(tmp_path / "c.db")


def test_block_has_no_private_data():
    b = cm.to_block(ev(), TZ)
    txt = str(b)
    assert b["summary"] == "Beschäftigt" and "GEHEIM" not in txt and "teams" not in txt
    assert "attendees" not in b and b["start"] == {"dateTime": "2026-12-08T09:00:00Z"}


@pytest.mark.parametrize("kw", [{"isCancelled": True}, {"showAs": "free"},
                                {"responseStatus": {"response": "declined"}}])
def test_skip_rules(kw):
    assert cm.to_block(ev(**kw), TZ) is None


def test_allday_local_dates():
    b = cm.to_block(ev(isAllDay=True, s="2026-12-07T23:00:00.0000000", e="2026-12-08T23:00:00.0000000"), TZ)
    assert b["start"] == {"date": "2026-12-08"} and b["end"] == {"date": "2026-12-09"}


def test_target_id_valid_google_charset():
    assert re.fullmatch(r"[a-v0-9]{5,1024}", cm.target_id("AAMk-xyz/ÄÖ=="))


def test_idempotent_second_run_skips(store):
    src, tgt = FakeSrc([ev()], [ev()]), FakeTgt()
    s1 = cm.run_sync(src, tgt, store, TZ, NOW)
    s2 = cm.run_sync(src, tgt, store, TZ, NOW)
    assert (s1.upserted, s2.upserted, s2.skipped) == (1, 0, 1) and tgt.writes == 1
    assert src.calls == [None, "delta1"]            # 2. Lauf inkrementell


def test_update_cancel_and_removed(store):
    src = FakeSrc([ev("A"), ev("B")],
                  [ev("A", e="2026-12-08T11:00:00.0000000"), ev("B", isCancelled=True)],
                  [{"id": "A", "@removed": {"reason": "deleted"}}])
    tgt = FakeTgt()
    cm.run_sync(src, tgt, store, TZ, NOW)
    assert len(tgt.items) == 2
    cm.run_sync(src, tgt, store, TZ, NOW)
    assert list(tgt.items) == [cm.target_id("A")]
    assert tgt.items[cm.target_id("A")]["end"]["dateTime"] == "2026-12-08T11:00:00Z"
    cm.run_sync(src, tgt, store, TZ, NOW)
    assert tgt.items == {}


def test_full_resync_removes_orphans(store):
    tgt = FakeTgt()
    tgt.upsert("nvdead", {"extendedProperties": {"private": {"nexusSrc": "GONE"}}})
    st = cm.run_sync(FakeSrc([ev("A")]), tgt, store, TZ, NOW)
    assert st.orphans == 1 and list(tgt.items) == [cm.target_id("A")]


def test_delta_expired_falls_back_to_full(store):
    src, tgt = FakeSrc([ev("A")], "EXPIRED", [ev("A")]), FakeTgt()
    cm.run_sync(src, tgt, store, TZ, NOW)
    cm.run_sync(src, tgt, store, TZ, NOW)
    assert src.calls == [None, "delta1", None]


def test_window_rebase_after_7_days(store):
    src, tgt = FakeSrc([ev("A")], [ev("A")]), FakeTgt()
    cm.run_sync(src, tgt, store, TZ, NOW)
    cm.run_sync(src, tgt, store, TZ, NOW + dt.timedelta(days=8))
    assert src.calls == [None, None]


def test_dry_run_changes_nothing(store):
    tgt = FakeTgt()
    st = cm.run_sync(FakeSrc([ev()]), tgt, store, TZ, NOW, dry=True)
    assert st.upserted == 1 and tgt.items == {} and store.get_fp("A") is None


def test_google_409_falls_back_to_put(monkeypatch):
    calls = []

    def fake(method, url, token, body=None, headers=None, retries=5):
        calls.append(method)
        if method == "POST":
            raise cm.HttpError(409, "exists")
    monkeypatch.setattr(cm, "http_json", fake)
    cm.GoogleTarget(lambda: "t", "cal@x").upsert("nvabc", {"summary": "x"})
    assert calls == ["POST", "PUT"]


def test_allday_floating_midnight_keeps_date():
    """Graph etikettiert Ganztags-Mitternacht als UTC; auch westlich von UTC kein Tagesversatz."""
    e = ev(isAllDay=True, s="2026-12-08T00:00:00.0000000", e="2026-12-09T00:00:00.0000000")
    for tz in (TZ, ZoneInfo("America/New_York")):
        b = cm.to_block(e, tz)
        assert (b["start"], b["end"]) == ({"date": "2026-12-08"}, {"date": "2026-12-09"})


def graph_pages(monkeypatch, *pages):
    """http_json durch eine Antwortfolge ersetzen; gibt die Liste der URLs zurueck."""
    urls, queue = [], list(pages)

    def fake(method, url, token, body=None, headers=None, retries=5):
        urls.append(url)
        r = queue.pop(0)
        if isinstance(r, Exception):
            raise r
        return r
    monkeypatch.setattr(cm, "http_json", fake)
    return urls


def occ(i, **kw):
    """Serientermin, wie ihn delta liefert: nur Zeiten + Verweis auf den Master."""
    e = ev(i, type="occurrence", seriesMasterId="M", **kw)
    return {k: v for k, v in e.items() if k in {"id", "type", "seriesMasterId", "start", "end", *kw}}


def test_delta_url_has_no_select(monkeypatch):
    urls = graph_pages(monkeypatch, {"value": [], "@odata.deltaLink": "D"})
    cm.GraphSource(lambda: "t").fetch(None, NOW, NOW)
    assert "select" not in urls[0] and "startDateTime=" in urls[0]


def test_series_inherits_from_master_on_later_page(monkeypatch, store):
    master = ev("M", type="seriesMaster", showAs="free")
    graph_pages(monkeypatch, {"value": [occ("O1"), occ("O2", showAs="busy")], "@odata.nextLink": "N"},
                {"value": [master], "@odata.deltaLink": "D"})
    tgt = FakeTgt()
    cm.run_sync(cm.GraphSource(lambda: "t"), tgt, store, TZ, NOW)
    assert list(tgt.items) == [cm.target_id("O2")]      # O1 erbt "free", Master nie gespiegelt


def test_series_master_fetched_once_when_missing(monkeypatch):
    urls = graph_pages(monkeypatch, {"value": [occ("O1"), occ("O2")], "@odata.deltaLink": "D"},
                       {"id": "M", "showAs": "oof", "isAllDay": True})
    events, _ = cm.GraphSource(lambda: "t").fetch("L", NOW, NOW)
    assert [(e["showAs"], e["isAllDay"]) for e in events] == [("oof", True)] * 2 and len(urls) == 2


def test_full_resync_restores_missing_target_blocks(store):
    """Fingerprint bekannt, Block am Ziel weg (z. B. neuer Zielkalender) -> neu anlegen."""
    src = FakeSrc([ev("A")], [ev("A")])
    cm.run_sync(src, FakeTgt(), store, TZ, NOW)
    empty = FakeTgt()
    cm.run_sync(src, empty, store, TZ, NOW + dt.timedelta(days=8))
    assert list(empty.items) == [cm.target_id("A")]


def test_full_resync_removes_declined_after_db_loss(tmp_path):
    tgt = FakeTgt()
    cm.run_sync(FakeSrc([ev("A")]), tgt, cm.Store(tmp_path / "1.db"), TZ, NOW)
    declined = ev("A", responseStatus={"response": "declined"})
    st = cm.run_sync(FakeSrc([declined]), tgt, cm.Store(tmp_path / "2.db"), TZ, NOW)
    assert tgt.items == {} and st.orphans == 1


@pytest.mark.parametrize("cid", ["primary", "user@example.org"])
def test_primary_calendar_rejected(monkeypatch, cid):
    monkeypatch.setenv("GOOGLE_CALENDAR_ID", cid)
    with pytest.raises(SystemExit) as e:
        cm.cmd_run(True)
    assert e.value.code == 2


def http_error(code, body=b"", retry_after=None):
    hdr = Message()
    if retry_after:
        hdr["Retry-After"] = retry_after
    return urllib.error.HTTPError("u", code, "x", hdr, io.BytesIO(body))


@pytest.mark.parametrize("err", [
    (429, b"", "3"), (503, b"", "Wed, 09 Dec 2026 07:28:00 GMT"), (500, b"", None),
    (403, b'{"reason": "rateLimitExceeded"}', None), (403, b'{"reason": "userRateLimitExceeded"}', None)])
def test_http_retries_transient_errors(monkeypatch, err):
    queue, sleeps = [http_error(*err), io.BytesIO(b'{"ok": 1}')], []

    def fake(req, timeout):
        r = queue.pop(0)
        if isinstance(r, Exception):
            raise r
        return r
    monkeypatch.setattr(cm.urllib.request, "urlopen", fake)
    monkeypatch.setattr(cm.time, "sleep", sleeps.append)
    assert cm.http_json("GET", "https://x", "t") == {"ok": 1} and len(sleeps) == 1


def test_http_403_forbidden_is_not_retried(monkeypatch):
    def fake(req, timeout):
        raise http_error(403, b'{"reason": "forbidden"}')
    monkeypatch.setattr(cm.urllib.request, "urlopen", fake)
    with pytest.raises(cm.HttpError):
        cm.http_json("GET", "https://x", "t")
