"""Structured (RDB/CSV) <-> Unstructured Report Reconciliation Engine (P3-W4).

Compares confirmed active A-path facts against tabular RDB/CSV aggregations
using deterministic `derive.OPS` math and classifies each check as:
  - exact_match
  - within_tolerance
  - explained_by_caveat
  - reconciliation_alert

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import re
from typing import Any

from doc_ontology_tool.graph_store import OntologyStore

from doc_insight_agent.agentic.tools import TabularQueryTool
from doc_insight_agent.derive import OPS


def _period_key(raw_val: str) -> str:
    clean = str(raw_val or "").strip()
    m = re.match(r"^(\d{4})-(\d{2})$", clean)
    if m:
        q = (int(m.group(2)) - 1) // 3 + 1
        return f"{m.group(1)}Q{q}"
    return clean.upper()


def _infer_target_column(concept: str, unit: str, headers: list[str]) -> tuple[str | None, str]:
    """Return (matching_column, agg_op) for a metric concept/unit against table headers."""
    low = f"{concept} {unit}".lower()
    h_map = {h.lower(): h for h in headers}
    candidates: list[tuple[tuple[str, ...], tuple[str, ...], str]] = [
        (("수율", "yield"), ("yield_pct", "yield", "수율"), "mean"),
        (("불량", "defect"), ("defect_rate_pct", "defect_pct", "defect", "불량률"), "mean"),
        (("생산량", "출하", "output", "mwh"), ("output_mwh", "output", "volume"), "sum"),
        (("매출", "revenue", "sales"), ("revenue", "sales", "매출액", "매출"), "sum"),
        (("영업이익", "operating profit"), ("operating_profit", "op", "영업이익"), "sum"),
    ]
    for concept_cues, col_cues, agg_op in candidates:
        if any(cc in low for cc in concept_cues):
            for col_cue in col_cues:
                if col_cue in h_map:
                    return h_map[col_cue], agg_op
                for hl, orig in h_map.items():
                    if col_cue in hl:
                        return orig, agg_op
    return None, "mean"


def _find_entity_match(
    entity_scope: str,
    metric_key: str,
    headers: list[str],
    rows: list[dict[str, Any]],
) -> tuple[str | None, str | None]:
    """Locate categorical column & value matching entity_scope or metric_key."""
    hay = f"{entity_scope} {metric_key}".lower().replace(" ", "")
    for col in headers:
        distinct = {str(r.get(col, "")).strip() for r in rows[:300] if r.get(col) is not None}
        if not (1 < len(distinct) <= 50):
            continue
        for val in sorted(distinct):
            v_norm = val.lower().replace(" ", "")
            if len(v_norm) >= 2 and not re.match(r"^\d+(?:\.\d+)?$", v_norm):
                if v_norm in hay:
                    return col, val
    return None, None


def reconcile_structured_vs_unstructured(
    store: OntologyStore,
    *,
    tolerance_pct: float = 0.5,
) -> dict[str, Any]:
    """Reconcile active confirmed unstructured facts against RDB/CSV table aggregations."""
    superseded_edges = store.list_edges(relation="supersedes")
    superseded_ids = {e["dst"] for e in superseded_edges}
    all_nodes = store.list_nodes()
    node_by_id = {n["node_id"]: n for n in all_nodes}

    a_facts = [n for n in all_nodes if n.get("kind") == "a_fact"]
    a_tables = [n for n in all_nodes if n.get("kind") == "a_table"]

    # Prefer CSV/SQLite deduplicated unique tables by (columns, row_count) when reconciling
    loaded_tables: list[tuple[dict[str, Any], list[str], list[dict[str, Any]]]] = []
    seen_table_sigs: set[tuple[tuple[str, ...], int]] = set()
    for tbl in a_tables:
        pl = tbl.get("payload") or {}
        q_ref = str(pl.get("query_ref") or "")
        if not q_ref:
            continue
        headers, rows = TabularQueryTool._load_rows(q_ref)
        if not headers or not rows:
            continue
        sig = (tuple(headers), len(rows))
        if sig in seen_table_sigs:
            continue
        seen_table_sigs.add(sig)
        loaded_tables.append((tbl, headers, rows))

    items: list[dict[str, Any]] = []
    counts = {
        "exact_match": 0,
        "within_tolerance": 0,
        "explained_by_caveat": 0,
        "reconciliation_alert": 0,
    }

    for fact_node in a_facts:
        nid = fact_node["node_id"]
        pl = fact_node.get("payload") or {}
        if nid in superseded_ids or bool(pl.get("rollup_stale")):
            continue
        if str(pl.get("measure_type") or "actual").lower() != "actual":
            continue
        fact_val = pl.get("numeric_value")
        if not isinstance(fact_val, (int, float)):
            continue

        concept = str(pl.get("metric_concept") or pl.get("key") or fact_node.get("label") or "")
        unit = str(pl.get("unit") or "")
        entity_scope = str(pl.get("entity_scope") or "")
        raw_key = str(pl.get("key") or concept)
        as_of = str(pl.get("as_of") or fact_node.get("as_of") or "").strip().upper()
        caveat = str(pl.get("caveat") or "")

        for tbl_node, headers, rows in loaded_tables:
            col_name, agg_op = _infer_target_column(concept, unit, headers)
            if not col_name:
                continue
            ent_col, ent_val = _find_entity_match(entity_scope, raw_key, headers, rows)
            if ent_col is None or ent_val is None:
                continue
            period_col = next((c for c in ("month", "period", "quarter", "기간") if c in headers), None)
            matched_rows = []
            for r in rows:
                if str(r.get(ent_col, "")).strip() != ent_val:
                    continue
                if period_col and as_of:
                    if _period_key(str(r.get(period_col, ""))) != as_of:
                        continue
                matched_rows.append(r)
            if not matched_rows:
                continue

            nums: list[float] = []
            for r in matched_rows:
                try:
                    nums.append(float(str(r.get(col_name, "")).replace(",", "")))
                except (ValueError, TypeError):
                    pass
            if not nums:
                continue
            tab_val = OPS[agg_op](nums, {})
            if tab_val is None:
                continue
            tab_val_r = round(float(tab_val), 4)
            fact_val_f = float(fact_val)
            delta = round(float(OPS["diff"]([fact_val_f, tab_val_r], {}) or 0.0), 4)
            denom = max(1e-9, abs(tab_val_r))
            delta_pct = round((abs(delta) / denom) * 100.0, 4)

            if abs(delta) <= 1e-6:
                status = "exact_match"
            elif delta_pct <= tolerance_pct:
                status = "within_tolerance"
            elif caveat:
                status = "explained_by_caveat"
            else:
                status = "reconciliation_alert"
            counts[status] += 1

            items.append(
                {
                    "fact_node_id": nid,
                    "metric_key": raw_key,
                    "entity": ent_val,
                    "as_of": as_of,
                    "unit": unit,
                    "unstructured_source": fact_node.get("source_doc", ""),
                    "unstructured_value": round(fact_val_f, 4),
                    "structured_table": (tbl_node.get("payload") or {}).get("table_name", tbl_node.get("label", "")),
                    "structured_column": col_name,
                    "agg_op": agg_op,
                    "matched_rows": len(matched_rows),
                    "structured_value": tab_val_r,
                    "delta": delta,
                    "delta_pct": delta_pct,
                    "status": status,
                    "caveat": caveat,
                }
            )

    superseded_audit_pairs: list[dict[str, Any]] = []
    for edge in superseded_edges:
        src = node_by_id.get(edge["src"])
        dst = node_by_id.get(edge["dst"])
        if not src or not dst:
            continue
        s_pl = src.get("payload") or {}
        d_pl = dst.get("payload") or {}
        superseded_audit_pairs.append(
            {
                "metric_concept": s_pl.get("metric_concept") or s_pl.get("key") or "",
                "as_of": src.get("as_of", ""),
                "confirmed_doc": src.get("source_doc", ""),
                "confirmed_value": s_pl.get("value", ""),
                "superseded_doc": dst.get("source_doc", ""),
                "superseded_value": d_pl.get("value", ""),
                "reason": str((edge.get("metadata") or {}).get("reason", "superseded")),
            }
        )

    return {
        "summary": {
            "total_checked": len(items),
            **counts,
            "superseded_audit_count": len(superseded_audit_pairs),
        },
        "items": items,
        "superseded_audit_pairs": superseded_audit_pairs,
    }
