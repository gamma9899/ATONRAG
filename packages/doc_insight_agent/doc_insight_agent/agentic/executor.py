"""Dynamic Multi-Hop Agentic Executor (v2) + Deterministic/LLM Answer Synthesis."""

from __future__ import annotations

import logging
import re
import time
from pathlib import Path
from typing import Any, Callable

from doc_index_tool.index_db import is_acl_allowed
from doc_ontology_tool.graph_store import OntologyStore

from doc_insight_agent.agentic.planner import DynamicWorkflowPlanner
from doc_insight_agent.agentic.query_frame import evaluate_abstention, parse_query_frame
from doc_insight_agent.agentic.synthesizer import (
    _synthesize_deterministic_answer,
    synthesize_answer,
)
from doc_insight_agent.agentic.tools import (
    APathFactTool,
    BPathRagTool,
    CrossCheckTool,
    FileInspectTool,
    OntologyExpandTool,
    TabularQueryTool,
)
from doc_insight_agent.config import Budget, Config
from doc_insight_agent.harness.registry import apply_harness_to_playbook
from doc_insight_agent.harness.task_recursion import (
    MAX_TASK_RECURSION,
    needs_task_recursion,
    run_task_level_recursion,
)

logger = logging.getLogger(__name__)
__all__ = ["_synthesize_deterministic_answer", "run_agentic_workflow"]

_PII_RES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b\d{6}-[1-4]\d{6}\b"), "[REDACTED_RRN]"),
    (re.compile(r"\b01[016789]-\d{3,4}-\d{4}\b"), "[REDACTED_PHONE]"),
    (re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b"), "[REDACTED_CARD]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
]


def _mask_pii_text(text: str) -> tuple[str, int]:
    if not text:
        return "", 0
    out = str(text)
    count = 0
    for pat, repl in _PII_RES:
        found = pat.findall(out)
        if found:
            count += len(found)
            out = pat.sub(repl, out)
    return out, count


