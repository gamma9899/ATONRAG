"""Tier 1 Online Task-Level Recursion: Propose–Probe–Compose (P3-W1).

Runs strictly read-only bounded probes (MAX_TASK_RECURSION = 2) when the base
execution fails verifier checks (fidelity, cross-check, or primary coverage).
NEVER overrides legitimate abstentions.

INVARIANT: Zero tenant-specific strings anywhere in this module.
"""

from __future__ import annotations

from typing import Any, Callable

MAX_TASK_RECURSION = 2


def needs_task_recursion(result: dict[str, Any]) -> bool:
    """Return True if a non-abstained execution failed quality/fidelity/coverage checks."""
    if bool(result.get("abstained", False)):
        return False
    summary = (result.get("scorecard") or {}).get("summary") or {}
    fidelity = result.get("fidelity_report") or {}
    if not bool(fidelity.get("fidelity_pass", True)):
        return True
    if not bool(summary.get("quality_pass", True)):
        return True
    if not bool(summary.get("primary_coverage_pass", True)) and float(summary.get("required_rate", 1.0) or 0.0) < 0.5:
        return True
    return False


def propose_contrastive_strategies(
    query: str,
    query_frame: dict[str, Any] | None,
    base_result: dict[str, Any],
) -> list[dict[str, Any]]:
    """Propose up to 3 contrastive read-only recovery strategies based on failure mode."""
    qf = query_frame or {}
    summary = (base_result.get("scorecard") or {}).get("summary") or {}
    fidelity = base_result.get("fidelity_report") or {}
    strategies: list[dict[str, Any]] = []

    if not bool(fidelity.get("fidelity_pass", True)):
        strategies.append(
            {
                "name": "strict_deterministic_verify",
                "description": "Disable live LLM synthesis and enforce deterministic code-rendered Markdown.",
                "overrides": {"use_llm": False},
            }
        )

    if int(summary.get("period_errors", 0) or 0) > 0 or qf.get("is_simple_fact_lookup"):
        strategies.append(
            {
                "name": "widen_graph_recall",
                "description": "Expand graph traversal budget and relax single-fact lookup shortcut.",
                "overrides": {"max_hops": 3, "multihop_top_k_nodes": 60, "relax_simple": True},
            }
        )
    else:
        strategies.append(
            {
                "name": "widen_graph_recall",
                "description": "Widen weighted graph top_k_nodes for higher multi-hop evidence recall.",
                "overrides": {"max_hops": 3, "multihop_top_k_nodes": 60},
            }
        )

    strategies.append(
        {
            "name": "deep_grounded_inspect",
            "description": "Force deep grounded/fallback file inspection alongside expanded narrative recall.",
            "overrides": {"force_deep_read": True, "enable_fallback_grep": True},
        }
    )
    return strategies[:3]


def score_probe_candidate(result: dict[str, Any]) -> tuple[Any, ...]:
    """Deterministic lexicographic score ranking candidate answers (higher is better)."""
    summary = (result.get("scorecard") or {}).get("summary") or {}
    fidelity = result.get("fidelity_report") or {}
    evidence_count = (
        len(result.get("active_a_facts") or [])
        + len(result.get("b_chunks") or [])
        + len(result.get("tabular_results") or [])
        + sum(len(fi.get("hits") or []) for fi in (result.get("file_inspect_results") or []))
    )
    return (
        int(bool(fidelity.get("fidelity_pass", True))),
        int(bool(summary.get("consistency_pass", False))),
        int(bool(summary.get("quality_pass", False))),
        int(bool(summary.get("primary_coverage_pass", False))),
        round(float(summary.get("required_rate", 0.0) or 0.0), 3),
        round(float(summary.get("anchor_rate", 0.0) or 0.0), 3),
        -len(fidelity.get("superseded_leaks") or []),
        -int(summary.get("period_errors", 0) or 0),
        evidence_count,
    )


def run_task_level_recursion(
    query: str,
    base_result: dict[str, Any],
    *,
    run_probe_fn: Callable[[dict[str, Any]], dict[str, Any]],
    max_rounds: int = MAX_TASK_RECURSION,
    trace_store: Any = None,
    trace_id: str = "",
) -> dict[str, Any]:
    """Execute bounded Propose–Probe–Compose recovery and pick the highest-scoring candidate."""
    if not needs_task_recursion(base_result):
        return base_result

    cap = max(0, min(int(max_rounds), MAX_TASK_RECURSION))
    if cap == 0:
        return base_result

    strategies = propose_contrastive_strategies(query, base_result.get("query_frame"), base_result)[:cap]
    best_result = base_result
    best_strategy = "base"
    best_score = score_probe_candidate(base_result)
    base_score = best_score
    candidates_log: list[dict[str, Any]] = [
        {"strategy": "base", "score": list(base_score)}
    ]

    for strat in strategies:
        try:
            probe_res = run_probe_fn(strat)
        except Exception as exc:
            candidates_log.append({"strategy": strat["name"], "error": str(exc)})
            continue
        # Never let a probe turn a real query into an unjustified abstention unless base also had 0 evidence
        if bool(probe_res.get("abstained", False)):
            candidates_log.append({"strategy": strat["name"], "skipped": "abstained"})
            continue
        p_score = score_probe_candidate(probe_res)
        candidates_log.append({"strategy": strat["name"], "score": list(p_score)})
        if p_score > best_score:
            best_score = p_score
            best_result = probe_res
            best_strategy = strat["name"]

    improved = best_score > base_score
    meta = {
        "triggered": True,
        "rounds_run": len(strategies),
        "selected_strategy": best_strategy,
        "improved": improved,
        "candidates": candidates_log,
    }
    if trace_store is not None and trace_id:
        trace_store.append_span(
            trace_id,
            "task_recursion",
            hop_index=len(base_result.get("hops") or []),
            status="ok" if improved else "warning",
            input_data={"query": query, "max_rounds": cap},
            output_data=meta,
        )

    out = dict(best_result)
    out["task_recursion"] = meta
    if base_result.get("trace_id"):
        out["trace_id"] = base_result["trace_id"]
    return out
