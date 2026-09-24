"""SQLite-based document index — L2 search backend.

Tables:
    aliases     — term alias mappings (L1↔L2 bridge)
    prose_chunks — atomic prose chunks for L2 retrieval
    terms       — indexed terms with TF scores for keyword search

No embedding vectors — keyword/BM25-style matching only.
§1.4: Embedding is L2 auxiliary only, not primary for L1 structured.
"""

from __future__ import annotations

import json
import math
import re
import sqlite3
from pathlib import Path
from typing import Any


class IndexDB:
    """SQLite-based index for term aliases and prose chunks.

    Thread-safe via per-call connections. File-based or in-memory.
    """

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self._mem_conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._mem_conn.row_factory = sqlite3.Row
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        if self._mem_conn is not None:
            return self._mem_conn
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def _close(self, conn: sqlite3.Connection) -> None:
        if self._mem_conn is None:
            conn.close()

    def close(self) -> None:
        if self._mem_conn is not None:
            self._mem_conn.close()
            self._mem_conn = None

    def _init_schema(self) -> None:
        conn = self._connect()
        try:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS aliases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    canonical TEXT NOT NULL,
                    alias TEXT NOT NULL,
                    source TEXT DEFAULT '',
                    UNIQUE(canonical, alias)
                );

                CREATE TABLE IF NOT EXISTS prose_chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chunk_id TEXT NOT NULL UNIQUE,
                    source_path TEXT NOT NULL,
                    source_tag TEXT DEFAULT '',
                    text TEXT NOT NULL,
                    tokens TEXT DEFAULT '',
                    page INTEGER DEFAULT NULL,
                    block_id TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS terms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    term TEXT NOT NULL,
                    chunk_id TEXT NOT NULL,
                    tf REAL DEFAULT 0.0,
                    UNIQUE(term, chunk_id)
                );

                CREATE INDEX IF NOT EXISTS idx_aliases_canonical ON aliases(canonical);
                CREATE INDEX IF NOT EXISTS idx_aliases_alias ON aliases(alias);
                CREATE INDEX IF NOT EXISTS idx_terms_term ON terms(term);
                CREATE INDEX IF NOT EXISTS idx_prose_source ON prose_chunks(source_path);
            """)
            conn.commit()
        finally:
            self._close(conn)

    # --- Alias operations ---

    def add_alias(self, canonical: str, alias: str, source: str = "") -> None:
        """Add a term alias mapping."""
        conn = self._connect()
        try:
            conn.execute(
                "INSERT OR IGNORE INTO aliases (canonical, alias, source) VALUES (?, ?, ?)",
                (canonical.lower(), alias.lower(), source),
            )
            conn.commit()
        finally:
            self._close(conn)

    def add_aliases_batch(self, mappings: list[tuple[str, str, str]]) -> None:
        """Batch add alias mappings: [(canonical, alias, source), ...]."""
        conn = self._connect()
        try:
            conn.executemany(
                "INSERT OR IGNORE INTO aliases (canonical, alias, source) VALUES (?, ?, ?)",
                [(c.lower(), a.lower(), s) for c, a, s in mappings],
            )
            conn.commit()
        finally:
            self._close(conn)

    def resolve_alias(self, term: str) -> list[str]:
        """Resolve a term to all its canonical forms.

        Returns list of canonical terms (may be multiple).
        """
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT DISTINCT canonical FROM aliases WHERE alias = ?",
                (term.lower(),),
            ).fetchall()
            return [r["canonical"] for r in rows]
        finally:
            self._close(conn)

    def expand_term(self, canonical: str) -> list[str]:
        """Get all aliases for a canonical term."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT DISTINCT alias FROM aliases WHERE canonical = ?",
                (canonical.lower(),),
            ).fetchall()
            return [r["alias"] for r in rows]
        finally:
            self._close(conn)

    def get_all_aliases(self) -> list[dict[str, str]]:
        """Get all alias mappings."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT canonical, alias, source FROM aliases"
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            self._close(conn)

    # --- Prose chunk operations ---

    def add_prose_chunk(
        self,
        chunk_id: str,
        text: str,
        source_path: str,
        source_tag: str = "",
        page: int | None = None,
        block_id: str = "",
    ) -> None:
        """Add a prose chunk and index its terms."""
        tokens = _tokenize(text)
        token_str = " ".join(tokens)

        conn = self._connect()
        try:
            conn.execute(
                """INSERT OR REPLACE INTO prose_chunks
                   (chunk_id, source_path, source_tag, text, tokens, page, block_id)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (chunk_id, source_path, source_tag, text, token_str, page, block_id),
            )

            # Index terms with TF
            term_counts: dict[str, int] = {}
            for t in tokens:
                term_counts[t] = term_counts.get(t, 0) + 1

            total = len(tokens) if tokens else 1
            term_data = [
                (t, chunk_id, count / total)
                for t, count in term_counts.items()
            ]
            conn.executemany(
                "INSERT OR REPLACE INTO terms (term, chunk_id, tf) VALUES (?, ?, ?)",
                term_data,
            )
            conn.commit()
        finally:
            self._close(conn)

    def add_prose_chunks_batch(self, chunks: list[dict[str, Any]]) -> None:
        """Batch add prose chunks.

        Each chunk: {chunk_id, text, source_path, source_tag?, page?, block_id?}
        """
        for chunk in chunks:
            self.add_prose_chunk(
                chunk_id=chunk["chunk_id"],
                text=chunk["text"],
                source_path=chunk["source_path"],
                source_tag=chunk.get("source_tag", ""),
                page=chunk.get("page"),
                block_id=chunk.get("block_id", ""),
            )

    def search_prose(
        self,
        query: str,
        *,
        limit: int = 10,
        source_tags: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Search prose chunks by keyword matching (BM25-style).

        Returns chunks sorted by relevance score, highest first.
        §1.4: This is L2 auxiliary search — NOT for L1 structured slots.
        """
        query_tokens = _tokenize(query)
        if not query_tokens:
            return []

        conn = self._connect()
        try:
            # Get total document count for IDF
            total_docs = conn.execute(
                "SELECT COUNT(*) as cnt FROM prose_chunks"
            ).fetchone()["cnt"]
            if total_docs == 0:
                return []

            # Score each chunk
            chunk_scores: dict[str, float] = {}

            for token in query_tokens:
                # Also search aliases
                expanded = [token] + self.resolve_alias(token)
                all_aliases = set()
                for t in expanded:
                    all_aliases.add(t)
                    all_aliases.update(self.expand_term(t))

                for search_term in all_aliases:
                    rows = conn.execute(
                        "SELECT chunk_id, tf FROM terms WHERE term = ?",
                        (search_term,),
                    ).fetchall()

                    # IDF component
                    df = len(rows)
                    if df == 0:
                        continue
                    idf = math.log((total_docs + 1) / (df + 1)) + 1

                    for row in rows:
                        cid = row["chunk_id"]
                        tf = row["tf"]
                        chunk_scores[cid] = chunk_scores.get(cid, 0) + tf * idf

            if not chunk_scores:
                return []

            # Fetch top chunks
            sorted_ids = sorted(chunk_scores, key=chunk_scores.get, reverse=True)[:limit]
            placeholders = ",".join("?" * len(sorted_ids))

            query_sql = f"SELECT * FROM prose_chunks WHERE chunk_id IN ({placeholders})"
            rows = conn.execute(query_sql, sorted_ids).fetchall()

            results = []
            for row in rows:
                r = dict(row)
                r["score"] = chunk_scores.get(r["chunk_id"], 0)
                results.append(r)

            # Filter by source_tags if specified
            if source_tags:
                results = [r for r in results if r.get("source_tag") in source_tags]

            # Sort by score
            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:limit]
        finally:
            self._close(conn)

    def get_chunk(self, chunk_id: str) -> dict[str, Any] | None:
        """Get a single prose chunk by ID."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM prose_chunks WHERE chunk_id = ?",
                (chunk_id,),
            ).fetchone()
            return dict(row) if row else None
        finally:
            self._close(conn)

    def get_chunks_by_source(self, source_path: str) -> list[dict[str, Any]]:
        """Get all chunks for a source file."""
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM prose_chunks WHERE source_path = ?",
                (source_path,),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            self._close(conn)

    def chunk_count(self) -> int:
        """Total number of prose chunks."""
        conn = self._connect()
        try:
            return conn.execute("SELECT COUNT(*) as cnt FROM prose_chunks").fetchone()["cnt"]
        finally:
            self._close(conn)

    def alias_count(self) -> int:
        """Total number of alias mappings."""
        conn = self._connect()
        try:
            return conn.execute("SELECT COUNT(*) as cnt FROM aliases").fetchone()["cnt"]
        finally:
            self._close(conn)

    def clear(self) -> None:
        """Clear all data."""
        conn = self._connect()
        try:
            conn.executescript("""
                DELETE FROM aliases;
                DELETE FROM prose_chunks;
                DELETE FROM terms;
            """)
            conn.commit()
        finally:
            self._close(conn)


