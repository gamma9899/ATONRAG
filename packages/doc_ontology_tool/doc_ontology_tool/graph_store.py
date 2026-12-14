"""SQLite-backed search-oriented ontology graph store."""

from __future__ import annotations

import json
import sqlite3
from collections import deque
from pathlib import Path
from typing import Any

from doc_ontology_tool.schema import OntologyEdge, OntologyNode


class OntologyStore:
    """Persistent or in-memory SQLite store for lightweight ontology nodes & edges."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self.db_path = str(db_path)
        self._mem_conn: sqlite3.Connection | None = None
        if self.db_path == ":memory:":
            self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._mem_conn.row_factory = sqlite3.Row
        else:
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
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
                CREATE TABLE IF NOT EXISTS ontology_nodes (
                    node_id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    label TEXT NOT NULL,
                    source_doc TEXT DEFAULT '',
                    loc TEXT DEFAULT '',
                    exp TEXT DEFAULT '',
                    status TEXT DEFAULT '',
                    as_of TEXT DEFAULT '',
                    payload_json TEXT DEFAULT '{}'
                );

                CREATE TABLE IF NOT EXISTS ontology_edges (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    src TEXT NOT NULL,
                    dst TEXT NOT NULL,
                    relation TEXT NOT NULL,
                    weight REAL DEFAULT 1.0,
                    origin TEXT DEFAULT 'exp',
                    metadata_json TEXT DEFAULT '{}',
                    UNIQUE(src, dst, relation)
                );

                CREATE INDEX IF NOT EXISTS idx_nodes_kind ON ontology_nodes(kind);
                CREATE INDEX IF NOT EXISTS idx_nodes_label ON ontology_nodes(label);
                CREATE INDEX IF NOT EXISTS idx_edges_src ON ontology_edges(src);
                CREATE INDEX IF NOT EXISTS idx_edges_dst ON ontology_edges(dst);
                CREATE INDEX IF NOT EXISTS idx_edges_rel ON ontology_edges(relation);
            """)
            conn.commit()
        finally:
            self._close(conn)

    def _hydrate_node(self, row: sqlite3.Row) -> OntologyNode:
        payload: dict[str, Any] = {}
        try:
            payload = json.loads(row["payload_json"] or "{}")
        except json.JSONDecodeError:
            payload = {}
        return {
            "node_id": row["node_id"],
            "kind": row["kind"],
            "label": row["label"],
            "source_doc": row["source_doc"] or "",
            "loc": row["loc"] or "",
            "exp": row["exp"] or "",
            "status": row["status"] or "",
            "as_of": row["as_of"] or "",
            "payload": payload,
        }

    def _hydrate_edge(self, row: sqlite3.Row) -> OntologyEdge:
        meta: dict[str, Any] = {}
        try:
            meta = json.loads(row["metadata_json"] or "{}")
        except json.JSONDecodeError:
            meta = {}
        return {
            "src": row["src"],
            "dst": row["dst"],
            "relation": row["relation"],
            "weight": float(row["weight"]),
            "origin": row["origin"],
            "metadata": meta,
        }

    def upsert_node(self, node: OntologyNode) -> None:
        conn = self._connect()
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO ontology_nodes
                (node_id, kind, label, source_doc, loc, exp, status, as_of, payload_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    node["node_id"],
                    node.get("kind", "concept"),
                    node.get("label", node["node_id"]),
                    node.get("source_doc", ""),
                    node.get("loc", ""),
                    node.get("exp", ""),
                    node.get("status", ""),
                    node.get("as_of", ""),
                    json.dumps(node.get("payload") or {}, ensure_ascii=False),
                ),
            )
            conn.commit()
        finally:
            self._close(conn)

    def upsert_edge(self, edge: OntologyEdge) -> None:
        conn = self._connect()
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO ontology_edges
                (src, dst, relation, weight, origin, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    edge["src"],
                    edge["dst"],
                    edge["relation"],
                    float(edge.get("weight", 1.0)),
                    edge.get("origin", "exp"),
                    json.dumps(edge.get("metadata") or {}, ensure_ascii=False),
                ),
            )
            conn.commit()
        finally:
            self._close(conn)

    def get_node(self, node_id: str) -> OntologyNode | None:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT * FROM ontology_nodes WHERE node_id = ?",
                (node_id,),
            ).fetchone()
            return self._hydrate_node(row) if row else None
        finally:
            self._close(conn)

    def list_nodes(self, kind: str | None = None) -> list[OntologyNode]:
        conn = self._connect()
        try:
            if kind:
                rows = conn.execute(
                    "SELECT * FROM ontology_nodes WHERE kind = ?",
                    (kind,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM ontology_nodes").fetchall()
            return [self._hydrate_node(r) for r in rows]
        finally:
            self._close(conn)

    def list_edges(self, relation: str | None = None) -> list[OntologyEdge]:
        conn = self._connect()
        try:
            if relation:
                rows = conn.execute(
                    "SELECT * FROM ontology_edges WHERE relation = ?",
                    (relation,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM ontology_edges").fetchall()
            return [self._hydrate_edge(r) for r in rows]
        finally:
            self._close(conn)

    def neighbors(
        self,
        node_id: str,
        *,
        relations: list[str] | None = None,
        direction: str = "both",
    ) -> list[tuple[OntologyEdge, OntologyNode]]:
        """Return adjacent (edge, neighbor_node) pairs."""
        conn = self._connect()
        try:
            clauses: list[str] = []
            params: list[Any] = []
            if direction == "out":
                clauses.append("src = ?")
                params.append(node_id)
            elif direction == "in":
                clauses.append("dst = ?")
                params.append(node_id)
            else:
                clauses.append("(src = ? OR dst = ?)")
                params.extend([node_id, node_id])

            if relations:
                ph = ",".join("?" for _ in relations)
                clauses.append(f"relation IN ({ph})")
                params.extend(relations)

            sql = f"SELECT * FROM ontology_edges WHERE {' AND '.join(clauses)}"
            edge_rows = conn.execute(sql, params).fetchall()

            results: list[tuple[OntologyEdge, OntologyNode]] = []
            for er in edge_rows:
                edge = self._hydrate_edge(er)
                other_id = edge["dst"] if edge["src"] == node_id else edge["src"]
                n_row = conn.execute(
                    "SELECT * FROM ontology_nodes WHERE node_id = ?",
                    (other_id,),
                ).fetchone()
                if n_row:
                    results.append((edge, self._hydrate_node(n_row)))
            return results
        finally:
            self._close(conn)

    def bfs_traverse(
        self,
        seed_ids: list[str],
        *,
        max_hops: int = 2,
    ) -> dict[str, Any]:
        """Traverse graph outward from seed node IDs up to max_hops."""
        visited_hops: dict[str, int] = {}
        queue: deque[tuple[str, int]] = deque()
        for sid in seed_ids:
            if sid not in visited_hops and self.get_node(sid) is not None:
                visited_hops[sid] = 0
                queue.append((sid, 0))

        collected_edges: list[OntologyEdge] = []
        seen_edge_keys: set[tuple[str, str, str]] = set()

        while queue:
            cur_id, depth = queue.popleft()
            if depth >= max_hops:
                continue
            for edge, nbr in self.neighbors(cur_id, direction="both"):
                ek = (edge["src"], edge["dst"], edge["relation"])
                if ek not in seen_edge_keys:
                    seen_edge_keys.add(ek)
                    collected_edges.append(edge)
                nid = nbr["node_id"]
                if nid not in visited_hops:
                    visited_hops[nid] = depth + 1
                    queue.append((nid, depth + 1))

        # Also include intra-subgraph supersedes / same_source_doc edges between collected nodes
        all_node_ids = set(visited_hops.keys())
        for edge in self.list_edges():
            if edge["src"] in all_node_ids and edge["dst"] in all_node_ids:
                ek = (edge["src"], edge["dst"], edge["relation"])
                if ek not in seen_edge_keys:
                    seen_edge_keys.add(ek)
                    collected_edges.append(edge)

        nodes = [n for nid in visited_hops if (n := self.get_node(nid)) is not None]
        return {
            "nodes": nodes,
            "edges": collected_edges,
            "visited_hops": visited_hops,
        }

    def to_graph_dict(self) -> dict[str, Any]:
        """Serialize full ontology graph for API & UI visualization."""
        nodes = self.list_nodes()
        edges = self.list_edges()
        counts_by_kind: dict[str, int] = {}
        for n in nodes:
            k = n.get("kind", "unknown")
            counts_by_kind[k] = counts_by_kind.get(k, 0) + 1
        counts_by_rel: dict[str, int] = {}
        for e in edges:
            r = e.get("relation", "unknown")
            counts_by_rel[r] = counts_by_rel.get(r, 0) + 1
        return {
            "nodes": nodes,
            "edges": edges,
            "stats": {
                "total_nodes": len(nodes),
                "total_edges": len(edges),
                "by_kind": counts_by_kind,
                "by_relation": counts_by_rel,
            },
        }

    def clear(self) -> None:
        conn = self._connect()
        try:
            conn.executescript("""
                DELETE FROM ontology_edges;
                DELETE FROM ontology_nodes;
            """)
            conn.commit()
        finally:
            self._close(conn)
