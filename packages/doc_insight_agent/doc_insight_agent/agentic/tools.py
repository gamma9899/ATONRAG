"""Agentic workflow tools (v2): Ontology expansion, A-path facts, B-path RAG, Tabular SQL/CSV query, and Cross-Check.

INVARIANT: Zero tenant-specific strings inside packages/. Numerical math delegates strictly to derive.OPS (no LLM).
"""

from __future__ import annotations

import csv
import json
import logging
import re
import sqlite3
from pathlib import Path
from typing import Any

from doc_index_tool.index_db import _tokenize, is_acl_allowed
from doc_ontology_tool.expander import expand_keywords_and_traverse
from doc_ontology_tool.graph_store import OntologyStore

from doc_insight_agent.derive import OPS

logger = logging.getLogger(__name__)


class OntologyExpandTool:
    """Expand query keywords into derived terms and traverse ontology network."""

    name = "OntologyExpandTool"

    def run(
        self,
        *,
        query: str,
        store: OntologyStore,
        index_db: Any = None,
        playbook_config: dict[str, Any] | None = None,
        llm_client: Any = None,
        max_hops: int = 2,
        max_expansions: int = 12,
        excluded_source_docs: list[str] | set[str] | None = None,
        query_frame: dict[str, Any] | None = None,
        top_k_nodes: int | None = None,
        user_groups: list[str] | set[str] | None = None,
        ontology_rules: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        return expand_keywords_and_traverse(
            query,
            store,
            index_db=index_db,
            playbook_config=playbook_config,
            llm_client=llm_client,
            max_hops=max_hops,
            max_expansions=max_expansions,
            excluded_source_docs=excluded_source_docs,
            query_frame=query_frame,
            top_k_nodes=top_k_nodes,
            user_groups=user_groups,
            ontology_rules=ontology_rules,
        )


class APathFactTool:
    """Retrieve structured A-path facts and audit superseded provisional entries."""

    name = "APathFactTool"

    def run(
        self,
        *,
        store: OntologyStore,
        terms: list[str] | None = None,
        as_of: str | None = None,
        time_scopes: list[str] | None = None,
        target_entities: list[str] | None = None,
        measure_types: list[str] | None = None,
        user_groups: list[str] | set[str] | None = None,
    ) -> dict[str, Any]:
        term_lows = [t.lower() for t in (terms or []) if t]
        scope_lows = [str(s).strip().lower() for s in (time_scopes or []) if str(s).strip()]
        if as_of and as_of.strip().lower() not in scope_lows:
            scope_lows.append(as_of.strip().lower())
        ent_lows = [str(e).strip().lower() for e in (target_entities or []) if str(e).strip()]
        mtype_set = {str(m).strip().lower() for m in (measure_types or []) if str(m).strip()}

        superseded_map: dict[str, list[dict[str, str]]] = {}
        for edge in store.list_edges(relation="supersedes"):
            superseded_map.setdefault(edge["dst"], []).append(
                {
                    "by_node": edge["src"],
                    "reason": str((edge.get("metadata") or {}).get("reason", "superseded")),
                }
            )

        active: list[dict[str, Any]] = []
        superseded: list[dict[str, Any]] = []

        for node in store.list_nodes(kind="a_fact"):
            payload = dict(node.get("payload") or {})
            if not is_acl_allowed(payload.get("acl_groups"), user_groups):
                continue
            payload.setdefault("node_id", node["node_id"])
            payload.setdefault("source_doc", node.get("source_doc", ""))
            payload.setdefault("loc", node.get("loc", ""))
            payload.setdefault("exp", node.get("exp", ""))
            f_as_of = str(payload.get("as_of") or node.get("as_of") or "").strip().lower()
            if scope_lows:
                if not f_as_of or not any(f_as_of == sc or f_as_of.startswith(sc) or sc.startswith(f_as_of) for sc in scope_lows):
                    continue
            if mtype_set:
                f_mt = str(payload.get("measure_type") or "actual").strip().lower()
                if f_mt not in mtype_set:
                    continue

            hay = f"{node.get('label', '')} {payload.get('key', '')} {node.get('exp', '')} {payload.get('entity_scope', '')} {payload.get('attributes', {})}".lower()
            if ent_lows and not any(el in hay or el.replace(" ", "") in hay.replace(" ", "") for el in ent_lows):
                continue
            if term_lows and not any(tl in hay for tl in term_lows):
                continue

            if node["node_id"] in superseded_map:
                payload["superseded_by"] = superseded_map[node["node_id"]]
                superseded.append(payload)
            elif payload.get("rollup_stale"):
                payload["superseded_by"] = [{"by_node": "rollup_quarantine", "reason": "provisional_rollup_superseded"}]
                superseded.append(payload)
            else:
                active.append(payload)

        active.sort(key=lambda x: (2 if x.get("status") == "confirmed" else 1), reverse=True)
        return {"active_a_facts": active, "superseded_a_facts": superseded}


class BPathRagTool:
    """Hybrid BM25 + vector search over B-path narrative chunks and linked A-path anchors."""

    name = "BPathRagTool"

    def run(
        self,
        *,
        query: str,
        index_db: Any,
        store: OntologyStore | None = None,
        limit: int = 5,
        excluded_source_docs: list[str] | set[str] | None = None,
        user_groups: list[str] | set[str] | None = None,
    ) -> dict[str, Any]:
        if index_db is None:
            return {"b_chunks": [], "linked_a_facts": []}

        hits = index_db.search_hybrid(
            query,
            limit=limit,
            excluded_source_docs=excluded_source_docs,
            user_groups=user_groups,
        )
        linked_facts: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        if store is not None:
            for hit in hits:
                for aid in hit.get("linked_a_nodes", []) or []:
                    if aid in seen_ids:
                        continue
                    node = store.get_node(aid)
                    if node and node["kind"] == "a_fact":
                        pl = dict(node.get("payload") or {})
                        if not is_acl_allowed(pl.get("acl_groups"), user_groups):
                            continue
                        seen_ids.add(aid)
                        linked_facts.append(pl)
        return {"b_chunks": hits, "linked_a_facts": linked_facts}


class TabularQueryTool:
    """Read-only analytical query executor for A-path `table_meta` nodes (CSV / SQLite / Parquet)."""

    name = "TabularQueryTool"

    @staticmethod
    def _load_rows(query_ref: str) -> tuple[list[str], list[dict[str, Any]]]:
        if query_ref.startswith("csv://"):
            p = Path(query_ref[len("csv://") :])
            if not p.exists():
                return [], []
            with open(p, encoding="utf-8", errors="replace", newline="") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                return list(reader.fieldnames or []), rows

        if query_ref.startswith("sqlite://"):
            rest = query_ref[len("sqlite://") :]
            if "::" not in rest:
                return [], []
            db_file, tbl_name = rest.rsplit("::", 1)
            return TabularQueryTool._load_sqlite_filtered(db_file, tbl_name, filters=None)

        if query_ref.startswith("parquet://"):
            try:
                import pyarrow.parquet as pq

                p = Path(query_ref[len("parquet://") :])
                if not p.exists():
                    return [], []
                tbl = pq.read_table(str(p))
                return list(tbl.schema.names), tbl.to_pylist()
            except ImportError:
                return [], []

        return [], []

    @staticmethod
    def _load_sqlite_filtered(
        db_file: str,
        tbl_name: str,
        *,
        filters: dict[str, Any] | None = None,
    ) -> tuple[list[str], list[dict[str, Any]]]:
        """Parameterized read-only SQLite loader validated against PRAGMA table_info whitelist."""
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", tbl_name):
            return [], []
        p = Path(db_file)
        if not p.exists():
            return [], []
        conn = sqlite3.connect(f"file:{p.resolve()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            cols = [r["name"] for r in conn.execute(f'PRAGMA table_info("{tbl_name}")').fetchall()]
            col_set = set(cols)
            where_clauses: list[str] = []
            params: list[Any] = []
            if filters:
                op_sql = {"gte": ">=", "lte": "<=", "gt": ">", "lt": "<", "eq": "=", "ne": "!="}
                for col, cond in filters.items():
                    if col not in col_set:
                        continue
                    q_col = f'"{col}"'
                    if isinstance(cond, (list, tuple, set)):
                        vals = list(cond)
                        if vals:
                            ph = ",".join("?" for _ in vals)
                            where_clauses.append(f"{q_col} IN ({ph})")
                            params.extend(vals)
                    elif isinstance(cond, dict):
                        for op_key, op_val in cond.items():
                            sql_op = op_sql.get(str(op_key).lower())
                            if sql_op and op_val is not None:
                                where_clauses.append(f"{q_col} {sql_op} ?")
                                params.append(op_val)
                    elif cond is not None:
                        where_clauses.append(f"{q_col} = ?")
                        params.append(cond)
            sql = f'SELECT * FROM "{tbl_name}"'
            if where_clauses:
                sql += " WHERE " + " AND ".join(where_clauses)
            rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
            return cols, rows
        finally:
            conn.close()

    @staticmethod
    def _row_matches_filters(row: dict[str, Any], filters: dict[str, Any]) -> bool:
        for col, cond in filters.items():
            if col not in row:
                return False
            raw_v = row.get(col)
            if isinstance(cond, (list, tuple, set)):
                allowed = {str(x).strip() for x in cond}
                if str(raw_v).strip() not in allowed:
                    return False
            elif isinstance(cond, dict):
                try:
                    num_v = float(str(raw_v).replace(",", ""))
                except (ValueError, TypeError):
                    return False
                for op_k, op_val in cond.items():
                    try:
                        rhs = float(str(op_val).replace(",", ""))
                    except (ValueError, TypeError):
                        return False
                    lk = str(op_k).lower()
                    if lk == "gte" and not (num_v >= rhs):
                        return False
                    if lk == "lte" and not (num_v <= rhs):
                        return False
                    if lk == "gt" and not (num_v > rhs):
                        return False
                    if lk == "lt" and not (num_v < rhs):
                        return False
                    if lk == "eq" and not (num_v == rhs):
                        return False
                    if lk == "ne" and not (num_v != rhs):
                        return False
            elif cond is not None:
                if str(raw_v).strip() != str(cond).strip():
                    return False
        return True

    def run(
        self,
        *,
        table_meta: dict[str, Any],
        context_terms: list[str] | None = None,
        group_by: str | None = None,
        filters: dict[str, Any] | None = None,
        agg_op: str = "mean",
        user_groups: list[str] | set[str] | None = None,
        join_table_meta: dict[str, Any] | None = None,
        join_key: str | None = None,
    ) -> dict[str, Any]:
        if join_table_meta is not None:
            return self.join_tables(
                table_meta,
                join_table_meta,
                join_key=join_key,
                agg_op=agg_op,
                filters=filters,
                group_by=group_by,
                user_groups=user_groups,
            )
        query_ref = str(table_meta.get("query_ref", ""))
        norm_agg = str(agg_op or "mean").strip().lower()
        if norm_agg not in ("mean", "sum", "median", "min", "max", "count"):
            norm_agg = "mean"

        if not is_acl_allowed(table_meta.get("acl_groups"), user_groups):
            return {
                "node_id": table_meta.get("node_id"),
                "table_name": table_meta.get("table_name"),
                "source_doc": table_meta.get("source_doc"),
                "query_ref": query_ref,
                "matched_rows": 0,
                "total_rows": 0,
                "groups": {},
                "applied_filter": None,
                "agg_op": norm_agg,
                "acl_denied": True,
            }

        total_rows_override: int | None = None
        if filters and query_ref.startswith("sqlite://") and "::" in query_ref:
            rest = query_ref[len("sqlite://") :]
            db_file, tbl_name = rest.rsplit("::", 1)
            all_headers, all_rows = self._load_sqlite_filtered(db_file, tbl_name, filters=None)
            total_rows_override = len(all_rows)
            headers, rows = self._load_sqlite_filtered(db_file, tbl_name, filters=filters)
        else:
            headers, rows = self._load_rows(query_ref)

        if not rows:
            return {
                "node_id": table_meta.get("node_id"),
                "table_name": table_meta.get("table_name"),
                "source_doc": table_meta.get("source_doc"),
                "query_ref": query_ref,
                "matched_rows": 0,
                "total_rows": total_rows_override or 0,
                "groups": {},
                "applied_filter": dict(filters) if filters else None,
                "agg_op": norm_agg,
            }

        total_rows = total_rows_override if total_rows_override is not None else len(rows)
        filter_col: str | None = None
        matched_vals: list[str] = []

        if filters:
            if query_ref.startswith("sqlite://"):
                filtered_rows = list(rows)
            else:
                filtered_rows = [r for r in rows if self._row_matches_filters(r, filters)]
            applied_filter: dict[str, Any] | None = dict(filters)
            # Enable breakdown when a single list-valued categorical filter is passed
            list_cols = [k for k, v in filters.items() if isinstance(v, (list, tuple, set)) and len(v) >= 2]
            if len(list_cols) == 1:
                filter_col = list_cols[0]
                matched_vals = [str(v) for v in filters[filter_col]]
        else:
            # Automatically detect matching categorical filter value(s) from context terms
            ctx_text = " ".join(context_terms or []).lower()
            ctx_tokens = set(_tokenize(ctx_text))
            for col in headers:
                distinct_vals = {str(r.get(col, "")).strip() for r in rows[:200] if r.get(col) is not None}
                if 1 < len(distinct_vals) <= 30:
                    hits = [
                        val
                        for val in sorted(distinct_vals)
                        if len(val) >= 2
                        and not re.match(r"^\d+(?:\.\d+)?$", val)
                        and (val.lower() in ctx_text or val.lower() in ctx_tokens)
                    ]
                    if hits:
                        filter_col = col
                        matched_vals = hits
                        break

            if filter_col and matched_vals:
                matched_set = set(matched_vals)
                filtered_rows = [r for r in rows if str(r.get(filter_col, "")).strip() in matched_set]
                applied_filter = (
                    {filter_col: matched_vals[0]} if len(matched_vals) == 1 else {filter_col: matched_vals}
                )
            else:
                filtered_rows = rows
                applied_filter = None

        # Group by period/year-prefix or explicit column for deterministic trend comparison
        gb_col = group_by
        if not gb_col:
            for cand in ("month", "period", "기간", "quarter"):
                if cand in headers:
                    gb_col = cand
                    break

        numeric_cols: list[str] = []
        for col in headers:
            if col == gb_col or col == filter_col:
                continue
            sample_vals = [r.get(col) for r in filtered_rows[:20]]
            parsed_ok = 0
            for sv in sample_vals:
                try:
                    float(str(sv).replace(",", ""))
                    parsed_ok += 1
                except (ValueError, TypeError):
                    pass
            if sample_vals and parsed_ok >= max(1, len(sample_vals) // 2):
                numeric_cols.append(col)

        groups = self._aggregate_period_groups(filtered_rows, gb_col, numeric_cols, agg_op=norm_agg)
        breakdown_by_filter: dict[str, dict[str, dict[str, float]]] | None = None
        if filter_col and len(matched_vals) >= 2:
            breakdown_by_filter = {
                val: self._aggregate_period_groups(
                    [r for r in filtered_rows if str(r.get(filter_col, "")).strip() == val],
                    gb_col,
                    numeric_cols,
                    agg_op=norm_agg,
                )
                for val in matched_vals
            }

        return {
            "node_id": table_meta.get("node_id"),
            "table_name": table_meta.get("table_name"),
            "source_doc": table_meta.get("source_doc"),
            "query_ref": query_ref,
            "applied_filter": applied_filter,
            "agg_op": norm_agg,
            "matched_rows": len(filtered_rows),
            "total_rows": total_rows,
            "groups": groups,
            "breakdown_by_filter": breakdown_by_filter,
        }

    def join_tables(
        self,
        left_meta: dict[str, Any],
        right_meta: dict[str, Any],
        *,
        join_key: str | None = None,
        agg_op: str = "mean",
        filters: dict[str, Any] | None = None,
        group_by: str | None = None,
        user_groups: list[str] | set[str] | None = None,
    ) -> dict[str, Any]:
        """Deterministically inner-join two tabular sources (CSV/SQLite/Parquet) and aggregate via derive.OPS."""
        norm_agg = str(agg_op or "mean").strip().lower()
        if norm_agg not in ("mean", "sum", "median", "min", "max", "count"):
            norm_agg = "mean"

        if not is_acl_allowed(left_meta.get("acl_groups"), user_groups) or not is_acl_allowed(
            right_meta.get("acl_groups"), user_groups
        ):
            return {
                "table_name": f"{left_meta.get('table_name', 'left')} JOIN {right_meta.get('table_name', 'right')}",
                "source_doc": f"{left_meta.get('source_doc', '')}, {right_meta.get('source_doc', '')}".strip(", "),
                "join_key": join_key or "",
                "matched_rows": 0,
                "total_rows": 0,
                "groups": {},
                "acl_denied": True,
                "agg_op": norm_agg,
            }

        l_headers, l_rows = self._load_rows(str(left_meta.get("query_ref", "")))
        r_headers, r_rows = self._load_rows(str(right_meta.get("query_ref", "")))
        if not l_rows or not r_rows:
            return {
                "table_name": f"{left_meta.get('table_name', 'left')} JOIN {right_meta.get('table_name', 'right')}",
                "source_doc": f"{left_meta.get('source_doc', '')}, {right_meta.get('source_doc', '')}".strip(", "),
                "join_key": join_key or "",
                "matched_rows": 0,
                "total_rows": len(l_rows) + len(r_rows),
                "groups": {},
                "agg_op": norm_agg,
            }

        eff_key = join_key
        if not eff_key:
            common = [h for h in l_headers if h in r_headers]
            for pref in ("period", "month", "plant", "line", "entity", "id", "기간", "공장", "라인"):
                hit = next((c for c in common if pref in c.lower()), None)
                if hit:
                    eff_key = hit
                    break
            if not eff_key and common:
                eff_key = common[0]
        if not eff_key or eff_key not in l_headers or eff_key not in r_headers:
            return {
                "table_name": f"{left_meta.get('table_name', 'left')} JOIN {right_meta.get('table_name', 'right')}",
                "source_doc": f"{left_meta.get('source_doc', '')}, {right_meta.get('source_doc', '')}".strip(", "),
                "join_key": eff_key or "",
                "matched_rows": 0,
                "total_rows": len(l_rows),
                "groups": {},
                "agg_op": norm_agg,
                "error": "missing_join_key",
            }

        r_index: dict[str, list[dict[str, Any]]] = {}
        for rr in r_rows:
            kv = str(rr.get(eff_key, "")).strip()
            r_index.setdefault(kv, []).append(rr)

        joined_rows: list[dict[str, Any]] = []
        r_name = str(right_meta.get("table_name") or "right")
        for lr in l_rows:
            kv = str(lr.get(eff_key, "")).strip()
            for rr in r_index.get(kv, []):
                merged = dict(lr)
                for rk, rv in rr.items():
                    if rk == eff_key:
                        continue
                    out_k = rk if rk not in merged else f"{r_name}.{rk}"
                    merged[out_k] = rv
                if not filters or self._row_matches_filters(merged, filters):
                    joined_rows.append(merged)

        all_cols = list(dict.fromkeys(k for r in joined_rows for k in r.keys()))
        gb_col = group_by or next((c for c in ("month", "period", "기간", "quarter") if c in all_cols), eff_key)
        numeric_cols: list[str] = []
        for col in all_cols:
            if col == gb_col or col == eff_key:
                continue
            sample_vals = [r.get(col) for r in joined_rows[:20]]
            parsed_ok = 0
            for sv in sample_vals:
                try:
                    float(str(sv).replace(",", ""))
                    parsed_ok += 1
                except (ValueError, TypeError):
                    pass
            if sample_vals and parsed_ok >= max(1, len(sample_vals) // 2):
                numeric_cols.append(col)

        groups = self._aggregate_period_groups(joined_rows, gb_col, numeric_cols, agg_op=norm_agg)
        return {
            "node_id": f"JOIN:{left_meta.get('node_id', '')}:{right_meta.get('node_id', '')}",
            "table_name": f"{left_meta.get('table_name', 'left')} JOIN {right_meta.get('table_name', 'right')}",
            "source_doc": f"{left_meta.get('source_doc', '')}, {right_meta.get('source_doc', '')}".strip(", "),
            "join_key": eff_key,
            "applied_filter": dict(filters) if filters else None,
            "agg_op": norm_agg,
            "matched_rows": len(joined_rows),
            "total_rows": len(l_rows),
            "joined_columns": all_cols,
            "groups": groups,
            "sample_rows": joined_rows[:5],
        }

    def _aggregate_period_groups(
        self,
        target_rows: list[dict[str, Any]],
        gb_col: str | None,
        numeric_cols: list[str],
        *,
        agg_op: str = "mean",
    ) -> dict[str, dict[str, float]]:
        """Aggregate numeric columns by period/group column using deterministic derive.OPS."""
        groups: dict[str, dict[str, float]] = {}
        if not gb_col:
            return groups

        buckets: dict[str, list[dict[str, Any]]] = {}
        for r in target_rows:
            raw_g = str(r.get(gb_col, "")).strip()
            m_ym = re.match(r"^(\d{4})-(\d{2})$", raw_g)
            if m_ym:
                q_num = (int(m_ym.group(2)) - 1) // 3 + 1
                g_key = f"{m_ym.group(1)}Q{q_num}"
            else:
                g_key = raw_g or "ALL"
            buckets.setdefault(g_key, []).append(r)

        prefix_map = {"mean": "avg", "sum": "sum", "median": "median", "min": "min", "max": "max"}
        for g_key in sorted(buckets.keys()):
            b_rows = buckets[g_key]
            agg: dict[str, float] = {"count": float(len(b_rows))}
            if agg_op != "count":
                for nc in numeric_cols:
                    vals = []
                    for br in b_rows:
                        try:
                            vals.append(float(str(br[nc]).replace(",", "")))
                        except (ValueError, TypeError, KeyError):
                            pass
                    if not vals:
                        continue
                    out_val: float | None = None
                    if agg_op in ("mean", "sum", "median"):
                        out_val = OPS[agg_op](vals, {})
                    elif agg_op == "min":
                        out_val = min(vals)
                    elif agg_op == "max":
                        out_val = max(vals)
                    if out_val is not None:
                        agg[f"{prefix_map.get(agg_op, 'avg')}_{nc}"] = round(out_val, 2)
            groups[g_key] = agg
        return groups


class CrossCheckTool:
    """Verify B-path narrative statements against A-path confirmed facts & compute deterministic derivations."""

    name = "CrossCheckTool"

    def run(
        self,
        *,
        active_a_facts: list[dict[str, Any]],
        superseded_a_facts: list[dict[str, Any]],
        b_chunks: list[dict[str, Any]],
        tabular_results: list[dict[str, Any]] | None = None,
        time_scopes: list[str] | None = None,
    ) -> dict[str, Any]:
        derived_metrics: list[dict[str, Any]] = []
        warnings: list[str] = []
        verified_links: list[dict[str, Any]] = []
        superseded_b_leaks: list[dict[str, Any]] = []
        conflicting_active_facts: list[dict[str, Any]] = []
        period_errors = 0

        # 1. Deterministic period-over-period computation via derive.OPS (ZERO LLM!)
        seen_metric_keys: set[tuple[str, str]] = set()
        fact_by_key: dict[str, dict[str, Any]] = {}

        for f in active_a_facts:
            key = str(f.get("key", ""))
            as_of = str(f.get("as_of", ""))
            if not key or (key, as_of) in seen_metric_keys:
                continue
            cur = f.get("numeric_value")
            prev = f.get("prev_numeric_value")
            if isinstance(cur, (int, float)):
                seen_metric_keys.add((key, as_of))
                fact_by_key[key] = f
                if isinstance(prev, (int, float)) and prev != 0:
                    qoq_pct = OPS["qoq_pct"]([float(cur), float(prev)], {})
                    qoq_delta = OPS["qoq_delta"]([float(cur), float(prev)], {})
                    derived_metrics.append(
                        {
                            "key": key,
                            "as_of": as_of,
                            "prev_as_of": f.get("prev_as_of") or "전기",
                            "current": cur,
                            "previous": prev,
                            "unit": f.get("unit", ""),
                            "qoq_pct": round(qoq_pct, 1) if qoq_pct is not None else None,
                            "qoq_delta": round(qoq_delta, 2) if qoq_delta is not None else None,
                            "source_doc": f.get("source_doc", ""),
                            "loc": f.get("loc", ""),
                            "status": f.get("status", "unknown"),
                        }
                    )

        # Compute operating margin if both revenue and operating profit exist in fact_by_key
        rev_fact = fact_by_key.get("매출액") or next(
            (
                v
                for k, v in fact_by_key.items()
                if ("매출" in k or "revenue" in k.lower())
                and "가이던스" not in k
                and v.get("unit", "") != "%"
            ),
            None,
        )
        op_fact = fact_by_key.get("영업이익") or next(
            (
                v
                for k, v in fact_by_key.items()
                if ("영업이익" in k or "operating profit" in k.lower())
                and "이익률" not in k
                and "margin" not in k.lower()
                and v.get("unit", "") != "%"
            ),
            None,
        )
        if rev_fact and op_fact:
            cur_rev = rev_fact.get("numeric_value")
            cur_op = op_fact.get("numeric_value")
            prev_rev = rev_fact.get("prev_numeric_value")
            prev_op = op_fact.get("prev_numeric_value")
            if cur_rev and cur_op is not None:
                cur_margin = OPS["ratio"]([float(cur_op), float(cur_rev)], {"scale": 100})
                prev_margin = (
                    OPS["ratio"]([float(prev_op), float(prev_rev)], {"scale": 100})
                    if prev_rev and prev_op is not None
                    else None
                )
                margin_diff = (
                    OPS["diff"]([float(cur_margin), float(prev_margin)], {})
                    if cur_margin is not None and prev_margin is not None
                    else None
                )
                derived_metrics.append(
                    {
                        "key": "영업이익률",
                        "as_of": op_fact.get("as_of", ""),
                        "prev_as_of": op_fact.get("prev_as_of") or "전기",
                        "current": round(cur_margin, 1) if cur_margin is not None else None,
                        "previous": round(prev_margin, 1) if prev_margin is not None else None,
                        "unit": "%",
                        "qoq_pct": None,
                        "qoq_delta": round(margin_diff, 1) if margin_diff is not None else None,
                        "source_doc": op_fact.get("source_doc", ""),
                        "loc": op_fact.get("loc", ""),
                        "status": op_fact.get("status", "unknown"),
                    }
                )

        # 2. Cross-check B-path chunk numbers vs A-path confirmed & superseded numbers (exact numeric token match)
        def _fmt_num(val: Any) -> str | None:
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                return None
            fv = float(val)
            return str(int(fv)) if fv.is_integer() else f"{fv:g}"

        sup_vals = {
            tok
            for s in superseded_a_facts
            if (tok := _fmt_num(s.get("numeric_value"))) is not None
        }
        active_vals: dict[str, dict[str, Any]] = {}
        for a in active_a_facts:
            for field in ("numeric_value", "prev_numeric_value", "canonical_numeric_value"):
                tok = _fmt_num(a.get(field))
                if tok is not None and tok not in active_vals:
                    active_vals[tok] = a

        for chunk in b_chunks:
            txt = str(chunk.get("text", ""))
            txt_nocomma = txt.replace(",", "")
            matched_active = []
            for v_str, fact in active_vals.items():
                if re.search(rf"(?<![\d.]){re.escape(v_str)}(?![\d.])", txt_nocomma):
                    if fact["node_id"] not in matched_active:
                        matched_active.append(fact["node_id"])
            if matched_active:
                verified_links.append(
                    {
                        "chunk_id": chunk.get("chunk_id"),
                        "source_doc": chunk.get("source_doc"),
                        "verified_by_a_nodes": matched_active,
                    }
                )
            for sv in sup_vals:
                if sv not in active_vals and re.search(rf"(?<![\d.]){re.escape(sv)}(?![\d.])", txt_nocomma):
                    superseded_b_leaks.append(
                        {
                            "chunk_id": chunk.get("chunk_id"),
                            "source_doc": chunk.get("source_doc"),
                            "value": sv,
                        }
                    )
                    warnings.append(
                        f"B-path chunk {chunk.get('chunk_id')} mentions superseded value {sv}; "
                        "overridden by confirmed A-path."
                    )

        # 3. Detect conflicting active facts sharing the same 4-axis dimension key
        dim_groups: dict[tuple[str, str, str, str], list[tuple[float, dict[str, Any]]]] = {}
        for f in active_a_facts:
            num = f.get("canonical_numeric_value")
            if not isinstance(num, (int, float)):
                num = f.get("numeric_value")
            if not isinstance(num, (int, float)):
                continue
            has_dims = any(f.get(k) for k in ("entity_scope", "metric_concept", "measure_type"))
            if has_dims:
                g_key = (
                    str(f.get("entity_scope") or ""),
                    str(f.get("metric_concept") or f.get("key") or ""),
                    str(f.get("measure_type") or "actual"),
                    str(f.get("as_of") or ""),
                )
            else:
                g_key = (
                    "",
                    str(f.get("key") or ""),
                    "actual",
                    str(f.get("as_of") or ""),
                )
            dim_groups.setdefault(g_key, []).append((float(num), f))

        for g_key, items in dim_groups.items():
            if len(items) < 2:
                continue
            vals = [v for v, _ in items]
            v_min, v_max = min(vals), max(vals)
            denom = max(1e-9, max(abs(v_min), abs(v_max)))
            if abs(v_max - v_min) / denom > 0.01:
                conflicting_active_facts.append(
                    {
                        "dimensions": g_key,
                        "values": [round(v, 4) for v in vals],
                        "node_ids": [str(it.get("node_id", "")) for _, it in items],
                    }
                )
                warnings.append(
                    f"동일 차원 활성 지표 충돌 감지: {g_key} -> {[round(v, 2) for v in vals]}"
                )

        # 4. Period alignment check (only when caller provides explicit time_scopes)
        scope_lows = [str(sc).strip().lower() for sc in (time_scopes or []) if str(sc).strip()]
        if scope_lows:
            for f in active_a_facts:
                f_as_of = str(f.get("as_of") or "").strip().lower()
                if not f_as_of:
                    continue
                if not any(f_as_of == sc or f_as_of.startswith(sc) or sc.startswith(f_as_of) for sc in scope_lows):
                    period_errors += 1
            if period_errors > 0:
                warnings.append(
                    f"요청 시점({scope_lows})과 불일치하는 활성 팩트 {period_errors}건 감지"
                )

        for sup in superseded_a_facts:
            warnings.append(
                f"잠정/구버전 데이터 배제: {sup.get('source_doc')} ({sup.get('key')}={sup.get('value')})"
            )

        cross_check_pass = (
            len(superseded_b_leaks) == 0
            and len(conflicting_active_facts) == 0
            and period_errors == 0
        )

        return {
            "derived_metrics": derived_metrics,
            "verified_links": verified_links,
            "warnings": warnings,
            "superseded_b_leaks": superseded_b_leaks,
            "conflicting_active_facts": conflicting_active_facts,
            "period_errors": period_errors,
            "cross_check_pass": cross_check_pass,
            "tabular_count": len(tabular_results or []),
        }


_FILE_INSPECT_STOPWORDS = frozenset(
    {
        "알려줘",
        "어떻게",
        "뭐야",
        "있는지",
        "있어",
        "관련",
        "대해",
        "대한",
        "비교",
        "정리",
        "요약",
        "언제야",
        "언제",
        "얼마",
        "얼마야",
        "무엇",
        "어디",
        "경우",
        "이유",
        "원인",
        "내용",
        "확인",
        "결과",
        "the",
        "and",
        "for",
        "with",
        "what",
        "when",
        "where",
        "how",
        "about",
    }
)

_DEEP_SIGNAL_TERMS = (
    "각주",
    "단서",
    "조항",
    "조건",
    "예외",
    "기한",
    "페널티",
    "납기",
    "전제",
    "인증",
    "계약",
    "clause",
    "footnote",
    "condition",
    "deadline",
)


class FileInspectTool:
    """Ontology-Grounded constrained file reader (`grounded_read`) & long-tail `fallback_grep`.

    Zero-LLM & Read-Only: strictly confined to normalized markdown mirrors inside `normalized_docs_dir`.
    """

    name = "FileInspectTool"

    def _safe_resolve(self, root_dir: Path, filename: str) -> Path | None:
        raw = str(filename).strip()
        if not raw or "\x00" in raw or ".." in raw or "/" in raw or "\\" in raw:
            return None
        try:
            root_resolved = root_dir.resolve()
        except OSError:
            return None
        if not root_resolved.is_dir():
            return None

        cand_names = [raw] if raw.endswith(".md") else [f"{raw}.md", raw]
        for cname in cand_names:
            raw_cand = root_resolved / cname
            if raw_cand.is_symlink():
                return None
            try:
                resolved = raw_cand.resolve()
            except OSError:
                continue
            if not resolved.is_relative_to(root_resolved):
                continue
            if resolved.is_file():
                return resolved
        return None

    def _extract_tokens(self, query: str, query_terms: list[str] | None) -> list[str]:
        combined = " ".join([query] + list(query_terms or []))
        tokens = _tokenize(combined)
        seen: set[str] = set()
        out: list[str] = []
        for tok in tokens:
            low = tok.lower()
            if len(low) < 2 or low in _FILE_INSPECT_STOPWORDS or low in seen:
                continue
            seen.add(low)
            out.append(tok)
        return out

    def run(
        self,
        *,
        normalized_docs_dir: str | Path,
        query: str,
        mode: str = "grounded_read",
        allowed_source_docs: list[str] | None = None,
        excluded_source_docs: list[str] | None = None,
        query_terms: list[str] | None = None,
        context_lines: int = 2,
        max_hits: int = 5,
        user_groups: list[str] | set[str] | None = None,
    ) -> dict[str, Any]:
        root_dir = Path(normalized_docs_dir)
        excluded_set = {str(d).strip() for d in (excluded_source_docs or []) if str(d).strip()}
        if user_groups is not None and root_dir.is_dir():
            manifest_file = root_dir / "manifest.json"
            if manifest_file.exists():
                try:
                    m_data = json.loads(manifest_file.read_text(encoding="utf-8"))
                    for doc_rec in m_data.get("documents") or []:
                        s_doc = str(doc_rec.get("source_doc") or "").strip()
                        if s_doc and not is_acl_allowed(doc_rec.get("acl_groups"), user_groups):
                            excluded_set.add(s_doc)
                            excluded_set.add(f"{s_doc}.md")
                except (OSError, json.JSONDecodeError):
                    pass
        norm_mode = "fallback_grep" if mode == "fallback_grep" else "grounded_read"

        candidates: list[tuple[str, Path]] = []
        if norm_mode == "grounded_read":
            seen_allowed: set[str] = set()
            for doc in allowed_source_docs or []:
                doc_name = str(doc).strip()
                if not doc_name or doc_name in excluded_set or doc_name in seen_allowed:
                    continue
                seen_allowed.add(doc_name)
                resolved = self._safe_resolve(root_dir, doc_name)
                if resolved is not None:
                    candidates.append((doc_name, resolved))
        else:
            if root_dir.is_dir():
                for md_path in sorted(root_dir.glob("*.md")):
                    if md_path.is_symlink():
                        continue
                    base_doc = md_path.name[:-3] if md_path.name.endswith(".md") else md_path.name
                    if base_doc in excluded_set or md_path.name in excluded_set:
                        continue
                    resolved = self._safe_resolve(root_dir, md_path.name)
                    if resolved is not None:
                        candidates.append((base_doc, resolved))

        search_tokens = self._extract_tokens(query, query_terms)
        q_low = query.lower()
        active_deep_terms = [t for t in _DEEP_SIGNAL_TERMS if t in q_low]

        hits: list[dict[str, Any]] = []
        inspected_files: list[str] = []

        for source_doc, file_path in candidates:
            inspected_files.append(source_doc)
            try:
                lines = file_path.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue

            current_loc = "body"
            scored_lines: list[tuple[int, float, str, list[str]]] = []
            for idx, line in enumerate(lines):
                stripped = line.strip()
                if stripped.startswith("[loc:") and stripped.endswith("]"):
                    current_loc = stripped[5:-1].strip() or "body"
                    continue
                if not stripped or stripped.startswith("# Source Document:") or stripped.startswith("tags:"):
                    continue

                low_line = stripped.lower()
                matched = [tok for tok in search_tokens if tok.lower() in low_line]
                deep_hits = [ds for ds in active_deep_terms if ds in low_line]
                if not matched and not deep_hits:
                    continue
                score = float(len(matched)) + (0.6 * float(len(deep_hits)))
                # Reward distinctive longer tokens (entity/spec codes)
                score += sum(0.3 for tok in matched if len(tok) >= 4)
                scored_lines.append((idx, score, current_loc, matched + deep_hits))

            scored_lines.sort(key=lambda item: item[1], reverse=True)
            covered: set[int] = set()
            for idx, score, loc_label, matched_terms in scored_lines:
                if idx in covered:
                    continue
                start = max(0, idx - context_lines)
                end = min(len(lines) - 1, idx + context_lines)
                for c_idx in range(start, end + 1):
                    covered.add(c_idx)
                excerpt_lines = [ln for ln in lines[start : end + 1] if ln.strip()]
                hits.append(
                    {
                        "source_doc": source_doc,
                        "loc": loc_label,
                        "line_start": start + 1,
                        "line_end": end + 1,
                        "score": round(score, 2),
                        "matched_terms": list(dict.fromkeys(matched_terms)),
                        "excerpt": "\n".join(excerpt_lines),
                    }
                )

        hits.sort(key=lambda h: h["score"], reverse=True)
        return {
            "tool": "FileInspectTool",
            "mode": norm_mode,
            "audit_mode": norm_mode,
            "allowed_docs": list(allowed_source_docs or []),
            "excluded_superseded_docs": sorted(excluded_set),
            "inspected_files": inspected_files,
            "hits": hits[:max_hits],
        }
