"""Unity Catalog / OpenLineage Export Bridge & Safe Read-Only ANSI SQL Builder (P3-W4).

Exports certified unstructured metrics, document lineage edges, and data caveat
registry as JSON + CSV (and optional Parquet via lazy `pyarrow` import) along with
an OpenLineage manifest. `build_safe_metric_sql()` enforces strict identifier
whitelists and parameterized filters to block SQL injection.

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

from doc_ontology_tool.graph_store import OntologyStore

_SAFE_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_TABLE_COLUMNS: dict[str, tuple[str, ...]] = {
    "certified_unstructured_metrics": (
        "node_id",
        "metric_concept",
        "entity_scope",
        "measure_type",
        "as_of",
        "value",
        "numeric_value",
        "unit",
        "canonical_numeric_value",
        "canonical_unit",
        "status",
        "source_doc",
        "loc",
        "caveat",
    ),
    "document_lineage_edges": (
        "src",
        "dst",
        "relation",
        "weight",
        "origin",
        "src_doc",
        "dst_doc",
        "reason",
    ),
    "data_caveat_registry": (
        "node_id",
        "source_doc",
        "severity",
        "as_of",
        "metric_concept",
        "caveat",
    ),
}


def _validate_ident(name: str, kind: str) -> str:
    clean = str(name or "").strip()
    if not _SAFE_IDENT_RE.match(clean):
        raise ValueError(f"Unsafe SQL {kind} identifier: {name!r}")
    return clean


def _write_csv(path: Path, columns: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(columns))
        writer.writeheader()
        for row in rows:
            writer.writerow({c: row.get(c, "") for c in columns})


def _try_write_parquet(path: Path, columns: tuple[str, ...], rows: list[dict[str, Any]]) -> bool:
    try:
        import pyarrow as pa  # type: ignore[import-not-found]
        import pyarrow.parquet as pq  # type: ignore[import-not-found]

        data = {c: [r.get(c) for r in rows] for c in columns}
        table = pa.table(data)
        pq.write_table(table, str(path))
        return True
    except Exception:
        return False


def export_catalog_bridge(
    store: OntologyStore,
    output_dir: str | Path,
    *,
    catalog_name: str = "aton_rag",
    schema_name: str = "unstructured_bridge",
    reconciliation_report: dict[str, Any] | None = None,
    export_parquet: bool = False,
) -> dict[str, Any]:
    """Export certified ontology artifacts to Unity Catalog / OpenLineage-compatible datasets."""
    cat = _validate_ident(catalog_name, "catalog")
    sch = _validate_ident(schema_name, "schema")
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    all_nodes = store.list_nodes()
    all_edges = store.list_edges()
    node_by_id = {n["node_id"]: n for n in all_nodes}
    superseded_ids = {e["dst"] for e in all_edges if e["relation"] == "supersedes"}

    metrics_rows: list[dict[str, Any]] = []
    caveat_rows: list[dict[str, Any]] = []
    for n in all_nodes:
        if n.get("kind") != "a_fact":
            continue
        nid = n["node_id"]
        pl = n.get("payload") or {}
        is_sup = nid in superseded_ids or bool(pl.get("rollup_stale"))
        if pl.get("caveat"):
            caveat_rows.append(
                {
                    "node_id": nid,
                    "source_doc": n.get("source_doc", ""),
                    "severity": "pitfall" if is_sup else "verified",
                    "as_of": n.get("as_of", ""),
                    "metric_concept": pl.get("metric_concept") or pl.get("key") or "",
                    "caveat": pl.get("caveat", ""),
                }
            )
        if is_sup:
            continue
        metrics_rows.append(
            {
                "node_id": nid,
                "metric_concept": pl.get("metric_concept") or pl.get("key") or "",
                "entity_scope": pl.get("entity_scope") or "",
                "measure_type": pl.get("measure_type") or "actual",
                "as_of": n.get("as_of", ""),
                "value": pl.get("value", ""),
                "numeric_value": pl.get("numeric_value"),
                "unit": pl.get("unit", ""),
                "canonical_numeric_value": pl.get("canonical_numeric_value"),
                "canonical_unit": pl.get("canonical_unit", ""),
                "status": n.get("status", ""),
                "source_doc": n.get("source_doc", ""),
                "loc": n.get("loc", ""),
                "caveat": pl.get("caveat", ""),
            }
        )

    lineage_rows: list[dict[str, Any]] = []
    for e in all_edges:
        src_n = node_by_id.get(e["src"]) or {}
        dst_n = node_by_id.get(e["dst"]) or {}
        lineage_rows.append(
            {
                "src": e["src"],
                "dst": e["dst"],
                "relation": e["relation"],
                "weight": float(e.get("weight", 1.0)),
                "origin": e.get("origin", ""),
                "src_doc": src_n.get("source_doc", ""),
                "dst_doc": dst_n.get("source_doc", ""),
                "reason": str((e.get("metadata") or {}).get("reason", "")),
            }
        )

    datasets = {
        "certified_unstructured_metrics": metrics_rows,
        "document_lineage_edges": lineage_rows,
        "data_caveat_registry": caveat_rows,
    }
    exported_files: dict[str, dict[str, Any]] = {}
    for tbl_name, rows in datasets.items():
        cols = _TABLE_COLUMNS[tbl_name]
        j_path = out / f"{tbl_name}.json"
        c_path = out / f"{tbl_name}.csv"
        j_path.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
        _write_csv(c_path, cols, rows)
        pq_written = False
        pq_path_str = ""
        if export_parquet:
            pq_path = out / f"{tbl_name}.parquet"
            pq_written = _try_write_parquet(pq_path, cols, rows)
            if pq_written:
                pq_path_str = str(pq_path)
        exported_files[tbl_name] = {
            "fqn": f"{cat}.{sch}.{tbl_name}",
            "row_count": len(rows),
            "columns": list(cols),
            "json": str(j_path),
            "csv": str(c_path),
            "parquet": pq_path_str or None,
            "parquet_exported": pq_written,
        }

    manifest = {
        "openlineage_schema_version": "1.0",
        "producer": "aton-rag-v3-bridge",
        "catalog": cat,
        "schema": sch,
        "datasets": exported_files,
        "reconciliation_summary": (reconciliation_report or {}).get("summary"),
    }
    manifest_path = out / "openlineage_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "manifest_path": str(manifest_path),
        "catalog": cat,
        "schema": sch,
        "datasets": exported_files,
    }


def build_safe_metric_sql(
    *,
    catalog_name: str = "aton_rag",
    schema_name: str = "unstructured_bridge",
    table_name: str = "certified_unstructured_metrics",
    select_columns: list[str] | None = None,
    filters: dict[str, Any] | None = None,
    agg_op: str | None = None,
    agg_column: str | None = None,
    group_by: list[str] | None = None,
    limit: int = 100,
) -> tuple[str, dict[str, Any]]:
    """Build a strictly read-only parameterized ANSI SQL query validated against schema whitelists."""
    cat = _validate_ident(catalog_name, "catalog")
    sch = _validate_ident(schema_name, "schema")
    tbl = _validate_ident(table_name, "table")
    if tbl not in _TABLE_COLUMNS:
        raise ValueError(f"Table '{tbl}' is not allowed in bridge SQL builder.")
    allowed_cols = set(_TABLE_COLUMNS[tbl])

    def _chk_col(c: str) -> str:
        ident = _validate_ident(c, "column")
        if ident not in allowed_cols:
            raise ValueError(f"Column '{ident}' not allowed on table '{tbl}'.")
        return ident

    gb_cols = [_chk_col(c) for c in (group_by or [])]
    if agg_op is not None:
        norm_op = str(agg_op).strip().upper()
        if norm_op not in ("SUM", "AVG", "MIN", "MAX", "COUNT"):
            raise ValueError(f"Unsupported aggregation operator: {agg_op!r}")
        if norm_op == "COUNT" and (not agg_column or agg_column == "*"):
            agg_expr = "COUNT(*) AS metric_agg"
        else:
            ac = _chk_col(str(agg_column or ""))
            agg_expr = f"{norm_op}({ac}) AS metric_agg"
        proj_parts = gb_cols + [agg_expr]
    elif select_columns:
        proj_parts = [_chk_col(c) for c in select_columns]
    else:
        proj_parts = list(_TABLE_COLUMNS[tbl])

    where_parts: list[str] = []
    params: dict[str, Any] = {}
    for idx, (col, val) in enumerate((filters or {}).items()):
        c_safe = _chk_col(col)
        p_name = f"p_{idx}"
        if isinstance(val, (list, tuple, set)):
            items = list(val)
            if not items:
                continue
            ph_list = []
            for j, iv in enumerate(items):
                pk = f"{p_name}_{j}"
                ph_list.append(f":{pk}")
                params[pk] = iv
            where_parts.append(f"{c_safe} IN ({', '.join(ph_list)})")
        else:
            where_parts.append(f"{c_safe} = :{p_name}")
            params[p_name] = val

    safe_limit = max(1, min(10000, int(limit)))
    sql = f"SELECT {', '.join(proj_parts)} FROM {cat}.{sch}.{tbl}"
    if where_parts:
        sql += " WHERE " + " AND ".join(where_parts)
    if gb_cols:
        sql += " GROUP BY " + ", ".join(gb_cols)
    sql += f" LIMIT {safe_limit}"
    return sql, params
