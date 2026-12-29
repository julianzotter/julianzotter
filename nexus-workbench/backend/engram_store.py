"""
NEXUS Engram Store — two-tier retrieval:
  Tier 1  engram_store.json  O(1) key-value, audited formulas, confidence=1.0
  Tier 2  nexus_fts5.db      SQLite FTS5 BM25 full-text search over ingested norms
"""
import json
import sqlite3
from pathlib import Path
from functools import lru_cache

_ROOT  = Path(__file__).parent.parent
_DATA  = _ROOT / "data" / "engram_store.json"
_DB    = _ROOT / "data" / "nexus_fts5.db"


@lru_cache(maxsize=1)
def _load() -> dict:
    with open(_DATA) as f:
        return json.load(f)


# ── Tier 1: O(1) key-value ────────────────────────────────────────────────────

def lookup(key: str) -> dict | None:
    """O(1) retrieval: {val, conf, src} or None."""
    return _load().get(key)


def lookup_scope(scope: str) -> list[dict]:
    """All Tier-1 engrams tagged for a scope."""
    store = _load()
    return [{"key": k, **v} for k, v in store.items() if v.get("scope") == scope]


def all_keys() -> list[str]:
    return list(_load().keys())


# ── Tier 2: FTS5 full-text search ────────────────────────────────────────────

def fts_search(query: str, norm_tag: str = "", limit: int = 5) -> list[dict]:
    """
    BM25 full-text search over ingested norm chunks.
    Returns list of {sha256, norm_tag, section, page, source_file, text, score}.
    """
    if not _DB.exists():
        return []
    conn = sqlite3.connect(str(_DB))
    sql = """
        SELECT m.sha256, m.norm_tag, m.section, m.page, m.source_file,
               e.text, bm25(engrams) AS score
        FROM engrams e
        JOIN engram_meta m ON e.sha256 = m.sha256
        WHERE engrams MATCH ?
    """
    params: list = [query]
    if norm_tag:
        sql += " AND m.norm_tag = ?"
        params.append(norm_tag.upper())
    sql += " ORDER BY score LIMIT ?"
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    keys = ["sha256", "norm_tag", "section", "page", "source_file", "text", "score"]
    return [dict(zip(keys, r)) for r in rows]


def fts_stats() -> dict:
    """Return {total_chunks, by_norm} from the FTS5 DB."""
    if not _DB.exists():
        return {"total_chunks": 0, "by_norm": {}}
    conn = sqlite3.connect(str(_DB))
    (total,) = conn.execute("SELECT COUNT(*) FROM engram_meta").fetchone()
    norms = dict(conn.execute(
        "SELECT norm_tag, COUNT(*) FROM engram_meta GROUP BY norm_tag"
    ).fetchall())
    conn.close()
    return {"total_chunks": total, "by_norm": norms}