_JOSA_SUFFIXES = (
    "에서는", "에서도", "으로", "에서", "까지", "부터", "에게", "한테",
    "은", "는", "이", "가", "을", "를", "의", "에", "로", "과", "와", "도", "만", "며",
)


def _tokenize(text: str) -> list[str]:
    """Simple tokenizer — lowercase, split on non-alphanumeric, filter short tokens.

    Handles Korean (Hangul) and Latin characters.
    Strips common Korean particles (josa) to index both base stems and full forms.
    """
    if not text:
        return []
    text = text.lower()
    # Split on non-word characters but keep Korean
    tokens = re.findall(r"[a-z0-9\uac00-\ud7af]+", text)
    # Filter very short tokens (1 char for Latin, keep single Korean chars)
    filtered = [t for t in tokens if len(t) > 1 or (len(t) == 1 and ord(t) >= 0xAC00)]

    expanded: list[str] = []
    for t in filtered:
        expanded.append(t)
        if any(0xAC00 <= ord(c) <= 0xD7AF for c in t):
            for suffix in _JOSA_SUFFIXES:
                if t.endswith(suffix) and len(t) > len(suffix):
                    stem = t[:-len(suffix)]
                    if stem and stem not in expanded:
                        expanded.append(stem)
                    break

    return expanded
