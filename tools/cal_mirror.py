#!/usr/bin/env python3
"""cal_mirror.py — Phase 2: EINSEITIGE Busy-Block-Spiegelung  M365 (Graph) -> Google Calendar.

Warum einseitig/Busy-Block (Peer-Review 2026-11-23): Teams-Meetings, iTIP-Antworten, UID und
Serienausnahmen sind an den Organizer-Server gebunden. Die Kopie enthaelt deshalb nur
"Beschaeftigt" (Zeitraum), KEINE Teilnehmer, KEINEN Teams-Link, KEINE Einladungen.
Schreiben nur in einen eigenen Ziel-Kalender (nie Primary). Richtung Google -> M365 gibt es nicht.

Idempotenz: Ziel-Event-ID = "nv" + sha1(graph_id) (deterministisch) -> Wiederholung/Absturz
erzeugt keine Duplikate. Fingerprint-Tabelle (SQLite, lokal!) vermeidet unnoetige Updates.
Inkrementell ueber Graph calendarView/delta; Reset (HTTP 410) oder abgelaufenes Fenster
-> Voll-Resync mit Aufraeumen verwaister Ziel-Events.

Befehle:  login-graph | login-google | status | run [--dry-run]
Env: NEXUS_WORK_DIR, NEXUS_CAL_DB, GRAPH_CLIENT_ID, GRAPH_TENANT (default "organizations"),
     GRAPH_TOKEN_CACHE, GOOGLE_TOKEN_FILE, GOOGLE_CALENDAR_ID, NEXUS_CAL_TZ (default Europe/Vienna),
     NEXUS_HEARTBEAT_URL (optional). Abhaengigkeiten: stdlib; `msal` (Graph-Login),
     `google-auth-oauthlib` nur fuer login-google; tzdata unter Windows.
Exit: 0 ok | 1 Fehler | 2 Config | 4 Auth
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable
from zoneinfo import ZoneInfo

GRAPH = "https://graph.microsoft.com/v1.0"
GCAL = "https://www.googleapis.com/calendar/v3/calendars"
MARK = ("nexus", "cal_mirror_v1")
WINDOW_PAST_D, WINDOW_FUTURE_D, REBASE_D = 7, 90, 7
SKIP_SHOWAS = {"free", "workingElsewhere"}
GCAL_SECONDARY = "@group.calendar.google.com"   # Suffix eigener (nicht primaerer) Kalender
RETRY_STATUS = {429, 500, 502, 503, 504}
# calendarView/delta liefert diese Felder bei Serienterminen u. U. nur am seriesMaster
INHERIT = ("showAs", "isAllDay", "isCancelled", "responseStatus")


class HttpError(Exception):
    def __init__(self, status: int, body: str) -> None:
        super().__init__(f"HTTP {status}: {body[:300]}")
        self.status, self.body = status, body


class AuthError(Exception):
    pass


class DeltaExpired(Exception):
    pass


def retry_delay(retry_after: str | None, attempt: int) -> float:
    """Wartezeit in s: Retry-After (Sekunden), sonst exponentiell; max. 120 s."""
    try:
        return min(max(float(retry_after or ""), 0.0), 120.0)
    except ValueError:                              # fehlt oder HTTP-Datum
        return min(2.0 ** attempt, 120.0)


def http_json(method: str, url: str, token: str, body: Any = None,
              headers: dict[str, str] | None = None, retries: int = 5) -> Any:
    """JSON-HTTP mit Retry fuer 429/5xx und Google-403-Ratenlimit. Gibt None bei 204 zurueck."""
    data = json.dumps(body).encode() if body is not None else None
    hdr = {"Authorization": f"Bearer {token}", "Content-Type": "application/json", **(headers or {})}
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, method=method, headers=hdr)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")
            limited = e.code in RETRY_STATUS or (e.code == 403 and "ateLimitExceeded" in text)
            if limited and attempt < retries - 1:
                time.sleep(retry_delay(e.headers.get("Retry-After"), attempt))
                continue
            raise HttpError(e.code, text) from e
    raise HttpError(0, "retries exhausted")


# ---------- Transformation (rein, testbar) ----------

def parse_graph_dt(obj: dict[str, str]) -> dt.datetime:
    """Graph {'dateTime': '2026-12-08T09:00:00.0000000', 'timeZone': 'UTC'} -> aware UTC."""
    raw = obj["dateTime"].split(".")[0]
    return dt.datetime.fromisoformat(raw).replace(tzinfo=dt.timezone.utc)


def allday_date(obj: dict[str, str], tz: ZoneInfo) -> str:
    """Ganztags-Grenze als Datum. Graph liefert meist 'schwebende' Mitternacht (nur als UTC
    etikettiert) -> Datum direkt uebernehmen; sonst echte UTC-Zeit in Lokalzeit umrechnen."""
    t = parse_graph_dt(obj)
    return (t if t.time() == dt.time(0) else t.astimezone(tz)).date().isoformat()


def to_block(ev: dict[str, Any], tz: ZoneInfo) -> dict[str, Any] | None:
    """Graph-Event -> Google-Body (Busy-Block) oder None, wenn nicht zu spiegeln."""
    if ev.get("type") == "seriesMaster":            # nur Vorlage; Termine kommen als occurrence
        return None
    if ev.get("isCancelled") or ev.get("showAs") in SKIP_SHOWAS:
        return None
    if (ev.get("responseStatus") or {}).get("response") == "declined":
        return None
    s, e = parse_graph_dt(ev["start"]), parse_graph_dt(ev["end"])
    body: dict[str, Any] = {"summary": "Beschäftigt", "transparency": "opaque",
                            "visibility": "private", "reminders": {"useDefault": False},
                            "extendedProperties": {"private": {MARK[0]: MARK[1], "nexusSrc": ev["id"]}}}
    if ev.get("isAllDay"):
        body["start"] = {"date": allday_date(ev["start"], tz)}
        body["end"] = {"date": allday_date(ev["end"], tz)}
    else:
        body["start"] = {"dateTime": s.isoformat().replace("+00:00", "Z")}
        body["end"] = {"dateTime": e.isoformat().replace("+00:00", "Z")}
    return body


def target_id(src_id: str) -> str:
    """Deterministische Google-Event-ID (erlaubt: a-v, 0-9, 5-1024 Zeichen)."""
    return "nv" + hashlib.sha1(src_id.encode()).hexdigest()


def fingerprint(body: dict[str, Any]) -> str:
    keep = {k: body[k] for k in ("start", "end", "summary", "transparency", "visibility")}
    return hashlib.sha1(json.dumps(keep, sort_keys=True).encode()).hexdigest()


# ---------- Store ----------

class Store:
    """SQLite (nur lokal): Fingerprints + Meta (deltaLink, Fensterstart)."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript("CREATE TABLE IF NOT EXISTS map(src TEXT PRIMARY KEY, fp TEXT);"
                              "CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);")

    def get_fp(self, src: str) -> str | None:
        r = self.db.execute("SELECT fp FROM map WHERE src=?", (src,)).fetchone()
        return r[0] if r else None

    def set_fp(self, src: str, fp: str) -> None:
        self.db.execute("INSERT OR REPLACE INTO map VALUES(?,?)", (src, fp))

    def del_fp(self, src: str) -> None:
        self.db.execute("DELETE FROM map WHERE src=?", (src,))

    def meta(self, k: str) -> str | None:
        r = self.db.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
        return r[0] if r else None

    def set_meta(self, k: str, v: str | None) -> None:
        if v is None:
            self.db.execute("DELETE FROM meta WHERE k=?", (k,))
        else:
            self.db.execute("INSERT OR REPLACE INTO meta VALUES(?,?)", (k, v))

    def clear(self) -> None:
        self.db.executescript("DELETE FROM map; DELETE FROM meta;")

    def commit(self) -> None:
        self.db.commit()


