"""SQLite-based document index — L2 keyword + lightweight hybrid vector search backend.

Tables:
    aliases      — term alias mappings (L1↔L2 bridge)
    prose_chunks — atomic prose chunks with loc, linked_a_nodes, embedding_json
    terms        — indexed terms with TF scores for BM25/TF-IDF search
"""

from __future__ import annotations

import json
import logging
import math
import sqlite3
from pathlib import Path
from typing import Any

from doc_index_tool.embedder import (
    BaseEmbedder,
    FastEmbedLocalEmbedder,
    LocalHashEmbedder,
    OpenAICompatibleEmbedder,
    cosine_similarity,
    create_embedder,
    tokenize_text,
)
from doc_index_tool.vector_backend import SQLiteLinearVectorBackend, VectorBackend

logger = logging.getLogger(__name__)

_tokenize = tokenize_text

def is_acl_allowed(doc_acl_groups: Any, user_groups: list[str] | set[str] | None) -> bool:
    """Return True if user_groups satisfies doc_acl_groups (None user_groups disables filtering)."""
    if user_groups is None:
        return True
    if not doc_acl_groups:
        return True
    if isinstance(doc_acl_groups, str):
        try:
            doc_acl_groups = json.loads(doc_acl_groups)
        except json.JSONDecodeError:
            doc_acl_groups = [doc_acl_groups]
    doc_set = {str(g).strip().lower() for g in (doc_acl_groups or []) if str(g).strip()}
    if not doc_set or "public" in doc_set:
        return True
    user_set = {str(g).strip().lower() for g in user_groups if str(g).strip()}
    return bool(doc_set & user_set)


__all__ = [
    "BaseEmbedder",
    "FastEmbedLocalEmbedder",
    "IndexDB",
    "LocalHashEmbedder",
    "OpenAICompatibleEmbedder",
    "SQLiteLinearVectorBackend",
    "VectorBackend",
    "_tokenize",
    "cosine_similarity",
    "create_embedder",
    "is_acl_allowed",
]


