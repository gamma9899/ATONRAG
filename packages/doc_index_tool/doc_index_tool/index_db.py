"""SQLite-based document index — L2 keyword + lightweight hybrid vector search backend.

Tables:
    aliases      — term alias mappings (L1↔L2 bridge)
    prose_chunks — atomic prose chunks with loc, linked_a_nodes, embedding_json
    terms        — indexed terms with TF scores for BM25/TF-IDF search
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path
from typing import Any


class LocalHashEmbedder:
    """Zero-dependency deterministic 128-dim signed-hash embedding for Korean/Latin text."""

    DIM = 128

    @classmethod
    def embed(cls, text: str) -> list[float]:
        tokens = _tokenize(text)
        if not tokens:
            return [0.0] * cls.DIM

        vec = [0.0] * cls.DIM
        # Add unigram tokens + character bigrams for fuzzy Korean compound matching
        features: list[tuple[str, float]] = [(t, 1.0) for t in tokens]
        for t in tokens:
            if len(t) >= 2:
                for i in range(len(t) - 1):
                    features.append((f"bg:{t[i:i+2]}", 0.5))

        for feat, weight in features:
            digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
            idx = int.from_bytes(digest[:4], "little") % cls.DIM
            sign = 1.0 if (digest[4] & 1) == 0 else -1.0
            vec[idx] += sign * weight

        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [round(v / norm, 6) for v in vec]
        return vec


def cosine_similarity(v1: list[float], v2: list[float]) -> float:
    """Compute cosine similarity between two equal-length float vectors."""
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    n1 = math.sqrt(sum(a * a for a in v1))
    n2 = math.sqrt(sum(b * b for b in v2))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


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
                    loc TEXT DEFAULT '',
                    linked_a_nodes TEXT DEFAULT '[]',
                    embedding_json TEXT DEFAULT '',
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
            # Safe schema migration for pre-existing DBs
            cols = {r["name"] for r in conn.execute("PRAGMA table_info(prose_chunks)").fetchall()}
            if "loc" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN loc TEXT DEFAULT ''")
            if "linked_a_nodes" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN linked_a_nodes TEXT DEFAULT '[]'")
            if "embedding_json" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN embedding_json TEXT DEFAULT ''")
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
        """Resolve a term to all its canonical forms."""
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
        *,
        loc: str = "",
        linked_a_nodes: list[str] | None = None,
        embedding: list[float] | None = None,
    ) -> None:
        """Add a prose chunk, index its terms, and store embedding + A-path linkages."""
        tokens = _tokenize(text)
        token_str = " ".join(tokens)
        emb = embedding if embedding is not None else LocalHashEmbedder.embed(text)
        emb_json = json.dumps(emb)
        linked_json = json.dumps(linked_a_nodes or [], ensure_ascii=False)

        conn = self._connect()
        try:
            conn.execute(
                """INSERT OR REPLACE INTO prose_chunks
                   (chunk_id, source_path, source_tag, text, tokens, page, block_id, loc,
                    linked_a_nodes, embedding_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (chunk_id, source_path, source_tag, text, token_str, page, block_id, loc, linked_json, emb_json),
            )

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
        """Batch add prose chunks."""
        for chunk in chunks:
            self.add_prose_chunk(
                chunk_id=chunk["chunk_id"],
                text=chunk["text"],
                source_path=chunk["source_path"],
                source_tag=chunk.get("source_tag", ""),
                page=chunk.get("page"),
                block_id=chunk.get("block_id", ""),
                loc=chunk.get("loc", ""),
                linked_a_nodes=chunk.get("linked_a_nodes"),
                embedding=chunk.get("embedding"),
            )

    def _hydrate_row(self, row: sqlite3.Row) -> dict[str, Any]:
        r = dict(row)
        raw_links = r.get("linked_a_nodes") or "[]"
        if isinstance(raw_links, str):
            try:
                r["linked_a_nodes"] = json.loads(raw_links)
            except json.JSONDecodeError:
                r["linked_a_nodes"] = []
        return r

    def search_prose(
        self,
        query: str,
        *,
        limit: int = 10,
        source_tags: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Search prose chunks by keyword matching (BM25-style)."""
        query_tokens = _tokenize(query)
        if not query_tokens:
            return []

        conn = self._connect()
        try:
            total_docs = conn.execute(
                "SELECT COUNT(*) as cnt FROM prose_chunks"
            ).fetchone()["cnt"]
            if total_docs == 0:
                return []

            chunk_scores: dict[str, float] = {}

            for token in query_tokens:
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

            sorted_ids = sorted(chunk_scores, key=chunk_scores.get, reverse=True)[:limit]
            placeholders = ",".join("?" * len(sorted_ids))

            query_sql = f"SELECT * FROM prose_chunks WHERE chunk_id IN ({placeholders})"
            rows = conn.execute(query_sql, sorted_ids).fetchall()

            results = []
            for row in rows:
                r = self._hydrate_row(row)
                r["score"] = chunk_scores.get(r["chunk_id"], 0)
                results.append(r)

            if source_tags:
                results = [r for r in results if r.get("source_tag") in source_tags]

            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:limit]
        finally:
            self._close(conn)

    def search_hybrid(
        self,
        query: str,
        *,
        limit: int = 10,
        source_tags: list[str] | None = None,
        alpha: float = 0.6,
    ) -> list[dict[str, Any]]:
        """Hybrid search combining normalized BM25 score and cosine vector similarity."""
        if not query or not query.strip():
            return []

        bm25_hits = self.search_prose(query, limit=max(limit * 3, 20), source_tags=source_tags)
        bm25_map = {h["chunk_id"]: float(h.get("score", 0.0)) for h in bm25_hits}
        max_bm25 = max(bm25_map.values(), default=0.0)

        q_vec = LocalHashEmbedder.embed(query)
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM prose_chunks").fetchall()
        finally:
            self._close(conn)

        results: list[dict[str, Any]] = []
        for row in rows:
            r = self._hydrate_row(row)
            if source_tags and r.get("source_tag") not in source_tags:
                continue
            cid = r["chunk_id"]
            bm25_norm = (bm25_map.get(cid, 0.0) / max_bm25) if max_bm25 > 0 else 0.0

            emb_vec: list[float] = []
            raw_emb = r.get("embedding_json") or ""
            if raw_emb:
                try:
                    emb_vec = json.loads(raw_emb)
                except json.JSONDecodeError:
                    emb_vec = []
            if not emb_vec:
                emb_vec = LocalHashEmbedder.embed(r.get("text", ""))

            vec_sim = max(0.0, cosine_similarity(q_vec, emb_vec))
            combined = alpha * bm25_norm + (1.0 - alpha) * vec_sim
            if combined <= 0.05 and bm25_norm == 0.0:
                continue
            r["bm25_score"] = round(bm25_norm, 4)
            r["vector_score"] = round(vec_sim, 4)
            r["score"] = round(combined, 4)
            results.append(r)

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:limit]

    def get_chunk(self, chunk_id: str) -> dict[str, Any] | None:
        """Get a single prose chunk by ID."""
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM prose_chunks WHERE chunk_id = ?",
                (chunk_id,),
            ).fetchone()
            return self._hydrate_row(row) if row else None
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
            return [self._hydrate_row(r) for r in rows]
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
    """Simple tokenizer — lowercase, split on non-alphanumeric, filter short tokens."""
    if not text:
        return []
    text = text.lower()
    tokens = re.findall(r"[a-z0-9\uac00-\ud7af]+", text)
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