# ---------- Quelle / Ziel ----------

class GraphSource:
    """calendarView/delta (nur Calendars.Read)."""

    def __init__(self, token: Callable[[], str]) -> None:
        self.token = token

    def initial_url(self, start: dt.datetime, end: dt.datetime) -> str:
        # $select wird von calendarView/delta laut Graph-Doku nicht unterstuetzt
        q = urllib.parse.urlencode({"startDateTime": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                    "endDateTime": end.strftime("%Y-%m-%dT%H:%M:%SZ")})
        return f"{GRAPH}/me/calendarView/delta?{q}"

    def fetch(self, delta_link: str | None, start: dt.datetime,
              end: dt.datetime) -> tuple[list[dict[str, Any]], str]:
        """Folgt nextLink bis deltaLink. HTTP 410 -> DeltaExpired."""
        url = delta_link or self.initial_url(start, end)
        hdr = {"Prefer": 'odata.maxpagesize=100, outlook.timezone="UTC"'}
        events: list[dict[str, Any]] = []
        while True:
            try:
                page = http_json("GET", url, self.token(), headers=hdr)
            except HttpError as e:
                if e.status == 410 or "syncStateNotFound" in e.body:
                    raise DeltaExpired() from e
                raise
            events += page.get("value", [])
            if "@odata.nextLink" in page:
                url = page["@odata.nextLink"]
            else:
                return self.inherit_series(events), page["@odata.deltaLink"]

    def get_master(self, master_id: str) -> dict[str, Any]:
        """seriesMaster einzeln laden; {} wenn geloescht."""
        url = f"{GRAPH}/me/events/{urllib.parse.quote(master_id, safe='')}?$select=id,{','.join(INHERIT)}"
        try:
            return http_json("GET", url, self.token())
        except HttpError as e:
            if e.status == 404:
                return {}
            raise

    def inherit_series(self, events: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Fehlende Felder der Serientermine vom seriesMaster uebernehmen (eigene Werte gewinnen)."""
        masters = {e["id"]: e for e in events if e.get("type") == "seriesMaster" and "@removed" not in e}
        out = []
        for ev in events:
            mid = ev.get("seriesMasterId")
            if mid and "@removed" not in ev and any(ev.get(k) is None for k in INHERIT):
                if mid not in masters:
                    masters[mid] = self.get_master(mid)
                own = {k: v for k, v in ev.items() if v is not None}
                ev = {**{k: masters[mid].get(k) for k in INHERIT}, **own}
            out.append(ev)
        return out


class GoogleTarget:
    """Google Calendar: idempotentes Upsert ueber deterministische ID."""

    def __init__(self, token: Callable[[], str], cal_id: str) -> None:
        self.token, self.base = token, f"{GCAL}/{urllib.parse.quote(cal_id, safe='')}/events"

    def upsert(self, tid: str, body: dict[str, Any]) -> None:
        payload = {**body, "id": tid, "status": "confirmed"}
        try:
            http_json("POST", f"{self.base}?sendUpdates=none", self.token(), payload)
        except HttpError as e:
            if e.status != 409:
                raise
            http_json("PUT", f"{self.base}/{tid}?sendUpdates=none", self.token(), payload)

    def delete(self, tid: str) -> None:
        try:
            http_json("DELETE", f"{self.base}/{tid}?sendUpdates=none", self.token())
        except HttpError as e:
            if e.status not in (404, 410):
                raise

    def list_marked(self) -> Iterable[tuple[str, str]]:
        """(google_id, graph_id) aller von diesem Tool angelegten Events."""
        q = {"privateExtendedProperty": f"{MARK[0]}={MARK[1]}", "maxResults": "250",
             "showDeleted": "false", "singleEvents": "true"}
        while True:
            page = http_json("GET", f"{self.base}?{urllib.parse.urlencode(q)}", self.token())
            for it in page.get("items", []):
                src = (it.get("extendedProperties", {}).get("private", {})).get("nexusSrc", "")
                yield it["id"], src
            if not page.get("nextPageToken"):
                return
            q["pageToken"] = page["nextPageToken"]


# ---------- Sync-Logik ----------

@dataclass
class Stats:
    upserted: int = 0
    deleted: int = 0
    skipped: int = 0
    orphans: int = 0


def apply_event(ev: dict[str, Any], tgt: Any, store: Store, tz: ZoneInfo,
                dry: bool, st: Stats, present: dict[str, str] | None = None) -> bool:
    """Ein Graph-Event anwenden. present = Ziel-Bestand (nur Voll-Resync): fehlende Bloecke werden
    trotz gleichem Fingerprint neu geschrieben. True, wenn das Event am Ziel stehen soll."""
    src = ev["id"]
    body = None if "@removed" in ev else to_block(ev, tz)
    if body is None:
        if store.get_fp(src) is not None or "@removed" in ev:
            st.deleted += 1
            if not dry:
                tgt.delete(target_id(src))
                store.del_fp(src)
            if present is not None:
                present.pop(src, None)              # schon behandelt, keine Waise
        return False
    fp = fingerprint(body)
    if store.get_fp(src) == fp and (present is None or src in present):
        st.skipped += 1
        return True
    st.upserted += 1
    if not dry:
        tgt.upsert(target_id(src), body)
        store.set_fp(src, fp)
    return True


def remove_orphans(tgt: Any, present: dict[str, str], active: set[str], store: Store,
                   dry: bool, st: Stats) -> None:
    """Nach Voll-Resync: Ziel-Events loeschen, die keine (spiegelbare) Quelle mehr haben."""
    for src, gid in present.items():
        if src not in active:
            st.orphans += 1
            if not dry:
                tgt.delete(gid)
                store.del_fp(src)


def run_sync(src: Any, tgt: Any, store: Store, tz: ZoneInfo, now: dt.datetime,
             dry: bool = False) -> Stats:
    """Inkrementell; bei Reset/abgelaufenem Fenster Voll-Resync inkl. Waisen-Aufraeumen."""
    st = Stats()
    base = store.meta("window_start")
    stale = base is None or (now - dt.datetime.fromisoformat(base)).days >= REBASE_D
    link = None if stale else store.meta("delta_link")
    start = now - dt.timedelta(days=WINDOW_PAST_D)
    end = now + dt.timedelta(days=WINDOW_FUTURE_D)
    try:
        events, new_link = src.fetch(link, start, end)
    except DeltaExpired:
        link, (events, new_link) = None, src.fetch(None, start, end)
    present = {s: gid for gid, s in tgt.list_marked()} if link is None else None
    active = {ev["id"] for ev in events if apply_event(ev, tgt, store, tz, dry, st, present)}
    if present is not None:
        remove_orphans(tgt, present, active, store, dry, st)
    if not dry:
        store.set_meta("delta_link", new_link)
        if link is None:
            store.set_meta("window_start", now.isoformat())
        store.commit()
    return st


# ---------- Auth ----------

def graph_token_provider(client_id: str, tenant: str, cache_path: Path) -> Callable[[], str]:
    """MSAL (delegiert, Calendars.Read) mit persistentem Token-Cache."""
    import msal  # lazy
    cache = msal.SerializableTokenCache()
    if cache_path.exists():
        cache.deserialize(cache_path.read_text(encoding="utf-8"))
    app = msal.PublicClientApplication(client_id, authority=f"https://login.microsoftonline.com/{tenant}",
                                       token_cache=cache)

    def get() -> str:
        accts = app.get_accounts()
        res = app.acquire_token_silent(["Calendars.Read"], account=accts[0]) if accts else None
        if cache.has_state_changed:
            cache_path.write_text(cache.serialize(), encoding="utf-8")
        if not res or "access_token" not in res:
            raise AuthError("Graph-Token ungueltig/abgelaufen: 'login-graph' erneut ausfuehren")
        return res["access_token"]
    return get


def google_token_provider(token_file: Path) -> Callable[[], str]:
    """Refresh-Token-Flow (stdlib) aus authorized-user-JSON (client_id/secret/refresh_token)."""
    if not token_file.exists():
        raise AuthError(f"Google-Token fehlt ({token_file}): 'login-google' ausfuehren")
    info = json.loads(token_file.read_text(encoding="utf-8"))
    state = {"tok": "", "exp": 0.0}

    def get() -> str:
        if time.time() < state["exp"] - 60:
            return state["tok"]
        data = urllib.parse.urlencode({"client_id": info["client_id"], "client_secret": info["client_secret"],
                                       "refresh_token": info["refresh_token"],
                                       "grant_type": "refresh_token"}).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(info.get("token_uri", "https://oauth2.googleapis.com/token"),
                                                               data=data), timeout=30) as r:
                tok = json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code not in (400, 401):            # Serverfehler ist kein Token-Problem
                raise HttpError(e.code, "Google-Token-Endpunkt") from e
            raise AuthError(f"Google-Refresh fehlgeschlagen ({e.code}); 'login-google' erneut") from e
        state["tok"], state["exp"] = tok["access_token"], time.time() + int(tok.get("expires_in", 3600))
        return state["tok"]
    return get


def cmd_login_graph(cid: str, tenant: str, cache_path: Path) -> int:
    import msal
    cache = msal.SerializableTokenCache()
    app = msal.PublicClientApplication(cid, authority=f"https://login.microsoftonline.com/{tenant}",
                                       token_cache=cache)
    flow = app.initiate_device_flow(["Calendars.Read"])
    if "user_code" not in flow:
        print(flow.get("error_description", flow), file=sys.stderr)
        return 4
    print(flow["message"])
    res = app.acquire_token_by_device_flow(flow)
    if "access_token" not in res:
        print(res.get("error_description", res), file=sys.stderr)
        return 4
    cache_path.write_text(cache.serialize(), encoding="utf-8")
    return 0


def cmd_login_google(client_secret_json: str, token_file: Path) -> int:
    from google_auth_oauthlib.flow import InstalledAppFlow
    flow = InstalledAppFlow.from_client_secrets_file(
        client_secret_json, ["https://www.googleapis.com/auth/calendar.events"])
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    token_file.write_text(creds.to_json(), encoding="utf-8")
    return 0


# ---------- CLI ----------

def need(name: str) -> str:
    v = os.environ.get(name)
    if not v:
        print(f"[config] fehlende Env-Variable: {name}", file=sys.stderr)
        raise SystemExit(2)
    return v


def need_calendar_id() -> str:
    """Ziel-Kalender; bricht ab, wenn es nicht nachweislich ein eigener Zweitkalender ist."""
    cid = need("GOOGLE_CALENDAR_ID")
    if not cid.endswith(GCAL_SECONDARY):
        print(f"[config] GOOGLE_CALENDAR_ID muss auf {GCAL_SECONDARY} enden (nie Primary)", file=sys.stderr)
        raise SystemExit(2)
    return cid


def ping(url: str | None, suffix: str = "") -> None:
    if url:
        try:
            urllib.request.urlopen(url.rstrip("/") + suffix, timeout=10).close()
        except OSError as exc:
            print(f"[heartbeat] {exc}", file=sys.stderr)


def cmd_run(dry: bool) -> int:
    hb = None if dry else os.environ.get("NEXUS_HEARTBEAT_URL")   # Dry-Run ist kein Lebenszeichen
    cal_id = need_calendar_id()
    tz = ZoneInfo(os.environ.get("NEXUS_CAL_TZ", "Europe/Vienna"))
    store = Store(Path(need("NEXUS_CAL_DB")))
    try:
        src = GraphSource(graph_token_provider(need("GRAPH_CLIENT_ID"), os.environ.get("GRAPH_TENANT", "organizations"),
                                               Path(need("GRAPH_TOKEN_CACHE"))))
        tgt = GoogleTarget(google_token_provider(Path(need("GOOGLE_TOKEN_FILE"))), cal_id)
        st = run_sync(src, tgt, store, tz, dt.datetime.now(dt.timezone.utc), dry)
    except ImportError as exc:
        print(f"[config] Paket fehlt: {exc.name} (pip install msal tzdata)", file=sys.stderr)
        ping(hb, "/fail")
        return 2
    except AuthError as exc:
        print(f"[auth] {exc}", file=sys.stderr)
        ping(hb, "/fail")
        return 4
    except (HttpError, OSError) as exc:
        print(f"[fehler] {exc}", file=sys.stderr)
        ping(hb, "/fail")
        return 1
    print(f"upserted={st.upserted} deleted={st.deleted} skipped={st.skipped} orphans={st.orphans}"
          + (" (dry-run)" if dry else ""))
    ping(hb)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("action", choices=("login-graph", "login-google", "status", "run"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--client-secret", help="OAuth-Client-JSON (nur login-google)")
    a = ap.parse_args(argv)
    if a.action == "login-graph":
        return cmd_login_graph(need("GRAPH_CLIENT_ID"), os.environ.get("GRAPH_TENANT", "organizations"),
                               Path(need("GRAPH_TOKEN_CACHE")))
    if a.action == "login-google":
        return cmd_login_google(a.client_secret or need("GOOGLE_CLIENT_SECRET_JSON"), Path(need("GOOGLE_TOKEN_FILE")))
    if a.action == "status":
        s = Store(Path(need("NEXUS_CAL_DB")))
        n = s.db.execute("SELECT COUNT(*) FROM map").fetchone()[0]
        print(f"mapped={n} window_start={s.meta('window_start')} delta={'ja' if s.meta('delta_link') else 'nein'}")
        return 0
    return cmd_run(a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
