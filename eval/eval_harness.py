"""5-Layer ATON-Eval Harness & 3-Way Split Gate Runner (P2-W2).

Runs L1 (Ingest/KG) through L5 (Deterministic Verifier + RAGAS 4 Axes) across
`dev_replay`, immutable `held_out_regression`, and `adversarial_negative` splits.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from doc_insight_agent.agentic.executor import run_agentic_workflow  # noqa: E402
from doc_insight_agent.config import Budget, Config  # noqa: E402

from eval.metrics import (  # noqa: E402
    evaluate_l1_ingest,
    evaluate_l2_matching,
    evaluate_l3_retrieval,
    evaluate_l4_trajectory,
    evaluate_l5_answer,
)

P2_GATES = {
    "superseded_contamination_rate_eq": 0.0,
    "forbidden_leak_rate_eq": 0.0,
    "numeric_exactness_gte": 0.95,
    "abstention_f1_gte": 0.90,
    "primary_hit_rate_gte": 0.85,
    "tool_selection_f1_gte": 0.80,
}


def load_eval_suite(
    path: str | Path,
    *,
    splits: list[str] | None = None,
    exclude_held_out: bool = False,
) -> dict[str, Any]:
    """Load an evaluation suite JSON with optional split filtering & held-out exclusion."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    cases = list(raw.get("cases") or [])
    if splits:
        allowed = set(splits)
        cases = [c for c in cases if c.get("split") in allowed]
    if exclude_held_out:
        cases = [c for c in cases if not bool(c.get("immutable_held_out", False))]
    out = dict(raw)
    out["cases"] = cases
    return out


def _mean_non_null(vals: list[float | None]) -> float | None:
    valid = [float(v) for v in vals if v is not None]
    return round(sum(valid) / len(valid), 4) if valid else None


def _compute_abstention_f1(case_rows: list[dict[str, Any]]) -> float:
    tp = sum(1 for r in case_rows if r["l5"]["abstention_expected"] and r["l5"]["abstention_predicted"])
    fp = sum(1 for r in case_rows if not r["l5"]["abstention_expected"] and r["l5"]["abstention_predicted"])
    fn = sum(1 for r in case_rows if r["l5"]["abstention_expected"] and not r["l5"]["abstention_predicted"])
    if tp == 0 and fp == 0 and fn == 0:
        return 1.0
    if tp == 0:
        return 0.0
    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    return round(2.0 * precision * recall / (precision + recall), 4)


