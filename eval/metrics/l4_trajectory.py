"""Layer 4 Evaluation — Agentic Trajectory & Tool Efficiency (P2-W2)."""

from __future__ import annotations

from typing import Any


def _set_f1(expected: set[str], predicted: set[str]) -> float | None:
    if not expected:
        return None
    if not predicted:
        return 0.0
    tp = len(expected & predicted)
    if tp == 0:
        return 0.0
    precision = tp / len(predicted)
    recall = tp / len(expected)
    return round(2.0 * precision * recall / (precision + recall), 4)


def evaluate_l4_trajectory(case: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    """Evaluate tool selection F1, argument alignment, hop efficiency, re-hop precision, and latency."""
    hops = result.get("hops") or []
    invoked_tools: set[str] = set()
    if not bool(result.get("abstained", False)):
        invoked_tools.add("CrossCheckTool")
    productive_rehops = 0
    total_rehops = 0

    for hop in hops:
        hop_num = int(hop.get("hop", 0) or 0)
        steps = hop.get("steps") or []
        hop_added_evidence = False
        for step in steps:
            t_name = str(step.get("tool", "") or "")
            if t_name:
                invoked_tools.add(t_name)
            added = (
                int(step.get("found_a", 0) or 0)
                + int(step.get("found_b", 0) or 0)
                + int(step.get("active_count", 0) or 0)
                + int(step.get("chunks_found", 0) or 0)
                + int(step.get("matched_rows", 0) or 0)
                + int(step.get("hits_count", 0) or 0)
            )
            if added > 0:
                hop_added_evidence = True
        if hop_num >= 2:
            total_rehops += 1
            if hop_added_evidence:
                productive_rehops += 1

    exp_tools = {str(t).strip() for t in (case.get("expected_tools") or []) if str(t).strip()}
    tool_selection_f1 = _set_f1(exp_tools, invoked_tools)

    summary = (result.get("scorecard") or {}).get("summary") or {}
    period_errors = int(summary.get("period_errors", 0) or 0)
    tabular_results = result.get("tabular_results") or []
    tabular_ok = all(int(tr.get("matched_rows", 0) or 0) > 0 for tr in tabular_results) if tabular_results else True
    tool_arg_acc = 1.0 if (period_errors == 0 and tabular_ok) else 0.0

    hop_count = len(hops)
    max_expected_hops = int(case.get("max_expected_hops", 3) or 3)
    if hop_count <= max_expected_hops:
        hop_efficiency = 1.0
    else:
        hop_efficiency = round(max_expected_hops / max(1, hop_count), 4)

    rehop_precision = round(productive_rehops / total_rehops, 4) if total_rehops > 0 else 1.0
    latency_ms = round(float(result.get("total_latency_ms", summary.get("total_latency_ms", 0.0)) or 0.0), 2)

    return {
        "tool_selection_f1": tool_selection_f1,
        "tool_arg_acc": tool_arg_acc,
        "hop_efficiency": hop_efficiency,
        "rehop_precision": rehop_precision,
        "latency_ms": latency_ms,
        "hop_count": hop_count,
        "invoked_tools": sorted(invoked_tools),
    }