class IndexDB:
    """SQLite-based index for term aliases, prose chunks, and entity vectors.

    Thread-safe via per-call connections. File-based or in-memory.
    """

    def __init__(
        self,
        db_path: str | Path = ":memory:",
        *,
        embedder: Any = None,
        vector_backend: VectorBackend | None = None,
    ) -> None:
        self.db_path = str(db_path)
        self.embedder: Any = embedder if embedder is not None else create_embedder()
        self.vector_backend: VectorBackend = (
            vector_backend if vector_backend is not None else SQLiteLinearVectorBackend()
        )
        self._write_version: int = 0
        self._prose_cache_version: int = -1
        self._prose_cache: list[tuple[dict[str, Any], list[float]]] = []
        self._entity_cache_version: int = -1
        self._entity_cache: list[tuple[dict[str, Any], list[float]]] = []
        self.last_embedder_mismatch: bool = False
        self._mem_conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._mem_conn.row_factory = sqlite3.Row
        self._init_schema()
        cur_bid = str(getattr(self.vector_backend, "backend_id", "sqlite_linear"))
        if self.get_index_meta("vector_backend_id") != cur_bid:
            self.set_index_meta("vector_backend_id", cur_bid)

    def _connect(self) -> sqlite3.Connection:
        if self._mem_conn is not None:
            return self._mem_conn
        conn = sqlite3.connect(self.db_path, timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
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
                    is_superseded INTEGER DEFAULT 0,
                    chunk_kind TEXT DEFAULT 'narrative',
                    acl_groups_json TEXT DEFAULT '[]',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS terms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    term TEXT NOT NULL,
                    chunk_id TEXT NOT NULL,
                    tf REAL DEFAULT 0.0,
                    UNIQUE(term, chunk_id)
                );

                CREATE TABLE IF NOT EXISTS index_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS entity_vectors (
                    entity_id TEXT PRIMARY KEY,
                    entity_kind TEXT NOT NULL,
                    text TEXT NOT NULL,
                    embedding_json TEXT NOT NULL,
                    source_doc TEXT DEFAULT '',
                    is_superseded INTEGER DEFAULT 0,
                    acl_groups_json TEXT DEFAULT '[]',
                    metadata_json TEXT DEFAULT '{}',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE INDEX IF NOT EXISTS idx_aliases_canonical ON aliases(canonical);
                CREATE INDEX IF NOT EXISTS idx_aliases_alias ON aliases(alias);
                CREATE INDEX IF NOT EXISTS idx_terms_term ON terms(term);
                CREATE INDEX IF NOT EXISTS idx_prose_source ON prose_chunks(source_path);
                CREATE INDEX IF NOT EXISTS idx_entity_vec_kind ON entity_vectors(entity_kind);
            """)
            # Safe schema migration for pre-existing DBs
            cols = {r["name"] for r in conn.execute("PRAGMA table_info(prose_chunks)").fetchall()}
            if "loc" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN loc TEXT DEFAULT ''")
            if "linked_a_nodes" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN linked_a_nodes TEXT DEFAULT '[]'")
            if "embedding_json" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN embedding_json TEXT DEFAULT ''")
            if "is_superseded" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN is_superseded INTEGER DEFAULT 0")
            if "chunk_kind" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN chunk_kind TEXT DEFAULT 'narrative'")
            if "acl_groups_json" not in cols:
                conn.execute("ALTER TABLE prose_chunks ADD COLUMN acl_groups_json TEXT DEFAULT '[]'")
            ev_cols = {r["name"] for r in conn.execute("PRAGMA table_info(entity_vectors)").fetchall()}
            if "acl_groups_json" not in ev_cols:
                conn.execute("ALTER TABLE entity_vectors ADD COLUMN acl_groups_json TEXT DEFAULT '[]'")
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

    # --- Index metadata & embedder compatibility ---

    def set_index_meta(self, key: str, value: str) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "INSERT OR REPLACE INTO index_meta (key, value) VALUES (?, ?)",
                (str(key), str(value)),
            )
            conn.commit()
        finally:
            self._close(conn)

    def get_index_meta(self, key: str) -> str | None:
        conn = self._connect()
        try:
            row = conn.execute("SELECT value FROM index_meta WHERE key = ?", (str(key),)).fetchone()
            return str(row["value"]) if row else None
        finally:
            self._close(conn)

    def get_embedder_meta(self) -> dict[str, Any]:
        dim_raw = self.get_index_meta("embedding_dim")
        return {
            "embedder_id": self.get_index_meta("embedder_id"),
            "embedding_dim": int(dim_raw) if dim_raw and dim_raw.isdigit() else None,
        }

    def _record_embedder_meta(self, conn: sqlite3.Connection, vec: list[float]) -> None:
        if not vec:
            return
        emb_id = str(getattr(self.embedder, "embedder_id", "unknown"))
        existing_id = conn.execute("SELECT value FROM index_meta WHERE key = 'embedder_id'").fetchone()
        existing_dim = conn.execute("SELECT value FROM index_meta WHERE key = 'embedding_dim'").fetchone()
        if existing_id is None:
            conn.execute(
                "INSERT OR REPLACE INTO index_meta (key, value) VALUES ('embedder_id', ?)",
                (emb_id,),
            )
        if existing_dim is None:
            conn.execute(
                "INSERT OR REPLACE INTO index_meta (key, value) VALUES ('embedding_dim', ?)",
                (str(len(vec)),),
            )

    def _check_embedder_compatibility(self, query_vec: list[float]) -> bool:
        stored_id = self.get_index_meta("embedder_id")
        stored_dim_raw = self.get_index_meta("embedding_dim")
        cur_id = str(getattr(self.embedder, "embedder_id", "unknown"))
        cur_dim = len(query_vec)
        mismatch = False
        if stored_id and stored_id != cur_id:
            logger.warning(
                "Embedder ID mismatch: index='%s' vs query='%s'. Degrading safely to BM25-only.",
                stored_id,
                cur_id,
            )
            mismatch = True
        elif stored_dim_raw and stored_dim_raw.isdigit() and cur_dim != int(stored_dim_raw):
            logger.warning(
                "Embedding dim mismatch: index=%s vs query=%s. Degrading safely to BM25-only.",
                stored_dim_raw,
                cur_dim,
            )
            mismatch = True
        self.last_embedder_mismatch = mismatch
        return not mismatch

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
        is_superseded: bool = False,
        chunk_kind: str = "narrative",
        acl_groups: list[str] | None = None,
    ) -> None:
        """Add a prose chunk, index its terms, and store embedding + A-path linkages."""
        tokens = _tokenize(text)
        token_str = " ".join(tokens)
        emb = embedding if embedding is not None else self.embedder.embed(text)
        emb_json = json.dumps(emb)
        linked_json = json.dumps(linked_a_nodes or [], ensure_ascii=False)
        acl_json = json.dumps(list(acl_groups or []), ensure_ascii=False)
        sup_flag = 1 if is_superseded else 0

        conn = self._connect()
        try:
            conn.execute(
                """INSERT OR REPLACE INTO prose_chunks
                   (chunk_id, source_path, source_tag, text, tokens, page, block_id, loc,
                    linked_a_nodes, embedding_json, is_superseded, chunk_kind, acl_groups_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    chunk_id,
                    source_path,
                    source_tag,
                    text,
                    token_str,
                    page,
                    block_id,
                    loc,
                    linked_json,
                    emb_json,
                    sup_flag,
                    chunk_kind or "narrative",
                    acl_json,
                ),
            )
            self._record_embedder_meta(conn, emb)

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
            self._write_version += 1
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
                is_superseded=bool(chunk.get("is_superseded", False)),
                chunk_kind=str(chunk.get("chunk_kind", "narrative") or "narrative"),
                acl_groups=chunk.get("acl_groups"),
            )

    # --- Entity vector operations (concept_cluster, a_fact, a_table) ---

    def upsert_entity_vector(
        self,
        entity_id: str,
        entity_kind: str,
        text: str,
        *,
        source_doc: str = "",
        is_superseded: bool = False,
        acl_groups: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        embedding: list[float] | None = None,
    ) -> None:
        """Insert or update a single entity vector."""
        vec = embedding if embedding is not None else self.embedder.embed(text)
        conn = self._connect()
        try:
            conn.execute(
                """INSERT OR REPLACE INTO entity_vectors
                   (entity_id, entity_kind, text, embedding_json, source_doc, is_superseded, acl_groups_json, metadata_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    entity_id,
                    entity_kind,
                    text,
                    json.dumps(vec),
                    source_doc,
                    1 if is_superseded else 0,
                    json.dumps(list(acl_groups or []), ensure_ascii=False),
                    json.dumps(metadata or {}, ensure_ascii=False),
                ),
            )
            self._record_embedder_meta(conn, vec)
            conn.commit()
            self._write_version += 1
        finally:
            self._close(conn)

    def upsert_entity_vectors_batch(self, items: list[dict[str, Any]]) -> int:
        """Batch embed and upsert entity vectors using embedder.embed_batch()."""
        if not items:
            return 0
        need_embed_idx = [i for i, it in enumerate(items) if it.get("embedding") is None]
        computed_vecs: dict[int, list[float]] = {}
        if need_embed_idx:
            texts = [str(items[i].get("text", "")) for i in need_embed_idx]
            vecs = self.embedder.embed_batch(texts)
            for idx, vec in zip(need_embed_idx, vecs):
                computed_vecs[idx] = vec

        rows_data: list[tuple[Any, ...]] = []
        sample_vec: list[float] = []
        for i, it in enumerate(items):
            vec = it.get("embedding") if it.get("embedding") is not None else computed_vecs.get(i, [])
            if not sample_vec and vec:
                sample_vec = vec
            rows_data.append(
                (
                    str(it["entity_id"]),
                    str(it.get("entity_kind", "concept_cluster")),
                    str(it.get("text", "")),
                    json.dumps(vec),
                    str(it.get("source_doc", "")),
                    1 if it.get("is_superseded", False) else 0,
                    json.dumps(list(it.get("acl_groups") or []), ensure_ascii=False),
                    json.dumps(it.get("metadata") or {}, ensure_ascii=False),
                )
            )

        conn = self._connect()
        try:
            conn.executemany(
                """INSERT OR REPLACE INTO entity_vectors
                   (entity_id, entity_kind, text, embedding_json, source_doc, is_superseded, acl_groups_json, metadata_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                rows_data,
            )
            if sample_vec:
                self._record_embedder_meta(conn, sample_vec)
            conn.commit()
            self._write_version += 1
            return len(rows_data)
        finally:
            self._close(conn)

    def _load_entity_cache(self) -> list[tuple[dict[str, Any], list[float]]]:
        if self._entity_cache_version == self._write_version:
            return self._entity_cache
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM entity_vectors").fetchall()
        finally:
            self._close(conn)
        cache: list[tuple[dict[str, Any], list[float]]] = []
        for row in rows:
            d = dict(row)
            try:
                d["metadata"] = json.loads(d.get("metadata_json") or "{}")
            except json.JSONDecodeError:
                d["metadata"] = {}
            try:
                vec = json.loads(d.get("embedding_json") or "[]")
            except json.JSONDecodeError:
                vec = []
            cache.append((d, vec))
        self._entity_cache = cache
        self._entity_cache_version = self._write_version
        return cache

    def search_entity_vectors(
        self,
        query: str,
        *,
        entity_kinds: list[str] | set[str] | None = None,
        limit: int = 10,
        excluded_source_docs: list[str] | set[str] | None = None,
        exclude_superseded: bool = True,
        min_score: float = 0.0,
        user_groups: list[str] | set[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Cosine-similarity search over cached entity vectors with embedder & ACL guards."""
        if not query or not query.strip():
            return []
        q_vec = self.embedder.embed(query)
        if not self._check_embedder_compatibility(q_vec):
            return []
        kind_set = set(entity_kinds) if entity_kinds else None
        excluded_set = {Path(str(d)).name for d in (excluded_source_docs or []) if str(d).strip()}

        def _filter_entity(rec: dict[str, Any]) -> bool:
            if kind_set and rec.get("entity_kind") not in kind_set:
                return False
            if exclude_superseded and int(rec.get("is_superseded") or 0) == 1:
                return False
            if excluded_set and rec.get("source_doc"):
                if Path(str(rec["source_doc"])).name in excluded_set:
                    return False
            if not is_acl_allowed(rec.get("acl_groups_json"), user_groups):
                return False
            return True

        hits = self.vector_backend.search(
            q_vec,
            self._load_entity_cache(),
            limit=limit,
            min_score=min_score,
            id_key="entity_id",
            filter_fn=_filter_entity,
        )
        results: list[dict[str, Any]] = []
        for rec, sim in hits:
            out = dict(rec)
            out["score"] = round(sim, 4)
            results.append(out)
        return results

    def delete_by_source_doc(self, source_doc: str) -> int:
        """Delete prose chunks, terms, and entity vectors belonging to a source document basename."""
        target = Path(str(source_doc)).name
        if not target:
            return 0
        conn = self._connect()
        try:
            rows = conn.execute("SELECT chunk_id, source_path FROM prose_chunks").fetchall()
            del_chunk_ids = [r["chunk_id"] for r in rows if Path(str(r["source_path"] or "")).name == target]
            if del_chunk_ids:
                ph = ",".join("?" for _ in del_chunk_ids)
                conn.execute(f"DELETE FROM terms WHERE chunk_id IN ({ph})", del_chunk_ids)
                conn.execute(f"DELETE FROM prose_chunks WHERE chunk_id IN ({ph})", del_chunk_ids)
            ev_rows = conn.execute("SELECT entity_id, source_doc FROM entity_vectors").fetchall()
            del_ev_ids = [
                r["entity_id"]
                for r in ev_rows
                if r["source_doc"] and Path(str(r["source_doc"])).name == target
            ]
            if del_ev_ids:
                ph_e = ",".join("?" for _ in del_ev_ids)
                conn.execute(f"DELETE FROM entity_vectors WHERE entity_id IN ({ph_e})", del_ev_ids)
            conn.commit()
            if del_chunk_ids or del_ev_ids:
                self._write_version += 1
            return len(del_chunk_ids) + len(del_ev_ids)
        finally:
            self._close(conn)

    def mark_superseded_sources(self, source_docs: list[str] | set[str]) -> int:
        """Mark prose chunks and entity vectors belonging to quarantined superseded source documents."""
        sup_names = {Path(str(d)).name for d in (source_docs or []) if str(d).strip()}
        conn = self._connect()
        try:
            rows = conn.execute("SELECT chunk_id, source_path FROM prose_chunks").fetchall()
            marked = 0
            updates: list[tuple[int, str]] = []
            for r in rows:
                doc_name = Path(str(r["source_path"] or "")).name
                flag = 1 if doc_name in sup_names else 0
                if flag == 1:
                    marked += 1
                updates.append((flag, r["chunk_id"]))
            if updates:
                conn.executemany(
                    "UPDATE prose_chunks SET is_superseded = ? WHERE chunk_id = ?",
                    updates,
                )
            ev_rows = conn.execute("SELECT entity_id, source_doc FROM entity_vectors").fetchall()
            ev_updates: list[tuple[int, str]] = []
            for er in ev_rows:
                s_doc = str(er["source_doc"] or "")
                if not s_doc:
                    continue
                ev_flag = 1 if Path(s_doc).name in sup_names else 0
                ev_updates.append((ev_flag, er["entity_id"]))
            if ev_updates:
                conn.executemany(
                    "UPDATE entity_vectors SET is_superseded = ? WHERE entity_id = ?",
                    ev_updates,
                )
            conn.commit()
            self._write_version += 1
            return marked
        finally:
            self._close(conn)

    def count_active_chunks_for_sources(self, source_docs: list[str] | set[str]) -> int:
        """Count non-superseded prose chunks matching any basename in source_docs."""
        sup_names = {Path(str(d)).name for d in (source_docs or []) if str(d).strip()}
        if not sup_names:
            return 0
        conn = self._connect()
        try:
            rows = conn.execute("SELECT source_path, is_superseded FROM prose_chunks").fetchall()
            return sum(
                1
                for r in rows
                if int(r["is_superseded"] or 0) == 0 and Path(str(r["source_path"] or "")).name in sup_names
            )
        finally:
            self._close(conn)

    def _hydrate_row(self, row: sqlite3.Row) -> dict[str, Any]:
        r = dict(row)
        raw_links = r.get("linked_a_nodes") or "[]"
        if isinstance(raw_links, str):
            try:
                r["linked_a_nodes"] = json.loads(raw_links)
            except json.JSONDecodeError:
                r["linked_a_nodes"] = []
        raw_acl = r.get("acl_groups_json") or "[]"
        if isinstance(raw_acl, str):
            try:
                r["acl_groups"] = json.loads(raw_acl)
            except json.JSONDecodeError:
                r["acl_groups"] = []
        return r

    def _is_excluded_row(
        self,
        row_dict: dict[str, Any],
        excluded_set: set[str],
        exclude_superseded: bool,
        user_groups: list[str] | set[str] | None = None,
    ) -> bool:
        if exclude_superseded and int(row_dict.get("is_superseded") or 0) == 1:
            return True
        if excluded_set:
            doc_name = Path(str(row_dict.get("source_path") or "")).name
            if doc_name in excluded_set or str(row_dict.get("source_path") or "") in excluded_set:
                return True
        if not is_acl_allowed(row_dict.get("acl_groups") or row_dict.get("acl_groups_json"), user_groups):
            return True
        return False

    def search_prose(
        self,
        query: str,
        *,
        limit: int = 10,
        source_tags: list[str] | None = None,
        excluded_source_docs: list[str] | set[str] | None = None,
        exclude_superseded: bool = True,
        user_groups: list[str] | set[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Search prose chunks by keyword matching (BM25-style) with ACL pre-filtering."""
        query_tokens = _tokenize(query)
        if not query_tokens:
            return []

        excluded_set = {Path(str(d)).name for d in (excluded_source_docs or []) if str(d).strip()}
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

            sorted_ids = sorted(chunk_scores, key=chunk_scores.get, reverse=True)
            placeholders = ",".join("?" * len(sorted_ids))

            query_sql = f"SELECT * FROM prose_chunks WHERE chunk_id IN ({placeholders})"
            rows = conn.execute(query_sql, sorted_ids).fetchall()

            results = []
            for row in rows:
                r = self._hydrate_row(row)
                if self._is_excluded_row(r, excluded_set, exclude_superseded, user_groups=user_groups):
                    continue
                if source_tags and r.get("source_tag") not in source_tags:
                    continue
                r["score"] = chunk_scores.get(r["chunk_id"], 0)
                results.append(r)

            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:limit]
        finally:
            self._close(conn)

    def _load_prose_cache(self) -> list[tuple[dict[str, Any], list[float]]]:
        if self._prose_cache_version == self._write_version:
            return self._prose_cache
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM prose_chunks").fetchall()
        finally:
            self._close(conn)
        cache: list[tuple[dict[str, Any], list[float]]] = []
        for row in rows:
            r = self._hydrate_row(row)
            emb_vec: list[float] = []
            raw_emb = r.get("embedding_json") or ""
            if raw_emb:
                try:
                    emb_vec = json.loads(raw_emb)
                except json.JSONDecodeError:
                    emb_vec = []
            if not emb_vec:
                emb_vec = self.embedder.embed(r.get("text", ""))
            cache.append((r, emb_vec))
        self._prose_cache = cache
        self._prose_cache_version = self._write_version
        return cache

    def search_hybrid(
        self,
        query: str,
        *,
        limit: int = 10,
        source_tags: list[str] | None = None,
        alpha: float = 0.6,
        excluded_source_docs: list[str] | set[str] | None = None,
        exclude_superseded: bool = True,
        user_groups: list[str] | set[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Hybrid search combining normalized BM25 score and cached cosine vector similarity with ACL pre-filter."""
        if not query or not query.strip():
            return []

        excluded_set = {Path(str(d)).name for d in (excluded_source_docs or []) if str(d).strip()}
        bm25_hits = self.search_prose(
            query,
            limit=max(limit * 3, 20),
            source_tags=source_tags,
            excluded_source_docs=excluded_set,
            exclude_superseded=exclude_superseded,
            user_groups=user_groups,
        )
        bm25_map = {h["chunk_id"]: float(h.get("score", 0.0)) for h in bm25_hits}
        max_bm25 = max(bm25_map.values(), default=0.0)

        q_vec = self.embedder.embed(query)
        vec_compatible = self._check_embedder_compatibility(q_vec)

        results: list[dict[str, Any]] = []
        for cached_row, emb_vec in self._load_prose_cache():
            r = dict(cached_row)
            if self._is_excluded_row(r, excluded_set, exclude_superseded, user_groups=user_groups):
                continue
            if source_tags and r.get("source_tag") not in source_tags:
                continue
            cid = r["chunk_id"]
            bm25_norm = (bm25_map.get(cid, 0.0) / max_bm25) if max_bm25 > 0 else 0.0

            if vec_compatible:
                vec_sim = max(0.0, cosine_similarity(q_vec, emb_vec))
                combined = alpha * bm25_norm + (1.0 - alpha) * vec_sim
            else:
                vec_sim = 0.0
                combined = bm25_norm
                r["embedder_mismatch"] = True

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

    def entity_vector_count(self) -> int:
        """Total number of indexed entity vectors."""
        conn = self._connect()
        try:
            return conn.execute("SELECT COUNT(*) as cnt FROM entity_vectors").fetchone()["cnt"]
        finally:
            self._close(conn)

    def clear(self) -> None:
        """Clear all data including entity vectors and index metadata."""
        conn = self._connect()
        try:
            conn.executescript("""
                DELETE FROM aliases;
                DELETE FROM prose_chunks;
                DELETE FROM terms;
                DELETE FROM entity_vectors;
                DELETE FROM index_meta;
            """)
            conn.commit()
            self._write_version += 1
            self.last_embedder_mismatch = False
        finally:
            self._close(conn)
