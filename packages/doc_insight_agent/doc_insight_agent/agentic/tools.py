"""Agentic workflow tools (v2): Ontology expansion, A-path facts, B-path RAG, Tabular SQL/CSV query, and Cross-Check.

INVARIANT: Zero tenant-specific strings inside packages/. Numerical math delegates strictly to derive.OPS (no LLM).
"""

from __future__ import annotations

import csv
import logging
import re
import sqlite3
from pathlib import Path
from typing import Any

from doc_index_tool.index_db import _tokenize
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
    ) -> dict[str, Any]:
        return expand_keywords_and_traverse(
            query,
            store,
            index_db=index_db,
            playbook_config=playbook_config,
            llm_client=llm_client,
            max_hops=max_hops,
            max_expansions=max_expansions,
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
    ) -> dict[str, Any]:
        term_lows = [t.lower() for t in (terms or []) if t]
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
            payload.setdefault("node_id", node["node_id"])
            payload.setdefault("source_doc", node.get("source_doc", ""))
            payload.setdefault("loc", node.get("loc", ""))
            payload.setdefault("exp", node.get("exp", ""))
            if as_of and payload.get("as_of") and payload.get("as_of") != as_of:
                continue

            hay = f"{node.get('label', '')} {payload.get('key', '')} {node.get('exp', '')}".lower()
            if term_lows and not any(tl in hay for tl in term_lows):
                continue

            if node["node_id"] in superseded_map:
                payload["superseded_by"] = superseded_map[node["node_id"]]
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
    ) -> dict[str, Any]:
        if index_db is None:
            return {"b_chunks": [], "linked_a_facts": []}

        hits = index_db.search_hybrid(query, limit=limit)
        linked_facts: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        if store is not None:
            for hit in hits:
                for aid in hit.get("linked_a_nodes", []) or []:
                    if aid in seen_ids:
                        continue
                    node = store.get_node(aid)
                    if node and node["kind"] == "a_fact":
                        seen_ids.add(aid)
                        linked_facts.append(dict(node.get("payload") or {}))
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
            if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", tbl_name):
                return [], []
            p = Path(db_file)
            if not p.exists():
                return [], []
            conn = sqlite3.connect(f"file:{p.resolve()}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            try:
                cols = [r["name"] for r in conn.execute(f'PRAGMA table_info("{tbl_name}")').fetchall()]
                rows = [dict(r) for r in conn.execute(f'SELECT * FROM "{tbl_name}"').fetchall()]
                return cols, rows
            finally:
                conn.close()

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

    def run(
        self,
        *,
        table_meta: dict[str, Any],
        context_terms: list[str] | None = None,
        group_by: str | None = None,
    ) -> dict[str, Any]:
        query_ref = str(table_meta.get("query_ref", ""))
        headers, rows = self._load_rows(query_ref)
        if not rows:
            return {
                "node_id": table_meta.get("node_id"),
                "table_name": table_meta.get("table_name"),
                "query_ref": query_ref,
                "matched_rows": 0,
                "groups": {},
                "applied_filter": None,
            }

        # Automatically detect matching categorical filter value(s) from context terms
        ctx_text = " ".join(context_terms or []).lower()
        ctx_tokens = set(_tokenize(ctx_text))
        filter_col: str | None = None
        matched_vals: list[str] = []

        for col in headers:
            distinct_vals = {str(r.get(col, "")).strip() for r in rows[:200] if r.get(col) is not None}
            # Consider categorical string columns with reasonable cardinality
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
            applied_filter: dict[str, Any] | None = (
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

        groups = self._aggregate_period_groups(filtered_rows, gb_col, numeric_cols)
        breakdown_by_filter: dict[str, dict[str, dict[str, float]]] | None = None
        if filter_col and len(matched_vals) >= 2:
            breakdown_by_filter = {
                val: self._aggregate_period_groups(
                    [r for r in filtered_rows if str(r.get(filter_col, "")).strip() == val],
                    gb_col,
                    numeric_cols,
                )
                for val in matched_vals
            }

        return {
            "node_id": table_meta.get("node_id"),
            "table_name": table_meta.get("table_name"),
            "source_doc": table_meta.get("source_doc"),
            "query_ref": query_ref,
            "applied_filter": applied_filter,
            "matched_rows": len(filtered_rows),
            "total_rows": len(rows),
            "groups": groups,
            "breakdown_by_filter": breakdown_by_filter,
        }

    def _aggregate_period_groups(
        self,
        target_rows: list[dict[str, Any]],
        gb_col: str | None,
        numeric_cols: list[str],
    ) -> dict[str, dict[str, float]]:
        """Aggregate numeric columns by period/group column using deterministic OPS.mean."""
        groups: dict[str, dict[str, float]] = {}
        if not gb_col:
            return groups

        buckets: dict[str, list[dict[str, Any]]] = {}
        for r in target_rows:
            raw_g = str(r.get(gb_col, "")).strip()
            # Collapse YYYY-MM into YYYY-QN when applicable for clean quarterly comparison
            m_ym = re.match(r"^(\d{4})-(\d{2})$", raw_g)
            if m_ym:
                q_num = (int(m_ym.group(2)) - 1) // 3 + 1
                g_key = f"{m_ym.group(1)}Q{q_num}"
            else:
                g_key = raw_g or "ALL"
            buckets.setdefault(g_key, []).append(r)

        for g_key in sorted(buckets.keys()):
            b_rows = buckets[g_key]
            agg: dict[str, float] = {"count": float(len(b_rows))}
            for nc in numeric_cols:
                vals = []
                for br in b_rows:
                    try:
                        vals.append(float(str(br[nc]).replace(",", "")))
                    except (ValueError, TypeError, KeyError):
                        pass
                if vals:
                    mean_val = OPS["mean"](vals, {})
                    if mean_val is not None:
                        agg[f"avg_{nc}"] = round(mean_val, 2)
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
    ) -> dict[str, Any]:
        derived_metrics: list[dict[str, Any]] = []
        warnings: list[str] = []
        verified_links: list[dict[str, Any]] = []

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

        # 2. Cross-check B-path chunk numbers vs A-path confirmed & superseded numbers
        sup_vals = {
            str(int(s["numeric_value"]))
            for s in superseded_a_facts
            if isinstance(s.get("numeric_value"), (int, float))
        }
        active_vals = {
            str(int(a["numeric_value"])): a
            for a in active_a_facts
            if isinstance(a.get("numeric_value"), (int, float))
        }

        for chunk in b_chunks:
            txt = str(chunk.get("text", ""))
            txt_nocomma = txt.replace(",", "")
            matched_active = []
            for v_str, fact in active_vals.items():
                if v_str in txt_nocomma:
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
                if sv in txt_nocomma and sv not in active_vals:
                    warnings.append(
                        f"B-path chunk {chunk.get('chunk_id')} mentions superseded value {sv}; "
                        "overridden by confirmed A-path."
                    )

        for sup in superseded_a_facts:
            warnings.append(
                f"잠정/구버전 데이터 배제: {sup.get('source_doc')} ({sup.get('key')}={sup.get('value')})"
            )

        return {
            "derived_metrics": derived_metrics,
            "verified_links": verified_links,
            "warnings": warnings,
            "cross_check_pass": True,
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
    ) -> dict[str, Any]:
        root_dir = Path(normalized_docs_dir)
        excluded_set = {str(d).strip() for d in (excluded_source_docs or []) if str(d).strip()}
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
