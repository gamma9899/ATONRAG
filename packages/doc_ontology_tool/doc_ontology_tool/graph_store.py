"""SQLite-backed search-oriented ontology graph store."""

from __future__ import annotations

import json
import math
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

                CREATE TABLE IF NOT EXISTS key_clusters (
                    cluster_id TEXT PRIMARY KEY,
                    canonical_label TEXT NOT NULL,
                    aliases_json TEXT DEFAULT '[]',
                    member_node_ids_json TEXT DEFAULT '[]',
                    member_keys_json TEXT DEFAULT '[]',
                    entity_scopes_json TEXT DEFAULT '[]',
                    sample_exp TEXT DEFAULT '',
                    search_text TEXT DEFAULT '',
                    metadata_json TEXT DEFAULT '{}'
                );

                CREATE TABLE IF NOT EXISTS file_state (
                    source_doc TEXT PRIMARY KEY,
                    sha256 TEXT NOT NULL,
                    rel_path TEXT DEFAULT '',
                    tags_json TEXT DEFAULT '[]',
                    acl_groups_json TEXT DEFAULT '[]',
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE INDEX IF NOT EXISTS idx_nodes_kind ON ontology_nodes(kind);
                CREATE INDEX IF NOT EXISTS idx_nodes_label ON ontology_nodes(label);
                CREATE INDEX IF NOT EXISTS idx_nodes_source_doc ON ontology_nodes(source_doc);
                CREATE INDEX IF NOT EXISTS idx_edges_src ON ontology_edges(src);
                CREATE INDEX IF NOT EXISTS idx_edges_dst ON ontology_edges(dst);
                CREATE INDEX IF NOT EXISTS idx_edges_rel ON ontology_edges(relation);
                CREATE INDEX IF NOT EXISTS idx_kc_label ON key_clusters(canonical_label);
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

    def upsert_key_clusters(self, clusters: list[dict[str, Any]]) -> int:
        """Persist KeyCluster rows (replacing prior definitions)."""
        conn = self._connect()
        try:
            conn.execute("DELETE FROM key_clusters")
            if clusters:
                rows_data = [
                    (
                        str(c["cluster_id"]),
                        str(c["canonical_label"]),
                        json.dumps(c.get("aliases") or [], ensure_ascii=False),
                        json.dumps(c.get("member_node_ids") or [], ensure_ascii=False),
                        json.dumps(c.get("member_keys") or [], ensure_ascii=False),
                        json.dumps(c.get("entity_scopes") or [], ensure_ascii=False),
                        str(c.get("sample_exp") or ""),
                        str(c.get("search_text") or ""),
                        json.dumps(c.get("metadata") or {}, ensure_ascii=False),
                    )
                    for c in clusters
                ]
                conn.executemany(
                    """
                    INSERT OR REPLACE INTO key_clusters
                    (cluster_id, canonical_label, aliases_json, member_node_ids_json,
                     member_keys_json, entity_scopes_json, sample_exp, search_text, metadata_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    rows_data,
                )
            conn.commit()
            return len(clusters)
        finally:
            self._close(conn)

    def list_key_clusters(self) -> list[dict[str, Any]]:
        """Return all persisted KeyCluster records."""
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM key_clusters").fetchall()
        finally:
            self._close(conn)
        out: list[dict[str, Any]] = []
        for r in rows:
            def _load(col: str, default: Any) -> Any:
                try:
                    return json.loads(r[col] or json.dumps(default))
                except json.JSONDecodeError:
                    return default

            out.append(
                {
                    "cluster_id": r["cluster_id"],
                    "canonical_label": r["canonical_label"],
                    "aliases": _load("aliases_json", []),
                    "member_node_ids": _load("member_node_ids_json", []),
                    "member_keys": _load("member_keys_json", []),
                    "entity_scopes": _load("entity_scopes_json", []),
                    "sample_exp": r["sample_exp"] or "",
                    "search_text": r["search_text"] or "",
                    "metadata": _load("metadata_json", {}),
                }
            )
        return out

    def weighted_traverse(
        self,
        seed_scores: dict[str, float],
        *,
        max_hops: int = 2,
        top_k_nodes: int = 35,
        min_score: float = 0.08,
        intent_boosts: dict[str, float] | None = None,
        excluded_source_docs: set[str] | list[str] | None = None,
        ontology_rules: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Single-batch weighted traversal using resolved EDGE_RULE_SPECS weights, decay & hub dampening."""
        from doc_ontology_tool.rules import resolve_ontology_rules

        resolved_ont = resolve_ontology_rules(ontology_rules)
        eff_edge_specs = resolved_ont["edge_specs"]
        eff_weight_overrides = resolved_ont["edge_weight_overrides"]

        conn = self._connect()
        try:
            node_rows = conn.execute("SELECT * FROM ontology_nodes").fetchall()
            edge_rows = conn.execute("SELECT * FROM ontology_edges").fetchall()
        finally:
            self._close(conn)

        excluded_set = {Path(str(d)).name for d in (excluded_source_docs or []) if str(d).strip()}
        node_by_id: dict[str, OntologyNode] = {}
        for r in node_rows:
            n = self._hydrate_node(r)
            s_doc = str(n.get("source_doc") or "").strip()
            if excluded_set and s_doc and Path(s_doc).name in excluded_set:
                continue
            node_by_id[n["node_id"]] = n
        all_edges: list[OntologyEdge] = [
            e
            for er in edge_rows
            if (e := self._hydrate_edge(er))["src"] in node_by_id and e["dst"] in node_by_id
        ]

        adj: dict[str, list[tuple[OntologyEdge, str]]] = {}
        degree: dict[str, int] = {}
        for edge in all_edges:
            s_id, d_id = edge["src"], edge["dst"]
            adj.setdefault(s_id, []).append((edge, d_id))
            adj.setdefault(d_id, []).append((edge, s_id))
            degree[s_id] = degree.get(s_id, 0) + 1
            degree[d_id] = degree.get(d_id, 0) + 1

        boosts = intent_boosts or {}
        best_scores: dict[str, float] = {}
        visited_hops: dict[str, int] = {}
        pruned_map: dict[str, dict[str, Any]] = {}
        frontier: list[tuple[str, int, float]] = []

        for sid, raw_sc in sorted(seed_scores.items(), key=lambda kv: kv[1], reverse=True):
            if sid in node_by_id and raw_sc > 0:
                sc = round(float(raw_sc), 5)
                best_scores[sid] = sc
                visited_hops[sid] = 0
                frontier.append((sid, 0, sc))

        while frontier:
            cur_id, depth, cur_score = frontier.pop(0)
            if depth >= max_hops:
                continue
            for edge, nbr_id in adj.get(cur_id, []):
                if nbr_id not in node_by_id:
                    continue
                rel = str(edge.get("relation", ""))
                spec = eff_edge_specs.get(rel) or {}
                hop_decay = float(spec.get("hop_decay", 0.5))
                if rel == "supersedes" or hop_decay <= 0.0:
                    continue
                edge_weight = float(edge.get("weight", spec.get("default_weight", 0.5)))
                if rel in eff_weight_overrides:
                    edge_weight = float(eff_weight_overrides[rel])
                intent_boost = float(boosts.get(rel, 1.0))
                hub_factor = min(1.0, 2.0 / math.sqrt(max(1, degree.get(nbr_id, 1))))
                cand_score = cur_score * edge_weight * hop_decay * intent_boost * hub_factor

                if cand_score < min_score:
                    if nbr_id not in best_scores:
                        prev_p = pruned_map.get(nbr_id)
                        if prev_p is None or cand_score > prev_p["score"]:
                            pruned_map[nbr_id] = {
                                "node_id": nbr_id,
                                "label": node_by_id[nbr_id].get("label", nbr_id),
                                "kind": node_by_id[nbr_id].get("kind", ""),
                                "score": round(cand_score, 5),
                                "reason_code": "below_threshold",
                                "relation": rel,
                            }
                    continue

                prev_sc = best_scores.get(nbr_id)
                if prev_sc is None or cand_score > prev_sc * 1.01:
                    best_scores[nbr_id] = round(cand_score, 5)
                    pruned_map.pop(nbr_id, None)
                    if nbr_id not in visited_hops or depth + 1 < visited_hops[nbr_id]:
                        visited_hops[nbr_id] = depth + 1
                    frontier.append((nbr_id, depth + 1, cand_score))

        # Keep top_k_nodes ranked by propagated score descending
        ranked_ids = sorted(
            best_scores.keys(),
            key=lambda nid: best_scores[nid],
            reverse=True,
        )
        kept_ids = set(ranked_ids[: max(1, top_k_nodes)])
        dropped_ids = list(ranked_ids[max(1, top_k_nodes) :])
        tbl_floor = max(min_score * 2.0, 0.15)
        promoted_tables = [
            nid
            for nid in dropped_ids
            if node_by_id[nid].get("kind") == "a_table" and best_scores[nid] >= tbl_floor
        ][:2]
        if promoted_tables:
            evict_candidates = [
                nid
                for nid in reversed(ranked_ids[: max(1, top_k_nodes)])
                if visited_hops.get(nid, 99) > 0 and node_by_id[nid].get("kind") == "concept"
            ]
            for tbl_id, evict_id in zip(promoted_tables, evict_candidates):
                kept_ids.remove(evict_id)
                kept_ids.add(tbl_id)
                dropped_ids.remove(tbl_id)
                dropped_ids.append(evict_id)
                pruned_map.pop(tbl_id, None)

        for dropped_id in dropped_ids:
            pruned_map[dropped_id] = {
                "node_id": dropped_id,
                "label": node_by_id[dropped_id].get("label", dropped_id),
                "kind": node_by_id[dropped_id].get("kind", ""),
                "score": best_scores[dropped_id],
                "reason_code": "below_top_k",
            }

        collected_edges: list[OntologyEdge] = []
        seen_edge_keys: set[tuple[str, str, str]] = set()
        for edge in all_edges:
            if edge["src"] in kept_ids and edge["dst"] in kept_ids:
                ek = (edge["src"], edge["dst"], edge["relation"])
                if ek not in seen_edge_keys:
                    seen_edge_keys.add(ek)
                    collected_edges.append(edge)

        kept_nodes = [node_by_id[nid] for nid in ranked_ids if nid in kept_ids]
        kept_hops = {nid: visited_hops[nid] for nid in kept_ids}
        kept_scores = {nid: best_scores[nid] for nid in kept_ids}
        pruned_nodes = sorted(pruned_map.values(), key=lambda x: x["score"], reverse=True)

        return {
            "nodes": kept_nodes,
            "edges": collected_edges,
            "visited_hops": kept_hops,
            "node_scores": kept_scores,
            "pruned_nodes": pruned_nodes,
        }

    def delete_nodes_by_source_doc(self, source_doc: str) -> int:
        """Delete all nodes belonging to a source document and their incident edges."""
        target = Path(str(source_doc)).name
        if not target:
            return 0
        conn = self._connect()
        try:
            rows = conn.execute("SELECT node_id, source_doc FROM ontology_nodes").fetchall()
            del_ids = [r["node_id"] for r in rows if r["source_doc"] and Path(str(r["source_doc"])).name == target]
            if del_ids:
                ph = ",".join("?" for _ in del_ids)
                conn.execute(f"DELETE FROM ontology_edges WHERE src IN ({ph}) OR dst IN ({ph})", del_ids + del_ids)
                conn.execute(f"DELETE FROM ontology_nodes WHERE node_id IN ({ph})", del_ids)
                conn.commit()
            return len(del_ids)
        finally:
            self._close(conn)

    def get_file_states(self) -> dict[str, dict[str, Any]]:
        conn = self._connect()
        try:
            rows = conn.execute("SELECT * FROM file_state").fetchall()
        finally:
            self._close(conn)
        out: dict[str, dict[str, Any]] = {}
        for r in rows:
            out[r["source_doc"]] = {
                "source_doc": r["source_doc"],
                "sha256": r["sha256"],
                "rel_path": r["rel_path"] or "",
                "tags": json.loads(r["tags_json"] or "[]"),
                "acl_groups": json.loads(r["acl_groups_json"] or "[]"),
                "updated_at": r["updated_at"],
            }
        return out

    def upsert_file_state(
        self,
        source_doc: str,
        sha256: str,
        *,
        rel_path: str = "",
        tags: list[str] | None = None,
        acl_groups: list[str] | None = None,
    ) -> None:
        conn = self._connect()
        try:
            conn.execute(
                """INSERT OR REPLACE INTO file_state
                   (source_doc, sha256, rel_path, tags_json, acl_groups_json)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    str(source_doc),
                    str(sha256),
                    str(rel_path),
                    json.dumps(list(tags or []), ensure_ascii=False),
                    json.dumps(list(acl_groups or []), ensure_ascii=False),
                ),
            )
            conn.commit()
        finally:
            self._close(conn)

    def delete_file_state(self, source_doc: str) -> None:
        conn = self._connect()
        try:
            conn.execute("DELETE FROM file_state WHERE source_doc = ?", (str(source_doc),))
            conn.commit()
        finally:
            self._close(conn)

    def clear_graph(self) -> None:
        """Clear graph nodes/edges/clusters while keeping file_state intact."""
        conn = self._connect()
        try:
            conn.executescript("""
                DELETE FROM key_clusters;
                DELETE FROM ontology_edges;
                DELETE FROM ontology_nodes;
            """)
            conn.commit()
        finally:
            self._close(conn)

    def clear(self) -> None:
        conn = self._connect()
        try:
            conn.executescript("""
                DELETE FROM key_clusters;
                DELETE FROM ontology_edges;
                DELETE FROM ontology_nodes;
                DELETE FROM file_state;
            """)
            conn.commit()
        finally:
            self._close(conn)