def _aggregate_rows(case_rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not case_rows:
        return {}
    series: dict[str, list[float | None]] = {
        "intent_f1": [r["l2"]["intent_f1"] for r in case_rows],
        "time_scope_acc": [r["l2"]["time_scope_acc"] for r in case_rows],
        "entity_acc": [r["l2"]["entity_acc"] for r in case_rows],
        "cluster_recall_at_k": [r["l2"]["cluster_recall_at_k"] for r in case_rows],
        "derived_kw_precision": [r["l2"]["derived_kw_precision"] for r in case_rows],
        "gold_node_recall_at_k": [r["l3"]["gold_node_recall_at_k"] for r in case_rows],
        "gold_chunk_recall_at_k": [r["l3"]["gold_chunk_recall_at_k"] for r in case_rows],
        "mrr": [r["l3"]["mrr"] for r in case_rows],
        "superseded_contamination_rate": [r["l3"]["superseded_contamination_rate"] for r in case_rows],
        "primary_hit_rate": [r["l3"]["primary_hit_rate"] for r in case_rows],
        "fallback_dependence_rate": [r["l3"]["fallback_dependence_rate"] for r in case_rows],
        "tool_selection_f1": [r["l4"]["tool_selection_f1"] for r in case_rows],
        "tool_arg_acc": [r["l4"]["tool_arg_acc"] for r in case_rows],
        "hop_efficiency": [r["l4"]["hop_efficiency"] for r in case_rows],
        "rehop_precision": [r["l4"]["rehop_precision"] for r in case_rows],
        "latency_ms": [r["l4"]["latency_ms"] for r in case_rows],
        "numeric_exactness": [r["l5"]["numeric_exactness"] for r in case_rows],
        "citation_grounding_rate": [r["l5"]["citation_grounding_rate"] for r in case_rows],
        "forbidden_leak_rate": [r["l5"]["forbidden_leak_rate"] for r in case_rows],
        "faithfulness": [r["l5"]["faithfulness"] for r in case_rows],
        "answer_relevancy": [r["l5"]["answer_relevancy"] for r in case_rows],
        "context_precision": [r["l5"]["context_precision"] for r in case_rows],
        "context_recall": [r["l5"]["context_recall"] for r in case_rows],
    }
    out: dict[str, Any] = {"count": len(case_rows)}
    measured_counts: dict[str, int] = {}
    for k, vals in series.items():
        out[k] = _mean_non_null(vals)
        measured_counts[k] = sum(1 for v in vals if v is not None)
    out["abstention_f1"] = _compute_abstention_f1(case_rows)
    measured_counts["abstention_f1"] = len(case_rows)
    out["measured_counts"] = measured_counts
    return out


def run_eval_suite(
    suite_or_path: dict[str, Any] | str | Path,
    store: Any,
    index_db: Any,
    *,
    normalized_docs_dir: str | Path | None = None,
    playbook_config: dict[str, Any] | None = None,
    ingest_audit: dict[str, Any] | None = None,
    trace_store: Any = None,
    agent_id: str = "neovolt",
    harness_version: str = "H0",
    harness_spec: dict[str, Any] | None = None,
    llm_client: Any = None,
    use_ragas: bool = False,
    splits: list[str] | None = None,
    config: Config | None = None,
    ingest_run_id: str = "",
) -> dict[str, Any]:
    """Execute 5-layer ATON-Eval across a suite and check all P2 quantitative gates."""
    if isinstance(suite_or_path, (str, Path)):
        suite = load_eval_suite(suite_or_path, splits=splits)
    else:
        suite = dict(suite_or_path)
        if splits:
            allowed = set(splits)
            suite["cases"] = [c for c in (suite.get("cases") or []) if c.get("split") in allowed]

    cfg = config or Config(use_llm=False, engine_mode="v2")
    l1 = evaluate_l1_ingest(ingest_audit) if ingest_audit is not None else {}

    case_rows: list[dict[str, Any]] = []
    for case in suite.get("cases") or []:
        bdg = Budget.from_config(cfg)
        extra_kwargs: dict[str, Any] = {}
        if harness_spec is not None:
            extra_kwargs["harness_spec"] = harness_spec
        try:
            res = run_agentic_workflow(
                str(case["query"]),
                store,
                index_db,
                config=cfg,
                budget=bdg,
                playbook_config=playbook_config,
                llm_client=llm_client if cfg.use_llm else None,
                normalized_docs_dir=normalized_docs_dir,
                trace_store=trace_store,
                agent_id=agent_id,
                ingest_run_id=ingest_run_id,
                harness_version=harness_version,
                **extra_kwargs,
            )
        except TypeError:
            # Backward compatibility before P3 harness_spec param is added
            res = run_agentic_workflow(
                str(case["query"]),
                store,
                index_db,
                config=cfg,
                budget=bdg,
                playbook_config=playbook_config,
                llm_client=llm_client if cfg.use_llm else None,
                normalized_docs_dir=normalized_docs_dir,
                trace_store=trace_store,
                agent_id=agent_id,
                ingest_run_id=ingest_run_id,
                harness_version=harness_version,
            )

        l2 = evaluate_l2_matching(case, res)
        l3 = evaluate_l3_retrieval(case, res)
        l4 = evaluate_l4_trajectory(case, res)
        l5 = evaluate_l5_answer(case, res, llm_client=llm_client, use_ragas=use_ragas)

        case_passed = (
            l3["superseded_contamination_rate"] == 0.0
            and l5["forbidden_leak_rate"] == 0.0
            and l5["abstention_correct"]
            and l5["numeric_exactness"] >= 0.99
        )
        scores_bundle = {"l2": l2, "l3": l3, "l4": l4, "l5": l5, "case_passed": case_passed}
        trace_id = str(res.get("trace_id", "") or "")
        if trace_store is not None and trace_id:
            trace_store.update_eval_scores(trace_id, scores_bundle)
            if not l5["abstention_correct"]:
                trace_store.record_failure_signal(
                    trace_id,
                    "abstain_mismatch",
                    severity="error",
                    detail={"case_id": case.get("id"), "expected": l5["abstention_expected"], "predicted": l5["abstention_predicted"]},
                )
            elif not case_passed:
                trace_store.record_failure_signal(
                    trace_id,
                    "low_eval_score",
                    severity="warning",
                    detail={"case_id": case.get("id"), "numeric_exactness": l5["numeric_exactness"], "leaks": l5["forbidden_leaks"]},
                )

        case_rows.append(
            {
                "id": case.get("id"),
                "split": case.get("split", "default"),
                "query": case.get("query"),
                "trace_id": trace_id,
                "case_passed": case_passed,
                "abstained": bool(res.get("abstained", False)),
                "l2": l2,
                "l3": l3,
                "l4": l4,
                "l5": l5,
            }
        )

    summary = _aggregate_rows(case_rows)
    by_split: dict[str, dict[str, Any]] = {}
    for sp_name in sorted({r["split"] for r in case_rows}):
        by_split[sp_name] = _aggregate_rows([r for r in case_rows if r["split"] == sp_name])

    ts_f1 = summary.get("tool_selection_f1")
    gates = {
        "superseded_contamination_rate": {
            "actual": summary.get("superseded_contamination_rate", 0.0),
            "target": "== 0.0",
            "pass": (summary.get("superseded_contamination_rate") or 0.0) == 0.0,
        },
        "forbidden_leak_rate": {
            "actual": summary.get("forbidden_leak_rate", 0.0),
            "target": "== 0.0",
            "pass": (summary.get("forbidden_leak_rate") or 0.0) == 0.0,
        },
        "numeric_exactness": {
            "actual": summary.get("numeric_exactness", 0.0),
            "target": ">= 0.95",
            "pass": (summary.get("numeric_exactness") or 0.0) >= 0.95,
        },
        "abstention_f1": {
            "actual": summary.get("abstention_f1", 0.0),
            "target": ">= 0.90",
            "pass": (summary.get("abstention_f1") or 0.0) >= 0.90,
        },
        "primary_hit_rate": {
            "actual": summary.get("primary_hit_rate", 0.0),
            "target": ">= 0.85",
            "pass": (summary.get("primary_hit_rate") or 0.0) >= 0.85,
        },
        "tool_selection_f1": {
            "actual": ts_f1,
            "target": ">= 0.80",
            "pass": (ts_f1 is None) or (ts_f1 >= 0.80),
        },
    }
    gates_pass = all(g["pass"] for g in gates.values())

    return {
        "suite_id": suite.get("suite_id", "custom"),
        "harness_version": harness_version,
        "total_cases": len(case_rows),
        "l1_ingest": l1,
        "summary": summary,
        "by_split": by_split,
        "gates": gates,
        "gates_pass": gates_pass,
        "cases": case_rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 5-layer ATON-Eval harness.")
    parser.add_argument("--suite", default="eval/benchmarks/neovolt_eval_suite.json")
    parser.add_argument("--agent-id", default="neovolt")
    parser.add_argument("--split", action="append", default=None, help="Filter to specific split(s)")
    parser.add_argument("--cache-root", default=".cache/v2")
    parser.add_argument("--pipeline", default=None)
    parser.add_argument("--use-ragas", action="store_true")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    from doc_index_tool.index_db import IndexDB
    from doc_insight_agent.telemetry.trace_store import TraceStore
    from doc_ontology_tool.graph_store import OntologyStore

    base_dir = Path(args.cache_root) / args.agent_id
    store = OntologyStore(base_dir / "ontology.sqlite")
    index_db = IndexDB(base_dir / "index.sqlite")
    trace_store = TraceStore(base_dir / "traces.sqlite")
    playbook_cfg: dict[str, Any] = {}
    pb_path = Path(args.pipeline) if args.pipeline else (REPO_ROOT / "playbooks" / f"{args.agent_id}.pipeline.yaml")
    if pb_path.exists():
        playbook_cfg = yaml.safe_load(pb_path.read_text(encoding="utf-8")) or {}
    audit_path = base_dir / f"ingest_kg_audit_{args.agent_id}.json"
    ingest_audit = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else None
    try:
        report = run_eval_suite(
            args.suite,
            store,
            index_db,
            normalized_docs_dir=base_dir / "normalized_docs",
            playbook_config=playbook_cfg,
            ingest_audit=ingest_audit,
            trace_store=trace_store,
            agent_id=args.agent_id,
            splits=args.split,
            use_ragas=args.use_ragas,
        )
    finally:
        trace_store.close()
        store.close()
        index_db.close()

    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        print(text)
    if not report["gates_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
