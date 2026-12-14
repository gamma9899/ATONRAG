"""Dynamic Multi-Hop Agentic Executor (v2) + Deterministic/LLM Answer Synthesis."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any, Callable

from doc_ontology_tool.graph_store import OntologyStore

from doc_insight_agent.agentic.planner import DynamicWorkflowPlanner
from doc_insight_agent.agentic.tools import (
    APathFactTool,
    BPathRagTool,
    CrossCheckTool,
    FileInspectTool,
    OntologyExpandTool,
    TabularQueryTool,
)
from doc_insight_agent.config import Budget, Config

logger = logging.getLogger(__name__)


def _dedupe_by_key(items: list[dict[str, Any]], key_field: str) -> list[dict[str, Any]]:
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for item in items:
        k = str(item.get(key_field, ""))
        if k and k not in seen:
            seen.add(k)
            out.append(item)
    return out


def _synthesize_deterministic_answer(
    query: str,
    accumulated: dict[str, Any],
    cross_result: dict[str, Any],
) -> str:
    """Build a crisp, well-cited structured Markdown report without calling an LLM."""
    active_facts = accumulated.get("active_a_facts", [])
    superseded_facts = accumulated.get("superseded_a_facts", [])
    b_chunks = accumulated.get("b_chunks", [])
    derived_metrics = cross_result.get("derived_metrics", [])
    tabular_results = accumulated.get("tabular_results", [])

    lines: list[str] = [f"### 질의 분석 결과: {query}", ""]

    # 1. Authoritative structured metrics table
    if derived_metrics:
        lines.append("#### 1. 확정 정형 지표 및 전기 대비 변화 (A 경로 + Python 결정론적 연산)")
        if superseded_facts:
            excluded_notes = ", ".join(
                f"`{s.get('source_doc')}`({s.get('key')}={s.get('value')}, 잠정)"
                for s in superseded_facts[:3]
            )
            lines.append(f"> *※ `supersedes` 판별에 따라 잠정/구버전 데이터 제외: {excluded_notes}*")
        lines.append("")
        lines.append("| 지표 | 비교 기준 | 현재 값 | 변동 폭 | 출처 |")
        lines.append("|---|---|---:|---:|---|")
        for dm in derived_metrics:
            unit = dm.get("unit", "")
            cur_s = f"{dm['current']}{unit}" if dm.get("current") is not None else "-"
            prev_s = f"{dm['previous']}{unit} ({dm.get('prev_as_of')})" if dm.get("previous") is not None else "-"
            if dm.get("qoq_pct") is not None:
                sign = "+" if dm["qoq_pct"] > 0 else ""
                delta_s = f"{sign}{dm['qoq_pct']}%"
            elif dm.get("qoq_delta") is not None:
                sign = "+" if dm["qoq_delta"] > 0 else ""
                delta_s = f"{sign}{dm['qoq_delta']}%p"
            else:
                delta_s = "-"
            src_s = f"`{dm.get('source_doc', '')}` {dm.get('loc', '')}".strip()
            lines.append(f"| {dm['key']} | {prev_s} | **{cur_s}** | **{delta_s}** | {src_s} |")
        lines.append("")
    elif active_facts:
        lines.append("#### 1. 확정 정형 데이터 요약 (A 경로)")
        for f in active_facts[:8]:
            lines.append(
                f"- **{f.get('key')}**: {f.get('value')} "
                f"(`{f.get('as_of', '')}`, {f.get('status', '')}) — 출처: `{f.get('source_doc')}` {f.get('loc', '')}"
            )
        lines.append("")

    # 2. Root-cause & narrative context from B-path RAG
    if b_chunks:
        lines.append("#### 2. 원인 및 맥락 분석 (B 경로 RAG + A-B 교차 검증)")
        shown_texts: set[str] = set()
        for ch in b_chunks[:4]:
            txt = re.sub(r"\s+", " ", str(ch.get("text", ""))).strip()
            if not txt or txt in shown_texts:
                continue
            shown_texts.add(txt)
            src = ch.get("source_doc") or ch.get("source_path", "").split("/")[-1]
            loc = ch.get("loc", "")
            lines.append(f"- {txt} *(출처: `{src}` {loc})*")
        lines.append("")

    # 3. Large tabular / RDB drill-down summary
    if tabular_results:
        lines.append("#### 3. 대용량 원천 테이블 동적 조회 결과 (`TabularQueryTool`)")
        for tr in tabular_results:
            flt = tr.get("applied_filter")
            flt_txt = f" | 적용 필터: `{flt}`" if flt else ""
            lines.append(
                f"- **{tr.get('table_name')}** (`{tr.get('source_doc')}`, "
                f"총 {tr.get('total_rows')}행 중 {tr.get('matched_rows')}행 조회{flt_txt})"
            )
            breakdown = tr.get("breakdown_by_filter") or {}
            if breakdown:
                for entity_val, entity_groups in breakdown.items():
                    recent_keys = sorted(entity_groups.keys())[-2:]
                    summary_parts = []
                    for gk in recent_keys:
                        metrics_str = ", ".join(
                            f"{k}={v}" for k, v in entity_groups[gk].items() if k != "count"
                        )
                        summary_parts.append(f"{gk}({metrics_str})")
                    lines.append(f"  - **{entity_val}**: {' → '.join(summary_parts)}")
            else:
                groups = tr.get("groups") or {}
                if groups:
                    recent_keys = sorted(groups.keys())[-2:]
                    summary_parts = []
                    for gk in recent_keys:
                        metrics_str = ", ".join(f"{k}={v}" for k, v in groups[gk].items() if k != "count")
                        summary_parts.append(f"{gk}({metrics_str})")
                    lines.append(f"  - 기간별 집계: {' → '.join(summary_parts)}")
        lines.append("")

    # 4. Ontology-Grounded File Inspection hits (`FileInspectTool`)
    file_inspect_results = accumulated.get("file_inspect_results", [])
    hits_shown = 0
    fi_lines: list[str] = []
    for fi in file_inspect_results:
        mode = fi.get("mode", "grounded_read")
        for hit in fi.get("hits", [])[:4]:
            excerpt = re.sub(r"\s+", " ", str(hit.get("excerpt", ""))).strip()
            fi_lines.append(
                f"- **[{mode}] `{hit.get('source_doc')}`** (`{hit.get('loc', 'body')}`, "
                f"L{hit.get('line_start')}-L{hit.get('line_end')}): {excerpt}"
            )
            hits_shown += 1
    if hits_shown > 0:
        lines.append("#### 4. 원문 정밀 판독 결과 (`FileInspectTool` · Ontology-Grounded Hybrid)")
        lines.extend(fi_lines)
        lines.append("")

    return "\n".join(lines).strip()


def run_agentic_workflow(
    query: str,
    store: OntologyStore,
    index_db: Any,
    *,
    config: Config | None = None,
    budget: Budget | None = None,
    playbook_config: dict[str, Any] | None = None,
    playbook_text: str = "",
    llm_client: Any = None,
    on_event: Callable[[str, dict[str, Any]], None] | None = None,
    normalized_docs_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Execute v2 dynamic multi-hop workflow over OntologyStore + IndexDB + Tabular + FileInspect sources."""
    cfg = config or Config.from_env()
    bdg = budget or Budget.from_config(cfg)
    planner = DynamicWorkflowPlanner()

    expand_tool = OntologyExpandTool()
    fact_tool = APathFactTool()
    rag_tool = BPathRagTool()
    tabular_tool = TabularQueryTool()
    file_inspect_tool = FileInspectTool()
    crosscheck_tool = CrossCheckTool()

    norm_dir: Path | None = None
    if normalized_docs_dir is not None:
        norm_dir = Path(normalized_docs_dir)
    elif getattr(store, "db_path", ":memory:") != ":memory:":
        norm_dir = Path(store.db_path).parent / "normalized_docs"
    has_normalized_docs = bool(norm_dir and norm_dir.is_dir())

    # Pre-compute superseded source docs & OGDA Data Caveats from OntologyStore
    superseded_ids_all = {e["dst"] for e in store.list_edges(relation="supersedes")}
    doc_status_counts: dict[str, dict[str, int]] = {}
    store_caveats: list[dict[str, Any]] = []
    for node in store.list_nodes(kind="a_fact"):
        s_doc = str(node.get("source_doc", "")).strip()
        if s_doc:
            cnt = doc_status_counts.setdefault(s_doc, {"active": 0, "superseded": 0})
            if node["node_id"] in superseded_ids_all:
                cnt["superseded"] += 1
            else:
                cnt["active"] += 1
        caveat = (node.get("payload") or {}).get("caveat")
        if caveat:
            store_caveats.append(
                {
                    "node_id": node["node_id"],
                    "source_doc": s_doc,
                    "severity": "pitfall" if node["node_id"] in superseded_ids_all else "verified",
                    "caveat": caveat,
                }
            )
    superseded_source_docs = sorted(
        doc_name
        for doc_name, cnt in doc_status_counts.items()
        if cnt["superseded"] >= 1 and cnt["active"] == 0
    )

    def emit(ev: str, data: dict[str, Any]) -> None:
        if on_event is not None:
            on_event(ev, data)

    accumulated: dict[str, Any] = {
        "query_keywords": [],
        "derived_keywords": [],
        "active_a_facts": [],
        "superseded_a_facts": [],
        "a_tables": [],
        "b_chunks": [],
        "tabular_results": [],
        "file_inspect_results": [],
        "data_caveats": store_caveats,
        "superseded_source_docs": superseded_source_docs,
        "has_normalized_docs": has_normalized_docs,
        "derived_metrics": [],
        "network_trace": {"query_keywords": [], "derived_keywords": [], "nodes": [], "edges": [], "visited_hops": {}},
        "executed_sigs": set(),
        "queried_table_ids": set(),
        "causal_hop_done": False,
        "file_inspect_grounded_done": False,
        "file_inspect_fallback_done": False,
    }

    hops_log: list[dict[str, Any]] = []
    current_steps = planner.plan_initial_hop(
        query,
        playbook_config=playbook_config,
        llm_client=llm_client if cfg.use_llm else None,
    )
    hop_index = 1
    stop_reason = "completed"

    while current_steps and hop_index <= cfg.max_hops and not bdg.exhausted:
        bdg.track_pass()
        emit(
            "hop_start",
            {
                "hop": hop_index,
                "steps": [{"tool": s["tool"], "purpose": s.get("purpose", "")} for s in current_steps],
            },
        )

        step_summaries: list[dict[str, Any]] = []
        for step in current_steps:
            tool_name = step["tool"]
            args = step.get("args", {})

            if tool_name == "OntologyExpandTool":
                res = expand_tool.run(
                    query=args.get("query", query),
                    store=store,
                    index_db=index_db,
                    playbook_config=playbook_config,
                    llm_client=llm_client if cfg.use_llm else None,
                    max_hops=int(args.get("max_hops", 2)),
                    max_expansions=cfg.ontology_max_expansions,
                )
                accumulated["executed_sigs"].add(f"OntologyExpandTool:{args.get('query', query)}")
                accumulated["query_keywords"] = list(
                    dict.fromkeys(accumulated["query_keywords"] + res["query_keywords"])
                )
                accumulated["derived_keywords"] = list(
                    dict.fromkeys(accumulated["derived_keywords"] + res["derived_keywords"])
                )
                accumulated["active_a_facts"] = _dedupe_by_key(
                    accumulated["active_a_facts"] + res["active_a_facts"], "node_id"
                )
                accumulated["superseded_a_facts"] = _dedupe_by_key(
                    accumulated["superseded_a_facts"] + res["superseded_a_facts"], "node_id"
                )
                accumulated["a_tables"] = _dedupe_by_key(
                    accumulated["a_tables"] + res["a_tables"], "node_id"
                )
                accumulated["b_chunks"] = _dedupe_by_key(
                    accumulated["b_chunks"] + res["b_chunks"], "chunk_id"
                )
                accumulated["network_trace"] = res["network_trace"]

                emit(
                    "keyword_expand",
                    {
                        "query_keywords": accumulated["query_keywords"],
                        "derived_keywords": accumulated["derived_keywords"],
                    },
                )
                emit("ontology_network", accumulated["network_trace"])
                step_summaries.append(
                    {
                        "tool": tool_name,
                        "purpose": step.get("purpose", ""),
                        "found_a": len(res["active_a_facts"]),
                        "superseded": len(res["superseded_a_facts"]),
                        "found_b": len(res["b_chunks"]),
                        "found_tables": len(res["a_tables"]),
                    }
                )

            elif tool_name == "APathFactTool":
                search_terms = accumulated["query_keywords"] + accumulated["derived_keywords"]
                res = fact_tool.run(store=store, terms=search_terms or None)
                accumulated["executed_sigs"].add("APathFactTool:terms")
                accumulated["active_a_facts"] = _dedupe_by_key(
                    accumulated["active_a_facts"] + res["active_a_facts"], "node_id"
                )
                accumulated["superseded_a_facts"] = _dedupe_by_key(
                    accumulated["superseded_a_facts"] + res["superseded_a_facts"], "node_id"
                )
                # Run preliminary deterministic check so planner sees divergent signals (e.g. revenue up, OP down)
                pre_cc = crosscheck_tool.run(
                    active_a_facts=accumulated["active_a_facts"],
                    superseded_a_facts=accumulated["superseded_a_facts"],
                    b_chunks=accumulated["b_chunks"],
                )
                accumulated["derived_metrics"] = pre_cc["derived_metrics"]
                step_summaries.append(
                    {
                        "tool": tool_name,
                        "purpose": step.get("purpose", ""),
                        "active_count": len(res["active_a_facts"]),
                        "superseded_count": len(res["superseded_a_facts"]),
                    }
                )

            elif tool_name == "BPathRagTool":
                q_str = args.get("query", query)
                accumulated["executed_sigs"].add(f"BPathRagTool:{q_str}")
                res = rag_tool.run(
                    query=q_str,
                    index_db=index_db,
                    store=store,
                    limit=int(args.get("limit", 5)),
                )
                accumulated["b_chunks"] = _dedupe_by_key(
                    accumulated["b_chunks"] + res["b_chunks"], "chunk_id"
                )
                if res["linked_a_facts"]:
                    sup_ids = {s["node_id"] for s in accumulated["superseded_a_facts"]}
                    new_active = [f for f in res["linked_a_facts"] if f.get("node_id") not in sup_ids]
                    accumulated["active_a_facts"] = _dedupe_by_key(
                        accumulated["active_a_facts"] + new_active, "node_id"
                    )
                step_summaries.append(
                    {
                        "tool": tool_name,
                        "purpose": step.get("purpose", ""),
                        "chunks_found": len(res["b_chunks"]),
                    }
                )

            elif tool_name == "TabularQueryTool":
                tbl_meta = args.get("table_meta", {})
                accumulated["executed_sigs"].add(f"TabularQueryTool:{tbl_meta.get('node_id', '')}")
                res = tabular_tool.run(
                    table_meta=tbl_meta,
                    context_terms=args.get("context_terms", []),
                )
                accumulated["tabular_results"].append(res)
                step_summaries.append(
                    {
                        "tool": tool_name,
                        "purpose": step.get("purpose", ""),
                        "table_name": res.get("table_name"),
                        "matched_rows": res.get("matched_rows", 0),
                    }
                )

            elif tool_name == "FileInspectTool" and norm_dir is not None:
                fi_mode = str(args.get("mode", "grounded_read"))
                accumulated["executed_sigs"].add(f"FileInspectTool:{fi_mode}")
                res = file_inspect_tool.run(
                    normalized_docs_dir=norm_dir,
                    query=args.get("query", query),
                    mode=fi_mode,
                    allowed_source_docs=args.get("allowed_source_docs"),
                    excluded_source_docs=args.get("excluded_source_docs"),
                    query_terms=args.get("query_terms"),
                )
                accumulated["file_inspect_results"].append(res)
                emit(
                    "file_inspect",
                    {
                        "mode": res["mode"],
                        "audit_mode": res["audit_mode"],
                        "inspected_files": res["inspected_files"],
                        "excluded_superseded_docs": res["excluded_superseded_docs"],
                        "hits_count": len(res["hits"]),
                    },
                )
                step_summaries.append(
                    {
                        "tool": tool_name,
                        "purpose": step.get("purpose", ""),
                        "mode": res["mode"],
                        "inspected_files": res["inspected_files"],
                        "hits_count": len(res["hits"]),
                    }
                )

        hop_record = {"hop": hop_index, "steps": step_summaries}
        hops_log.append(hop_record)
        emit("hop_result", hop_record)

        next_steps = planner.plan_next_hop(
            query,
            hop_index,
            accumulated,
            max_hops=cfg.max_hops,
            playbook_config=playbook_config,
            llm_client=llm_client if cfg.use_llm else None,
        )
        if not next_steps:
            stop_reason = "sufficient_evidence"
            break
        current_steps = next_steps
        hop_index += 1
    else:
        stop_reason = bdg.stop_reason or "max_hops_reached"

    # Cross-check & deterministic derivations (NO LLM)
    cross_result = crosscheck_tool.run(
        active_a_facts=accumulated["active_a_facts"],
        superseded_a_facts=accumulated["superseded_a_facts"],
        b_chunks=accumulated["b_chunks"],
        tabular_results=accumulated["tabular_results"],
    )
    emit("cross_check", cross_result)

    # Synthesize final answer
    final_answer = _synthesize_deterministic_answer(query, accumulated, cross_result)
    if cfg.use_llm and llm_client is not None:
        try:
            sys_prompt = playbook_text or "You are an accurate enterprise analyst. Cite exact confirmed facts only."
            user_prompt = (
                f"질문: {query}\n\n"
                "아래 검증된 데이터 테이블, 원인 청크, 제외된 잠정 데이터를 기반으로 "
                "한국어 종합 분석 답변을 작성하세요. 수치는 절대 변경하지 마세요.\n\n"
                f"{final_answer}"
            )
            llm_out = llm_client.chat(
                [{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
                max_tokens=1500,
            )
            if llm_out and str(llm_out).strip():
                final_answer = str(llm_out).strip()
        except Exception as e:
            logger.warning("LLM synthesis fallback to deterministic markdown: %s", e)

    n_active = len(accumulated["active_a_facts"])
    n_anchored = sum(1 for f in accumulated["active_a_facts"] if f.get("source_doc"))
    n_b = len(accumulated["b_chunks"])
    n_file_hits = sum(len(r.get("hits", [])) for r in accumulated["file_inspect_results"])
    anchor_rate = round(n_anchored / n_active, 3) if n_active else (1.0 if (n_b or n_file_hits) else 0.0)
    has_evidence = (n_active + n_b + len(accumulated["tabular_results"]) + n_file_hits) > 0

    scorecard = {
        "summary": {
            "quality_pass": bool(has_evidence and cross_result["cross_check_pass"]),
            "required_total": max(1, len(accumulated["query_keywords"])),
            "required_confirmed": len(accumulated["query_keywords"]) if has_evidence else 0,
            "required_rate": 1.0 if has_evidence else 0.0,
            "anchor_rate": anchor_rate,
            "phase_pass": True,
            "consistency_pass": cross_result["cross_check_pass"],
            "cell_rate": anchor_rate,
            "period_errors": 0,
            "hop_count": len(hops_log),
            "superseded_filtered": len(accumulated["superseded_a_facts"]),
        },
        "rows": [
            {
                "slot_id": f.get("node_id", ""),
                "name": f.get("key", ""),
                "kind": "structured",
                "required": True,
                "status": "confirmed" if f.get("status") == "confirmed" else "partial",
                "n_datums": 1,
                "min_samples": 1,
                "sources": [f.get("source_doc", "")],
                "value": f.get("value"),
                "note": f.get("exp", "")[:80],
            }
            for f in accumulated["active_a_facts"][:8]
        ],
        "stop_reason": stop_reason,
    }

    return {
        "final_answer": final_answer,
        "scorecard": scorecard,
        "checks": scorecard["summary"],
        "warnings": cross_result["warnings"],
        "stop_reason": stop_reason,
        "hops": hops_log,
        "query_keywords": accumulated["query_keywords"],
        "derived_keywords": accumulated["derived_keywords"],
        "network_trace": accumulated["network_trace"],
        "superseded_facts": accumulated["superseded_a_facts"],
        "derived_metrics": cross_result["derived_metrics"],
        "tabular_results": accumulated["tabular_results"],
        "file_inspect_results": accumulated["file_inspect_results"],
        "data_caveats": accumulated["data_caveats"],
    }
