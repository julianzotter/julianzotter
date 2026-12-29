#!/usr/bin/env python3.13
"""
NEXUS Norm-Ingest-Pipeline
PDF / TXT / MD → chunk ≤512 tokens → sha256 → JSONL → SQLite FTS5

Usage:
    python3.13 ingest_pipeline.py --input EC2_EN1992.pdf --norm EC2 --lang de
    python3.13 ingest_pipeline.py --input kap6.txt --norm EC2 --section "§6.1"
    python3.13 ingest_pipeline.py --verify         # chain-check JSONL + DB stats

Output:
    nexus-workbench/data/engrams.jsonl          append-only engram log
    nexus-workbench/data/nexus_fts5.db          SQLite FTS5 index
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

# ── Paths ────────────────────────────────────────────────────────────────────
_ROOT    = Path(__file__).resolve().parent.parent          # nexus-workbench/
_DATA    = _ROOT / "data"
_JSONL   = _DATA / "engrams.jsonl"
_DB      = _DATA / "nexus_fts5.db"

# ── Constants ─────────────────────────────────────────────────────────────────
MAX_TOKENS   = 512          # hard ceiling per chunk (1 token ≈ 1 word, conservative)
OVERLAP_WORDS = 32          # overlap between consecutive chunks for context continuity
MIN_CHUNK_WORDS = 20        # discard chunks shorter than this (headers, page numbers)

# ── Section heuristics (Eurocode / ÖNORM patterns) ───────────────────────────
_SECTION_RE = re.compile(
    r"(?:^|\n)\s*"
    r"((?:Abschnitt\s+|Section\s+|§\s*)?"
    r"(?:\d{1,2}(?:\.\d{1,3}){0,3})\s+"
    r"(?:[A-ZÄÖÜ][^\n]{3,80}))",
    re.MULTILINE,
)

# ── DB DDL ────────────────────────────────────────────────────────────────────
_DDL_META = """
CREATE TABLE IF NOT EXISTS engram_meta (
    sha256       TEXT PRIMARY KEY,
    norm_tag     TEXT NOT NULL,
    section      TEXT,
    page         INTEGER,
    chunk_idx    INTEGER,
    token_count  INTEGER,
    source_file  TEXT,
    ingest_ts    TEXT,
    language     TEXT DEFAULT 'de'
);
"""

_DDL_FTS5 = """
CREATE VIRTUAL TABLE IF NOT EXISTS engrams USING fts5(
    sha256   UNINDEXED,
    norm_tag UNINDEXED,
    section  UNINDEXED,
    text,
    tokenize = 'unicode61 remove_diacritics 1'
);
"""

_DDL_STATS = """
CREATE TABLE IF NOT EXISTS ingest_log (
    run_ts       TEXT,
    source_file  TEXT,
    norm_tag     TEXT,
    chunks_added INTEGER,
    chunks_skip  INTEGER
);
"""


# ── Helpers ───────────────────────────────────────────────────────────────────

def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _tokenize(text: str) -> list[str]:
    return text.split()


def _chunk_text(text: str, max_tokens: int = MAX_TOKENS,
                overlap: int = OVERLAP_WORDS) -> list[str]:
    words = _tokenize(text)
    if not words:
        return []
    chunks, start = [], 0
    while start < len(words):
        end = start + max_tokens
        chunk = " ".join(words[start:end])
        if len(_tokenize(chunk)) >= MIN_CHUNK_WORDS:
            chunks.append(chunk)
        start = end - overlap
        if start >= len(words):
            break
    return chunks


def _detect_section(text: str) -> str:
    """Return best section heading found in chunk or empty string."""
    m = _SECTION_RE.search(text)
    return m.group(1).strip() if m else ""


# ── PDF extraction ─────────────────────────────────────────────────────────────

def _extract_pdf(path: Path) -> list[tuple[int, str]]:
    """Return [(page_num, page_text), ...] using pdfplumber."""
    try:
        import pdfplumber
    except ImportError:
        sys.exit("pdfplumber not found — run: pip3.13 install pdfplumber")
    pages = []
    with pdfplumber.open(str(path)) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append((i, text))
    return pages


def _extract_text(path: Path) -> list[tuple[int, str]]:
    """Return [(0, full_text)] for plain text / markdown."""
    return [(0, path.read_text(encoding="utf-8", errors="replace"))]


# ── DB setup ──────────────────────────────────────────────────────────────────

def _open_db() -> sqlite3.Connection:
    _DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(_DB))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(_DDL_META + _DDL_FTS5 + _DDL_STATS)
    conn.commit()
    return conn


def _known_hashes(conn: sqlite3.Connection) -> set[str]:
    return {row[0] for row in conn.execute("SELECT sha256 FROM engram_meta")}


# ── Core ingest ───────────────────────────────────────────────────────────────

def ingest(
    input_path: Path,
    norm_tag: str,
    section_hint: str = "",
    language: str = "de",
    dry_run: bool = False,
) -> dict:
    """
    Ingest a single file into engrams.jsonl + nexus_fts5.db.
    Returns {"added": int, "skipped_dup": int, "skipped_short": int}.
    """
    # ── extract pages ─────────────────────────────────────────────────────────
    suffix = input_path.suffix.lower()
    if suffix == ".pdf":
        pages = _extract_pdf(input_path)
    else:
        pages = _extract_text(input_path)

    if not pages:
        print(f"[WARN] No text extracted from {input_path.name}")
        return {"added": 0, "skipped_dup": 0, "skipped_short": 0}

    # ── open DB, load existing hashes ─────────────────────────────────────────
    conn = _open_db()
    known = _known_hashes(conn)

    ts = datetime.now(timezone.utc).isoformat()
    added = skipped_dup = skipped_short = 0

    _DATA.mkdir(parents=True, exist_ok=True)
    jsonl_fh = _JSONL.open("a", encoding="utf-8") if not dry_run else None

    for page_num, page_text in pages:
        chunks = _chunk_text(page_text)
        for idx, chunk in enumerate(chunks):
            token_count = len(_tokenize(chunk))
            if token_count < MIN_CHUNK_WORDS:
                skipped_short += 1
                continue

            sha = _sha256(chunk)
            if sha in known:
                skipped_dup += 1
                continue

            section = section_hint or _detect_section(chunk)

            entry = {
                "sha256":      sha,
                "norm_tag":    norm_tag.upper(),
                "section":     section,
                "page":        page_num,
                "chunk_idx":   idx,
                "text":        chunk,
                "token_count": token_count,
                "source_file": input_path.name,
                "ingest_ts":   ts,
                "language":    language,
            }

            if not dry_run:
                # JSONL append
                jsonl_fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

                # DB insert
                conn.execute(
                    "INSERT INTO engram_meta VALUES (?,?,?,?,?,?,?,?,?)",
                    (sha, norm_tag.upper(), section, page_num, idx,
                     token_count, input_path.name, ts, language),
                )
                conn.execute(
                    "INSERT INTO engrams (sha256, norm_tag, section, text) VALUES (?,?,?,?)",
                    (sha, norm_tag.upper(), section, chunk),
                )

            known.add(sha)
            added += 1

    if not dry_run:
        conn.execute(
            "INSERT INTO ingest_log VALUES (?,?,?,?,?)",
            (ts, input_path.name, norm_tag.upper(), added, skipped_dup),
        )
        conn.commit()
        if jsonl_fh:
            jsonl_fh.close()

    conn.close()

    result = {"added": added, "skipped_dup": skipped_dup,
              "skipped_short": skipped_short}
    print(
        f"[{'DRY' if dry_run else 'OK'}] {input_path.name} → "
        f"added={added}  dup={skipped_dup}  short={skipped_short}"
    )
    return result


# ── Verify / stats ────────────────────────────────────────────────────────────

def verify(verbose: bool = False) -> dict:
    """Check JSONL chain integrity and print DB stats."""
    # JSONL
    jsonl_ok = True
    total_jsonl = 0
    if _JSONL.exists():
        seen = set()
        with _JSONL.open(encoding="utf-8") as fh:
            for lineno, line in enumerate(fh, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    sha = obj.get("sha256", "")
                    expected = _sha256(obj.get("text", ""))
                    if sha != expected:
                        print(f"[FAIL] Line {lineno}: sha256 mismatch")
                        jsonl_ok = False
                    if sha in seen:
                        print(f"[FAIL] Line {lineno}: duplicate sha256 {sha[:12]}")
                        jsonl_ok = False
                    seen.add(sha)
                    total_jsonl += 1
                except json.JSONDecodeError as e:
                    print(f"[FAIL] Line {lineno}: JSON error — {e}")
                    jsonl_ok = False

    # DB stats
    db_stats: dict = {}
    if _DB.exists():
        conn = sqlite3.connect(str(_DB))
        (total_db,) = conn.execute("SELECT COUNT(*) FROM engram_meta").fetchone()
        norms = conn.execute(
            "SELECT norm_tag, COUNT(*) FROM engram_meta GROUP BY norm_tag"
        ).fetchall()
        db_stats = {"total": total_db, "by_norm": dict(norms)}
        conn.close()

    result = {
        "jsonl_ok":    jsonl_ok,
        "total_jsonl": total_jsonl,
        "db":          db_stats,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return result


# ── Search (quick FTS5 test) ───────────────────────────────────────────────────

def search(query: str, limit: int = 5) -> list[dict]:
    """FTS5 BM25 search — returns top-k chunks with metadata."""
    if not _DB.exists():
        print("[ERROR] DB not found — run ingest first")
        return []
    conn = sqlite3.connect(str(_DB))
    rows = conn.execute(
        """
        SELECT m.sha256, m.norm_tag, m.section, m.page, m.source_file,
               e.text, bm25(engrams) AS score
        FROM engrams e
        JOIN engram_meta m ON e.sha256 = m.sha256
        WHERE engrams MATCH ?
        ORDER BY score
        LIMIT ?
        """,
        (query, limit),
    ).fetchall()
    conn.close()
    keys = ["sha256", "norm_tag", "section", "page", "source_file", "text", "bm25"]
    results = [dict(zip(keys, r)) for r in rows]
    for r in results:
        r["sha256"] = r["sha256"][:12] + "…"
        r["text"]   = r["text"][:200] + "…"
        print(json.dumps(r, ensure_ascii=False))
    return results


# ── CLI ───────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="NEXUS Norm-Ingest-Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--input",   type=Path, help="PDF, TXT or MD file to ingest")
    ap.add_argument("--norm",    default="EC2", help="Norm tag, e.g. EC2, EC5, EC3")
    ap.add_argument("--section", default="",   help="Override section label")
    ap.add_argument("--lang",    default="de", help="Language code (de/en)")
    ap.add_argument("--dry-run", action="store_true", help="Parse only, no writes")
    ap.add_argument("--verify",  action="store_true", help="Verify JSONL + show DB stats")
    ap.add_argument("--search",  type=str,     help="Quick FTS5 search query")
    ap.add_argument("--limit",   type=int, default=5, help="Search result limit")
    args = ap.parse_args()

    if args.verify:
        verify()
    elif args.search:
        search(args.search, args.limit)
    elif args.input:
        if not args.input.exists():
            sys.exit(f"[ERROR] File not found: {args.input}")
        ingest(args.input, norm_tag=args.norm, section_hint=args.section,
               language=args.lang, dry_run=args.dry_run)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
