"""
WORM Merkle Ledger  —  append-only feedback log with per-entry hash chain.

Each entry:
  {ts, from, case_id, status, payload, prev_hash, entry_hash}

entry_hash = SHA-256(json.dumps({ts,from,case_id,status,payload,prev_hash}, sort_keys=True))
Tamper-detection: verify_chain() walks all entries and checks the chain.

Ledger path: nexus-workbench/_COMMS/feedback.jsonl
"""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

_LEDGER = Path(__file__).parent.parent / "_COMMS" / "feedback.jsonl"

_CORE_KEYS = ("ts", "from", "case_id", "status", "payload", "prev_hash")


def _sha256(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def _canonical(core: dict) -> str:
    """Deterministic serialisation of core fields."""
    return json.dumps(
        {k: core[k] for k in _CORE_KEYS},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


def _last_hash() -> str:
    """Return entry_hash of the last ledger entry, or genesis sentinel."""
    if not _LEDGER.exists() or _LEDGER.stat().st_size == 0:
        return "0" * 64
    try:
        last_line = ""
        with open(_LEDGER, "rb") as f:
            # Seek backwards for last non-empty line
            f.seek(0, 2)
            pos = f.tell() - 1
            buf = b""
            while pos >= 0:
                f.seek(pos)
                byte = f.read(1)
                if byte == b"\n" and buf:
                    break
                buf = byte + buf
                pos -= 1
            last_line = buf.decode("utf-8").strip()
        if not last_line:
            return "0" * 64
        entry = json.loads(last_line)
        return entry.get("entry_hash", "0" * 64)
    except (OSError, json.JSONDecodeError, KeyError):
        return "0" * 64


def log_feedback(from_id: str, case_id: str, status: str, payload: dict) -> dict:
    """
    Append a feedback entry to the WORM ledger with Merkle hash chain.

    Args:
        from_id:  Agent ID, e.g. "ID06-CLAUDE" or "ID04-COLAB"
        case_id:  Vertical Slice or task ID, e.g. "M1-A"
        status:   "PASS" | "FAIL" | "PENDING" | "SKIP"
        payload:  Arbitrary dict (kernel output, notes, etc.)

    Returns:
        The written entry dict (includes prev_hash and entry_hash).
    """
    _LEDGER.parent.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).isoformat()
    prev_hash = _last_hash()

    core: dict = {
        "ts": ts,
        "from": from_id,
        "case_id": case_id,
        "status": status,
        "payload": payload,
        "prev_hash": prev_hash,
    }
    entry_hash = _sha256(_canonical(core))
    entry = {**core, "entry_hash": entry_hash}

    with open(_LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n")

    return entry


def verify_chain(max_entries: int = 100_000) -> dict:
    """
    Walk the entire ledger and verify the Merkle chain integrity.

    Returns:
        {"ok": bool, "total": int, "broken_at": int|None, "error": str|None}
    """
    if not _LEDGER.exists():
        return {"ok": True, "total": 0, "broken_at": None, "error": None}

    prev_hash = "0" * 64
    total = 0

    try:
        with open(_LEDGER, encoding="utf-8") as f:
            for i, raw in enumerate(f):
                if i >= max_entries:
                    break
                raw = raw.strip()
                if not raw:
                    continue
                total += 1
                entry = json.loads(raw)

                if entry.get("prev_hash") != prev_hash:
                    return {
                        "ok": False, "total": total, "broken_at": i,
                        "error": f"prev_hash mismatch at entry {i}: "
                                 f"expected={prev_hash[:12]}... got={entry.get('prev_hash','?')[:12]}...",
                    }

                expected = _sha256(_canonical(entry))
                if entry.get("entry_hash") != expected:
                    return {
                        "ok": False, "total": total, "broken_at": i,
                        "error": f"entry_hash mismatch at entry {i}: "
                                 f"expected={expected[:12]}... got={entry.get('entry_hash','?')[:12]}...",
                    }

                prev_hash = entry["entry_hash"]

    except (json.JSONDecodeError, KeyError, OSError) as e:
        return {"ok": False, "total": total, "broken_at": total, "error": str(e)}

    return {"ok": True, "total": total, "broken_at": None, "error": None}


def read_last(n: int = 10) -> list[dict]:
    """Return the last n entries from the ledger (empty list if ledger missing)."""
    if not _LEDGER.exists():
        return []
    entries: list[dict] = []
    try:
        with open(_LEDGER, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
    except (json.JSONDecodeError, OSError):
        pass
    return entries[-n:]