def _estimate_token_cost(llm_calls: int, query_text: str, answer_text: str, model: str = "") -> tuple[int, int, float]:
    if llm_calls <= 0:
        return 0, 0, 0.0
    p_tok = max(llm_calls * 120, len(query_text) // 2 + llm_calls * 80)
    c_tok = max(llm_calls * 60, len(answer_text) // 2)
    m_low = str(model or "").lower()
    in_p, out_p = (0.50, 1.50)
    if "gpt-4o-mini" in m_low:
        in_p, out_p = (0.15, 0.60)
    elif "gpt-4o" in m_low:
        in_p, out_p = (2.50, 10.00)
    cost = round((p_tok / 1_000_000.0) * in_p + (c_tok / 1_000_000.0) * out_p, 6)
    return p_tok, c_tok, cost


def _dedupe_by_key(items: list[dict[str, Any]], key_field: str) -> list[dict[str, Any]]:
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for item in items:
        k = str(item.get(key_field, ""))
        if k and k not in seen:
            seen.add(k)
            out.append(item)
    return out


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
    trace_store: Any = None,
    agent_id: str = "",
    session_id: str = "",
    ingest_run_id: str = "",
    harness_version: str = "H0",
    harness_spec: dict[str, Any] | None = None,
    _in_probe: bool = False,
    _in_sub_query: bool = False,
    mask_pii_output: bool = False,
    user_groups: list[str] | set[str] | None = None,
    session_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute v2/v3 dynamic multi-hop workflow over OntologyStore + IndexDB + Tabular + FileInspect sources."""
    t0 = time.perf_counter()
    cfg = config or Config.from_env()
    bdg = budget or Budget.from_config(cfg)
    planner = DynamicWorkflowPlanner()

    eff_playbook = apply_harness_to_playbook(playbook_config, harness_spec)
    planner_policy: dict[str, Any] = dict((harness_spec or {}).get("planner_policy") or {})
    ontology_rules: dict[str, Any] = dict((harness_spec or {}).get("ontology_rules") or {})
    synthesizer_policy: dict[str, Any] = dict((harness_spec or {}).get("synthesizer_policy") or {})
    synthesis_prompts: dict[str, Any] = dict((harness_spec or {}).get("synthesis_prompts") or {})
    eff_max_hops = int(planner_policy.get("max_hops", cfg.max_hops) or cfg.max_hops)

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

    # Pre-compute ACL-blocked docs, superseded source docs & OGDA Data Caveats from OntologyStore
    acl_blocked_docs: set[str] = set()
    if user_groups is not None:
        for node in store.list_nodes():
            pl = node.get("payload") or {}
            s_doc = str(node.get("source_doc", "")).strip()
            if s_doc and not is_acl_allowed(pl.get("acl_groups"), user_groups):
                acl_blocked_docs.add(s_doc)

    superseded_ids_all = {e["dst"] for e in store.list_edges(relation="supersedes")}
    doc_status_counts: dict[str, dict[str, int]] = {}
    store_caveats: list[dict[str, Any]] = []
    for node in store.list_nodes(kind="a_fact"):
        s_doc = str(node.get("source_doc", "")).strip()
        if s_doc and s_doc in acl_blocked_docs:
            continue
        payload = node.get("payload") or {}
        if s_doc:
            cnt = doc_status_counts.setdefault(s_doc, {"active": 0, "active_prov": 0, "superseded": 0})
            if node["node_id"] in superseded_ids_all:
                cnt["superseded"] += 1
            else:
                cnt["active"] += 1
                if node.get("status") == "provisional" or payload.get("rollup_stale"):
                    cnt["active_prov"] += 1
        caveat = payload.get("caveat")
        if caveat:
            is_pitfall = node["node_id"] in superseded_ids_all or bool(payload.get("rollup_stale"))
            store_caveats.append(
                {
                    "node_id": node["node_id"],
                    "source_doc": s_doc,
                    "severity": "pitfall" if is_pitfall else "verified",
                    "caveat": caveat,
                }
            )
    raw_caveat_mem = (
        eff_playbook.get("harness_caveat_memory")
        or (harness_spec or {}).get("caveat_memory")
        or []
    )
    for cm_idx, cm in enumerate(raw_caveat_mem):
        if isinstance(cm, dict):
            cm_text = str(cm.get("caveat") or cm.get("text") or cm.get("note") or "").strip()
            if not cm_text:
                continue
            store_caveats.append(
                {
                    "node_id": str(cm.get("node_id") or f"harness_caveat_{cm_idx + 1}"),
                    "source_doc": str(cm.get("source_doc") or "harness_caveat_memory"),
                    "severity": str(cm.get("severity") or "pitfall"),
                    "caveat": cm_text,
                    "origin": "harness_caveat_memory",
                }
            )
        elif str(cm or "").strip():
            store_caveats.append(
                {
                    "node_id": f"harness_caveat_{cm_idx + 1}",
                    "source_doc": "harness_caveat_memory",
                    "severity": "pitfall",
                    "caveat": str(cm).strip(),
                    "origin": "harness_caveat_memory",
                }
            )
    superseded_source_docs = sorted(
        doc_name
        for doc_name, cnt in doc_status_counts.items()
        if cnt["superseded"] >= 1 and (cnt["active"] == 0 or cnt["active_prov"] == cnt["active"])
    )
    all_excluded_docs = sorted(set(superseded_source_docs) | acl_blocked_docs)

    def emit(ev: str, data: dict[str, Any]) -> None:
        if on_event is not None:
            on_event(ev, data)

    trace_id = ""
    if trace_store is not None:
        trace_id = trace_store.start_query_trace(
            query,
            agent_id=agent_id,
            session_id=session_id,
            ingest_run_id=ingest_run_id,
            harness_version=harness_version,
        )

    qf_t0 = time.perf_counter()
    query_frame = parse_query_frame(
        query,
        store=store,
        playbook_config=eff_playbook,
        llm_client=llm_client if cfg.use_llm else None,
        session_context=session_context,
    )
    effective_query = str(query_frame.get("resolved_query") or query)
    if trace_store is not None and trace_id:
        trace_store.append_span(
            trace_id,
            "query_frame",
            hop_index=0,
            latency_ms=(time.perf_counter() - qf_t0) * 1000.0,
            input_data={"query": query, "session_id": session_id},
            output_data=dict(query_frame),
        )
    emit("query_frame", dict(query_frame))

    accumulated: dict[str, Any] = {
        "query_frame": query_frame,
        "query_keywords": [],
        "derived_keywords": [],
        "active_a_facts": [],
        "superseded_a_facts": [],
        "a_tables": [],
        "active_clauses": [],
        "b_chunks": [],
        "tabular_results": [],
        "file_inspect_results": [],
        "data_caveats": store_caveats,
        "superseded_source_docs": all_excluded_docs,
        "has_normalized_docs": has_normalized_docs,
        "derived_metrics": [],
        "matched_clusters": [],
        "candidate_decisions": [],
        "visited_nodes": 0,
        "network_trace": {"query_keywords": [], "derived_keywords": [], "nodes": [], "edges": [], "visited_hops": {}},
        "executed_sigs": set(),
        "queried_table_ids": set(),
        "causal_hop_done": False,
        "file_inspect_grounded_done": False,
        "file_inspect_fallback_done": False,
    }

    hops_log: list[dict[str, Any]] = []
    current_steps = planner.plan_initial_hop(
        effective_query,
        playbook_config=eff_playbook,
        llm_client=llm_client if cfg.use_llm else None,
        query_frame=query_frame,
        planner_policy=planner_policy,
    )
    hop_index = 1
    stop_reason = "completed"

    while current_steps and hop_index <= eff_max_hops and not bdg.exhausted:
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
            step_t0 = time.perf_counter()
            step_summary: dict[str, Any] | None = None

            if tool_name == "OntologyExpandTool":
                res = expand_tool.run(
                    query=args.get("query", effective_query),
                    store=store,
                    index_db=index_db,
                    playbook_config=eff_playbook,
                    llm_client=llm_client if cfg.use_llm else None,
                    max_hops=int(args.get("max_hops", 2)),
                    max_expansions=cfg.ontology_max_expansions,
                    excluded_source_docs=all_excluded_docs,
                    query_frame=args.get("query_frame", query_frame),
                    top_k_nodes=args.get("top_k_nodes"),
                    user_groups=user_groups,
                    ontology_rules=ontology_rules,
                )
                accumulated["executed_sigs"].add(f"OntologyExpandTool:{args.get('query', effective_query)}")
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
                accumulated["active_clauses"] = _dedupe_by_key(
                    accumulated["active_clauses"] + list(res.get("active_clauses") or []), "node_id"
                )
                accumulated["b_chunks"] = _dedupe_by_key(
                    accumulated["b_chunks"] + res["b_chunks"], "chunk_id"
                )
                accumulated["matched_clusters"] = list(res.get("matched_clusters") or [])
                accumulated["candidate_decisions"] = list(res.get("candidate_decisions") or [])
                accumulated["visited_nodes"] = max(
                    accumulated["visited_nodes"],
                    int(res.get("visited_node_count", len((res.get("network_trace") or {}).get("nodes", [])))),
                )
                accumulated["network_trace"] = res["network_trace"]

                if trace_store is not None and trace_id:
                    trace_store.record_candidate_decisions(
                        trace_id,
                        accumulated["candidate_decisions"],
                        hop_index=hop_index,
                    )
                    trace_store.append_span(
                        trace_id,
                        "key_match",
                        hop_index=hop_index,
                        tool_name=tool_name,
                        latency_ms=0.0,
                        input_data={"query": args.get("query", effective_query)},
                        output_data={
                            "matched_count": len(accumulated["matched_clusters"]),
                            "matched_labels": [m.get("canonical_label") for m in accumulated["matched_clusters"]],
                        },
                    )
                    trace_store.append_span(
                        trace_id,
                        "graph_traverse",
                        hop_index=hop_index,
                        tool_name=tool_name,
                        latency_ms=0.0,
                        input_data={"max_hops": int(args.get("max_hops", 2)), "top_k_nodes": args.get("top_k_nodes")},
                        output_data={
                            "visited_nodes": accumulated["visited_nodes"],
                            "found_a": len(res["active_a_facts"]),
                            "found_tables": len(res["a_tables"]),
                            "found_b": len(res["b_chunks"]),
                        },
                    )

                emit(
                    "key_cluster_match",
                    {
                        "matched_clusters": accumulated["matched_clusters"],
                        "candidate_count": len(accumulated["candidate_decisions"]),
                        "visited_nodes": accumulated["visited_nodes"],
                    },
                )
                emit(
                    "keyword_expand",
                    {
                        "query_keywords": accumulated["query_keywords"],
                        "derived_keywords": accumulated["derived_keywords"],
                    },
                )
                emit("ontology_network", accumulated["network_trace"])
                step_summary = {
                    "tool": tool_name,
                    "purpose": step.get("purpose", ""),
                    "found_a": len(res["active_a_facts"]),
                    "superseded": len(res["superseded_a_facts"]),
                    "found_b": len(res["b_chunks"]),
                    "found_tables": len(res["a_tables"]),
                    "visited_nodes": accumulated["visited_nodes"],
                }

            elif tool_name == "APathFactTool":
                search_terms = accumulated["query_keywords"] + accumulated["derived_keywords"]
                res = fact_tool.run(
                    store=store,
                    terms=search_terms or None,
                    time_scopes=args.get("time_scopes"),
                    target_entities=args.get("target_entities"),
                    measure_types=args.get("measure_types"),
                    user_groups=user_groups,
                )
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
                step_summary = {
                    "tool": tool_name,
                    "purpose": step.get("purpose", ""),
                    "active_count": len(res["active_a_facts"]),
                    "superseded_count": len(res["superseded_a_facts"]),
                }

            elif tool_name == "BPathRagTool":
                q_str = args.get("query", effective_query)
                accumulated["executed_sigs"].add(f"BPathRagTool:{q_str}")
                res = rag_tool.run(
                    query=q_str,
                    index_db=index_db,
                    store=store,
                    limit=int(args.get("limit", 5)),
                    excluded_source_docs=all_excluded_docs,
                    user_groups=user_groups,
                )
                accumulated["b_chunks"] = _dedupe_by_key(
                    accumulated["b_chunks"] + res["b_chunks"], "chunk_id"
                )
                if res["linked_a_facts"]:
                    sup_ids = {s["node_id"] for s in accumulated["superseded_a_facts"]} | superseded_ids_all
                    new_active = [
                        f
                        for f in res["linked_a_facts"]
                        if f.get("node_id") not in sup_ids and not f.get("rollup_stale")
                    ]
                    accumulated["active_a_facts"] = _dedupe_by_key(
                        accumulated["active_a_facts"] + new_active, "node_id"
                    )
                step_summary = {
                    "tool": tool_name,
                    "purpose": step.get("purpose", ""),
                    "chunks_found": len(res["b_chunks"]),
                }

            elif tool_name == "TabularQueryTool":
                tbl_meta = args.get("table_meta", {})
                accumulated["executed_sigs"].add(f"TabularQueryTool:{tbl_meta.get('node_id', '')}")
                res = tabular_tool.run(
                    table_meta=tbl_meta,
                    context_terms=args.get("context_terms", []),
                    filters=args.get("filters"),
                    agg_op=str(args.get("agg_op") or "mean"),
                    user_groups=user_groups,
                    join_table_meta=args.get("join_table_meta"),
                    join_key=args.get("join_key"),
                )
                accumulated["tabular_results"].append(res)
                step_summary = {
                    "tool": tool_name,
                    "purpose": step.get("purpose", ""),
                    "table_name": res.get("table_name"),
                    "matched_rows": res.get("matched_rows", 0),
                    "agg_op": res.get("agg_op", "mean"),
                }

            elif tool_name == "FileInspectTool" and norm_dir is not None:
                fi_mode = str(args.get("mode", "grounded_read"))
                accumulated["executed_sigs"].add(f"FileInspectTool:{fi_mode}")
                fi_excluded = sorted(set(args.get("excluded_source_docs") or []) | set(all_excluded_docs))
                res = file_inspect_tool.run(
                    normalized_docs_dir=norm_dir,
                    query=args.get("query", effective_query),
                    mode=fi_mode,
                    allowed_source_docs=args.get("allowed_source_docs"),
                    excluded_source_docs=fi_excluded,
                    query_terms=args.get("query_terms"),
                    user_groups=user_groups,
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
                step_summary = {
                    "tool": tool_name,
                    "purpose": step.get("purpose", ""),
                    "mode": res["mode"],
                    "inspected_files": res["inspected_files"],
                    "hits_count": len(res["hits"]),
                }

            if step_summary is not None:
                step_summaries.append(step_summary)
                if trace_store is not None and trace_id:
                    safe_in = {
                        k: v
                        for k, v in args.items()
                        if k not in ("query_frame", "table_meta", "context_terms")
                    }
                    if "table_meta" in args and isinstance(args["table_meta"], dict):
                        safe_in["table_name"] = args["table_meta"].get("table_name")
                    trace_store.append_span(
                        trace_id,
                        "tool_call",
                        hop_index=hop_index,
                        tool_name=tool_name,
                        latency_ms=(time.perf_counter() - step_t0) * 1000.0,
                        input_data=safe_in,
                        output_data=step_summary,
                    )

        hop_record = {"hop": hop_index, "steps": step_summaries}
        hops_log.append(hop_record)
        emit("hop_result", hop_record)

        next_steps = planner.plan_next_hop(
            effective_query,
            hop_index,
            accumulated,
            max_hops=eff_max_hops,
            playbook_config=eff_playbook,
            llm_client=llm_client if cfg.use_llm else None,
            query_frame=query_frame,
            planner_policy=planner_policy,
        )
        if not next_steps:
            stop_reason = "sufficient_evidence"
            break
        current_steps = next_steps
        hop_index += 1
    else:
        stop_reason = bdg.stop_reason or "max_hops_reached"

    # Composite sub_queries Map-Reduce execution (up to 3 branches, no nested recursion)
    sub_queries_list = [str(sq).strip() for sq in (query_frame.get("sub_queries") or []) if str(sq).strip()]
    sub_query_count = 0
    if not _in_sub_query and not _in_probe and len(sub_queries_list) >= 2:
        branch_queries = sub_queries_list[:3]
        sub_query_count = len(branch_queries)
        for b_idx, sq in enumerate(branch_queries, start=1):
            sq_t0 = time.perf_counter()
            sub_res = run_agentic_workflow(
                sq,
                store,
                index_db,
                config=cfg,
                budget=Budget.from_config(cfg),
                playbook_config=playbook_config,
                playbook_text=playbook_text,
                llm_client=llm_client if cfg.use_llm else None,
                normalized_docs_dir=norm_dir,
                trace_store=None,
                harness_version=harness_version,
                harness_spec=harness_spec,
                _in_probe=True,
                _in_sub_query=True,
                user_groups=user_groups,
                session_context=session_context,
            )
            if sub_res.get("abstained"):
                continue
            accumulated["query_keywords"] = list(
                dict.fromkeys(accumulated["query_keywords"] + list(sub_res.get("query_keywords") or []))
            )
            accumulated["derived_keywords"] = list(
                dict.fromkeys(accumulated["derived_keywords"] + list(sub_res.get("derived_keywords") or []))
            )
            accumulated["active_a_facts"] = _dedupe_by_key(
                accumulated["active_a_facts"] + list(sub_res.get("active_a_facts") or []), "node_id"
            )
            accumulated["superseded_a_facts"] = _dedupe_by_key(
                accumulated["superseded_a_facts"] + list(sub_res.get("superseded_facts") or []), "node_id"
            )
            accumulated["active_clauses"] = _dedupe_by_key(
                accumulated["active_clauses"] + list(sub_res.get("active_clauses") or []), "node_id"
            )
            accumulated["b_chunks"] = _dedupe_by_key(
                accumulated["b_chunks"] + list(sub_res.get("b_chunks") or []), "chunk_id"
            )
            seen_tab_ids = {str(t.get("node_id") or t.get("table_name")) for t in accumulated["tabular_results"]}
            for tr in sub_res.get("tabular_results") or []:
                tid = str(tr.get("node_id") or tr.get("table_name"))
                if tid not in seen_tab_ids:
                    seen_tab_ids.add(tid)
                    accumulated["tabular_results"].append(tr)
            accumulated["file_inspect_results"].extend(
                fi for fi in (sub_res.get("file_inspect_results") or []) if fi.get("mode") != "fallback_grep"
            )
            seen_mc = {str(m.get("cluster_id")) for m in accumulated["matched_clusters"]}
            for mc in sub_res.get("matched_clusters") or []:
                mc_id = str(mc.get("cluster_id"))
                if mc_id not in seen_mc:
                    seen_mc.add(mc_id)
                    accumulated["matched_clusters"].append(mc)
            accumulated["candidate_decisions"].extend(sub_res.get("candidate_decisions") or [])
            if trace_store is not None and trace_id:
                trace_store.append_span(
                    trace_id,
                    "sub_query_branch",
                    hop_index=len(hops_log),
                    latency_ms=(time.perf_counter() - sq_t0) * 1000.0,
                    input_data={"branch": b_idx, "sub_query": sq},
                    output_data={
                        "found_a": len(sub_res.get("active_a_facts") or []),
                        "found_clauses": len(sub_res.get("active_clauses") or []),
                        "found_b": len(sub_res.get("b_chunks") or []),
                    },
                )
        emit("sub_queries_merged", {"sub_queries": branch_queries, "sub_query_count": sub_query_count})

    # Post-search abstention gate (runs strictly AFTER primary retrieval & bounded fallback_grep)
    ab_t0 = time.perf_counter()
    abstention = evaluate_abstention(query_frame, accumulated)
    if abstention["abstained"]:
        if trace_store is not None and trace_id:
            trace_store.append_span(
                trace_id,
                "abstention",
                hop_index=len(hops_log),
                latency_ms=(time.perf_counter() - ab_t0) * 1000.0,
                output_data=dict(abstention),
            )
        emit("abstention", dict(abstention))
        stop_reason = "no_matching_evidence"
        abstain_answer = (
            f"### 질의 분석 결과: {query}\n\n"
            f"> **답변 보류 (`no_matching_evidence`)**: {abstention['message']}\n\n"
            f"- **사유 코드**: `{abstention['reason']}`\n"
            + (
                f"- **미일치 제약**: {', '.join(f'`{c}`' for c in abstention['unmatched_constraints'])}\n"
                if abstention.get("unmatched_constraints")
                else ""
            )
        ).strip()
        fallback_results_ab = [r for r in accumulated["file_inspect_results"] if r.get("mode") == "fallback_grep"]
        if fallback_results_ab:
            if trace_store is not None and trace_id:
                trace_store.record_failure_signal(
                    trace_id,
                    "fallback_grep_triggered",
                    severity="warning",
                    detail={
                        "reason": accumulated.get("fallback_reason", "fallback_grep"),
                        "gap_tokens": list(accumulated.get("fallback_gap_tokens", [])),
                    },
                )
            emit(
                "kg_coverage_gap",
                {
                    "query": query,
                    "reason": accumulated.get("fallback_reason", "fallback_grep"),
                    "gap_tokens": list(accumulated.get("fallback_gap_tokens", [])),
                    "hits": sum(len(r.get("hits", [])) for r in fallback_results_ab),
                },
            )
        total_latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        pii_masked_count = 0
        persisted_query = query
        if mask_pii_output:
            abstain_answer, c_ans = _mask_pii_text(abstain_answer)
            persisted_query, c_q = _mask_pii_text(query)
            pii_masked_count = c_ans + c_q
        llm_calls_cnt = int(getattr(bdg, "llm_calls", 0))
        p_tok, c_tok, cost_usd = _estimate_token_cost(llm_calls_cnt, query, abstain_answer, getattr(cfg, "llm_model", ""))
        scorecard_ab = {
            "summary": {
                "quality_pass": False,
                "abstained": True,
                "abstention_reason": abstention["reason"],
                "primary_coverage_pass": False,
                "fallback_used": bool(fallback_results_ab),
                "fallback_gap_tokens": list(accumulated.get("fallback_gap_tokens", [])),
                "fidelity_pass": True,
                "required_total": max(1, len(query_frame.get("target_metrics") or accumulated["query_keywords"])),
                "required_confirmed": 0,
                "required_rate": 0.0,
                "anchor_rate": 0.0,
                "phase_pass": False,
                "consistency_pass": True,
                "cell_rate": 0.0,
                "period_errors": 0,
                "hop_count": len(hops_log),
                "superseded_filtered": len(accumulated["superseded_a_facts"]),
                "visited_nodes": accumulated["visited_nodes"],
                "matched_cluster_count": len(accumulated["matched_clusters"]),
                "prompt_tokens": p_tok,
                "completion_tokens": c_tok,
                "cost_usd": cost_usd,
                "pii_masked_count": pii_masked_count,
            },
            "rows": [],
            "stop_reason": stop_reason,
        }
        if trace_store is not None and trace_id:
            trace_store.finish_query_trace(
                trace_id,
                final_answer=abstain_answer,
                abstained=True,
                stop_reason=stop_reason,
                total_latency_ms=total_latency_ms,
                llm_calls=llm_calls_cnt,
                prompt_tokens=p_tok,
                completion_tokens=c_tok,
                cost_usd=cost_usd,
                pii_masked_count=pii_masked_count,
                scorecard=scorecard_ab,
                query_frame=query_frame,
                raw_query_override=persisted_query if mask_pii_output else None,
            )
        return {
            "final_answer": abstain_answer,
            "scorecard": scorecard_ab,
            "checks": scorecard_ab["summary"],
            "warnings": [abstention["message"]],
            "stop_reason": stop_reason,
            "abstained": True,
            "abstention": abstention,
            "hops": hops_log,
            "query_frame": query_frame,
            "query_keywords": accumulated["query_keywords"],
            "derived_keywords": accumulated["derived_keywords"],
            "matched_clusters": accumulated["matched_clusters"],
            "candidate_decisions": accumulated["candidate_decisions"],
            "network_trace": accumulated["network_trace"],
            "active_a_facts": accumulated["active_a_facts"],
            "active_clauses": accumulated["active_clauses"],
            "b_chunks": accumulated["b_chunks"],
            "superseded_facts": accumulated["superseded_a_facts"],
            "derived_metrics": [],
            "tabular_results": accumulated["tabular_results"],
            "file_inspect_results": accumulated["file_inspect_results"],
            "data_caveats": accumulated["data_caveats"],
            "fidelity_report": {"fidelity_pass": True, "superseded_leaks": [], "unverified_numbers": []},
            "trace_id": trace_id,
            "total_latency_ms": total_latency_ms,
            "sub_query_count": sub_query_count,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "cost_usd": cost_usd,
            "pii_masked_count": pii_masked_count,
        }

    # Cross-check & deterministic derivations (NO LLM)
    cc_t0 = time.perf_counter()
    cc_time_scopes = query_frame.get("time_scopes") if query_frame.get("is_simple_fact_lookup") else None
    cross_result = crosscheck_tool.run(
        active_a_facts=accumulated["active_a_facts"],
        superseded_a_facts=accumulated["superseded_a_facts"],
        b_chunks=accumulated["b_chunks"],
        tabular_results=accumulated["tabular_results"],
        time_scopes=cc_time_scopes,
    )
    if trace_store is not None and trace_id:
        trace_store.append_span(
            trace_id,
            "cross_check",
            hop_index=len(hops_log),
            tool_name="CrossCheckTool",
            status="ok" if cross_result["cross_check_pass"] else "warning",
            latency_ms=(time.perf_counter() - cc_t0) * 1000.0,
            input_data={"time_scopes": cc_time_scopes or []},
            output_data={
                "cross_check_pass": cross_result["cross_check_pass"],
                "period_errors": cross_result.get("period_errors", 0),
                "superseded_b_leaks": len(cross_result.get("superseded_b_leaks", [])),
                "conflicting_active_facts": len(cross_result.get("conflicting_active_facts", [])),
            },
        )
    emit("cross_check", cross_result)

    # Synthesize final answer with locked Markdown tables + fidelity verification
    syn_t0 = time.perf_counter()
    final_answer, fidelity_report = synthesize_answer(
        query,
        accumulated,
        cross_result,
        config=cfg,
        llm_client=llm_client if cfg.use_llm else None,
        playbook_text=playbook_text,
        synthesis_prompts=synthesis_prompts,
        synthesizer_policy=synthesizer_policy,
    )
    if trace_store is not None and trace_id:
        trace_store.append_span(
            trace_id,
            "synthesize",
            hop_index=len(hops_log),
            latency_ms=(time.perf_counter() - syn_t0) * 1000.0,
            output_data={"answer_len": len(final_answer)},
        )
        trace_store.append_span(
            trace_id,
            "verify",
            hop_index=len(hops_log),
            status="ok" if fidelity_report.get("fidelity_pass", True) else "error",
            latency_ms=0.0,
            output_data=dict(fidelity_report),
        )
    warnings = list(cross_result["warnings"])
    if fidelity_report.get("superseded_leaks"):
        warnings.append(f"LLM 응답에서 배제 수치 누출 감지 후 결정론적 폴백: {fidelity_report['superseded_leaks']}")
    if fidelity_report.get("unverified_numbers"):
        warnings.append(f"LLM 응답에서 미검증 수치 감지 후 결정론적 폴백: {fidelity_report['unverified_numbers']}")

    n_active = len(accumulated["active_a_facts"])
    n_anchored = sum(1 for f in accumulated["active_a_facts"] if f.get("source_doc"))
    n_clauses = len(accumulated["active_clauses"])
    n_b = len(accumulated["b_chunks"])
    n_tab = len(accumulated["tabular_results"])
    n_file_hits = sum(len(r.get("hits", [])) for r in accumulated["file_inspect_results"])
    fallback_results = [r for r in accumulated["file_inspect_results"] if r.get("mode") == "fallback_grep"]
    fallback_used = bool(fallback_results)
    fallback_gap_tokens = list(accumulated.get("fallback_gap_tokens", []))
    primary_coverage_pass = bool(n_active > 0 or n_clauses > 0 or n_b > 0 or n_tab > 0)

    if fallback_used:
        if trace_store is not None and trace_id:
            trace_store.record_failure_signal(
                trace_id,
                "fallback_grep_triggered",
                severity="warning",
                detail={
                    "reason": accumulated.get("fallback_reason", "fallback_grep"),
                    "gap_tokens": fallback_gap_tokens,
                    "hits": sum(len(r.get("hits", [])) for r in fallback_results),
                },
            )
        emit(
            "kg_coverage_gap",
            {
                "query": query,
                "reason": accumulated.get("fallback_reason", "fallback_grep"),
                "gap_tokens": fallback_gap_tokens,
                "hits": sum(len(r.get("hits", [])) for r in fallback_results),
            },
        )

    if trace_store is not None and trace_id:
        if not fidelity_report.get("fidelity_pass", True):
            trace_store.record_failure_signal(
                trace_id,
                "numeric_verify_fail",
                severity="error",
                detail=dict(fidelity_report),
            )
        if fidelity_report.get("superseded_leaks") or cross_result.get("superseded_b_leaks"):
            trace_store.record_failure_signal(
                trace_id,
                "superseded_leak",
                severity="error",
                detail={
                    "fidelity_leaks": fidelity_report.get("superseded_leaks", []),
                    "b_leaks": cross_result.get("superseded_b_leaks", []),
                },
            )

    # Real measured required target confirmation (no longer hardcoded)
    required_targets = list(query_frame.get("target_metrics") or accumulated["query_keywords"])
    evidence_blob_parts = [
        f"{f.get('key', '')} {f.get('canonical_key', '')} {f.get('metric_concept', '')} {f.get('exp', '')}"
        for f in accumulated["active_a_facts"]
    ]
    evidence_blob_parts.extend(
        f"{cl.get('clause_title', '')} {cl.get('obligation_text', '')} {cl.get('exception_text', '')} {cl.get('deadline_or_threshold', '')}"
        for cl in accumulated["active_clauses"]
    )
    evidence_blob_parts.extend(str(c.get("text", "")) for c in accumulated["b_chunks"])
    for tr in accumulated["tabular_results"]:
        evidence_blob_parts.append(
            f"{tr.get('table_name', '')} {tr.get('applied_filter', '')} {tr.get('groups', '')}"
        )
    for fi in accumulated["file_inspect_results"]:
        evidence_blob_parts.extend(str(h.get("excerpt", "")) for h in fi.get("hits", []))
    evidence_blob_low = " ".join(evidence_blob_parts).lower()
    evidence_blob_nospace = evidence_blob_low.replace(" ", "")

    required_confirmed = 0
    if required_targets:
        for tgt in required_targets:
            t_low = str(tgt).strip().lower()
            if not t_low:
                continue
            if t_low in evidence_blob_low or t_low.replace(" ", "") in evidence_blob_nospace:
                required_confirmed += 1
            else:
                # Token overlap fallback for compound concepts
                t_toks = [tok for tok in t_low.split() if len(tok) >= 2]
                if t_toks and any(tok in evidence_blob_low for tok in t_toks):
                    required_confirmed += 1
    required_total = max(1, len(required_targets))
    required_rate = round(required_confirmed / required_total, 3) if required_targets else (1.0 if (n_active + n_clauses + n_b + n_tab + n_file_hits) > 0 else 0.0)

    anchor_rate = round(n_anchored / n_active, 3) if n_active else (1.0 if (n_clauses or n_b or n_file_hits or n_tab) else 0.0)
    has_evidence = (n_active + n_clauses + n_b + n_tab + n_file_hits) > 0
    period_errors = int(cross_result.get("period_errors", 0))
    fidelity_pass = bool(fidelity_report.get("fidelity_pass", True))
    phase_pass = bool(has_evidence and cross_result["cross_check_pass"] and fidelity_pass)
    total_latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    pii_masked_count = 0
    persisted_query = query
    if mask_pii_output:
        final_answer, c_ans = _mask_pii_text(final_answer)
        persisted_query, c_q = _mask_pii_text(query)
        pii_masked_count = c_ans + c_q
    llm_calls_cnt = int(getattr(bdg, "llm_calls", 0))
    p_tok, c_tok, cost_usd = _estimate_token_cost(llm_calls_cnt, query, final_answer, getattr(cfg, "llm_model", ""))

    scorecard = {
        "summary": {
            "quality_pass": bool(has_evidence and cross_result["cross_check_pass"] and fidelity_pass),
            "abstained": False,
            "abstention_reason": "",
            "primary_coverage_pass": primary_coverage_pass,
            "fallback_used": fallback_used,
            "fallback_gap_tokens": fallback_gap_tokens,
            "fidelity_pass": fidelity_pass,
            "required_total": required_total,
            "required_confirmed": required_confirmed,
            "required_rate": required_rate,
            "anchor_rate": anchor_rate,
            "phase_pass": phase_pass,
            "consistency_pass": cross_result["cross_check_pass"],
            "cell_rate": anchor_rate,
            "period_errors": period_errors,
            "hop_count": len(hops_log),
            "superseded_filtered": len(accumulated["superseded_a_facts"]),
            "visited_nodes": accumulated["visited_nodes"],
            "matched_cluster_count": len(accumulated["matched_clusters"]),
            "sub_query_count": sub_query_count,
            "active_clause_count": n_clauses,
            "total_latency_ms": total_latency_ms,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "cost_usd": cost_usd,
            "pii_masked_count": pii_masked_count,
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

    if trace_store is not None and trace_id:
        trace_store.finish_query_trace(
            trace_id,
            final_answer=final_answer,
            abstained=False,
            stop_reason=stop_reason,
            total_latency_ms=total_latency_ms,
            llm_calls=llm_calls_cnt,
            prompt_tokens=p_tok,
            completion_tokens=c_tok,
            cost_usd=cost_usd,
            pii_masked_count=pii_masked_count,
            scorecard=scorecard,
            query_frame=query_frame,
            raw_query_override=persisted_query if mask_pii_output else None,
        )

    base_result: dict[str, Any] = {
        "final_answer": final_answer,
        "scorecard": scorecard,
        "checks": scorecard["summary"],
        "warnings": warnings,
        "stop_reason": stop_reason,
        "abstained": False,
        "abstention": abstention,
        "hops": hops_log,
        "query_frame": query_frame,
        "query_keywords": accumulated["query_keywords"],
        "derived_keywords": accumulated["derived_keywords"],
        "matched_clusters": accumulated["matched_clusters"],
        "candidate_decisions": accumulated["candidate_decisions"],
        "network_trace": accumulated["network_trace"],
        "active_a_facts": accumulated["active_a_facts"],
        "active_clauses": accumulated["active_clauses"],
        "b_chunks": accumulated["b_chunks"],
        "superseded_facts": accumulated["superseded_a_facts"],
        "derived_metrics": cross_result["derived_metrics"],
        "tabular_results": accumulated["tabular_results"],
        "file_inspect_results": accumulated["file_inspect_results"],
        "data_caveats": accumulated["data_caveats"],
        "fidelity_report": fidelity_report,
        "trace_id": trace_id,
        "total_latency_ms": total_latency_ms,
        "sub_query_count": sub_query_count,
        "prompt_tokens": p_tok,
        "completion_tokens": c_tok,
        "cost_usd": cost_usd,
        "pii_masked_count": pii_masked_count,
    }

    enable_tr = bool(planner_policy.get("enable_task_recursion", True))
    max_tr = int(planner_policy.get("max_task_recursion", MAX_TASK_RECURSION) or MAX_TASK_RECURSION)
    if not _in_probe and enable_tr and needs_task_recursion(base_result):
        def _run_probe(strategy: dict[str, Any]) -> dict[str, Any]:
            ov = strategy.get("overrides") or {}
            probe_cfg = Config(**{**cfg.__dict__, "use_llm": bool(ov.get("use_llm", cfg.use_llm))})
            probe_spec = dict(harness_spec or {})
            probe_pp = dict(planner_policy)
            for pk in ("max_hops", "multihop_top_k_nodes", "relax_simple", "force_deep_read", "enable_fallback_grep"):
                if pk in ov:
                    probe_pp[pk] = ov[pk]
            probe_spec["planner_policy"] = probe_pp
            return run_agentic_workflow(
                query,
                store,
                index_db,
                config=probe_cfg,
                budget=Budget.from_config(probe_cfg),
                playbook_config=playbook_config,
                playbook_text=playbook_text,
                llm_client=llm_client if probe_cfg.use_llm else None,
                normalized_docs_dir=norm_dir,
                trace_store=None,
                harness_version=harness_version,
                harness_spec=probe_spec,
                _in_probe=True,
                mask_pii_output=mask_pii_output,
                user_groups=user_groups,
                session_context=session_context,
            )

        base_result = run_task_level_recursion(
            query,
            base_result,
            run_probe_fn=_run_probe,
            max_rounds=max_tr,
            trace_store=trace_store,
            trace_id=trace_id,
        )
        final_calls = int(getattr(bdg, "llm_calls", 0))
        final_pt, final_ct, final_cost = _estimate_token_cost(
            final_calls, query, str(base_result.get("final_answer", "")), getattr(cfg, "llm_model", "")
        )
        base_result["prompt_tokens"] = final_pt
        base_result["completion_tokens"] = final_ct
        base_result["cost_usd"] = final_cost
        base_result["pii_masked_count"] = int(base_result.get("pii_masked_count", pii_masked_count) or 0)
        if trace_store is not None and trace_id:
            trace_store.finish_query_trace(
                trace_id,
                final_answer=base_result["final_answer"],
                abstained=bool(base_result.get("abstained", False)),
                stop_reason=base_result["stop_reason"],
                total_latency_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                llm_calls=final_calls,
                prompt_tokens=final_pt,
                completion_tokens=final_ct,
                cost_usd=final_cost,
                pii_masked_count=base_result["pii_masked_count"],
                scorecard=base_result["scorecard"],
                query_frame=query_frame,
                raw_query_override=persisted_query if mask_pii_output else None,
            )

    return base_result
