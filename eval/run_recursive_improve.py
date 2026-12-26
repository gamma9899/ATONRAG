"""CLI runner for Tier 2 Offline Recursive Improvement Cycles (P3-W2)."""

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

from doc_index_tool.index_db import IndexDB  # noqa: E402
from doc_insight_agent.harness.governance import GovernanceStore  # noqa: E402
from doc_insight_agent.harness.improver import (  # noqa: E402
    ImprovementLibrary,
    RecursiveImprovementAgent,
)
from doc_insight_agent.harness.registry import HarnessRegistry  # noqa: E402
from doc_insight_agent.telemetry.trace_store import TraceStore  # noqa: E402
from doc_ontology_tool.graph_store import OntologyStore  # noqa: E402

from eval.eval_harness import load_eval_suite, run_eval_suite  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run Tier 2 recursive harness improvement cycle (v3.1).")
    parser.add_argument("--agent-id", default="neovolt")
    parser.add_argument("--suite", default="eval/benchmarks/neovolt_eval_suite.json")
    parser.add_argument("--trace-id", default=None)
    parser.add_argument("--cache-root", default=".cache/v2")
    parser.add_argument("--pipeline", default=None)
    parser.add_argument("--ingest-manifest", default=None, help="Optional manifest path enabling sandboxed L1 re-ingest")
    parser.add_argument("--golden-set", default=None, help="Optional golden_set.json path for L1 re-ingest")
    parser.add_argument("--max-cycles", type=int, default=1)
    parser.add_argument("--max-iterations", type=int, default=3, help="Max hypotheses tested per cycle")
    parser.add_argument("--require-human-approval", action="store_true", help="Route passing candidates to HITL GovernanceStore")
    parser.add_argument("--governance-db", default=None, help="Optional path to governance.sqlite")
    parser.add_argument("--output", default=None)
    return parser


def run_cli(argv: list[str] | None = None) -> dict[str, Any]:
    parser = build_parser()
    args = parser.parse_args(argv)

    base_dir = Path(args.cache_root) / args.agent_id
    store = OntologyStore(base_dir / "ontology.sqlite")
    index_db = IndexDB(base_dir / "index.sqlite")
    trace_store = TraceStore(base_dir / "traces.sqlite")
    registry = HarnessRegistry(base_dir / "harness.sqlite")
    library = ImprovementLibrary(base_dir / "traces.sqlite")
    gov_path = Path(args.governance_db) if args.governance_db else (base_dir / "governance.sqlite")
    governance_store = GovernanceStore(gov_path) if args.require_human_approval else None

    pb_path = Path(args.pipeline) if args.pipeline else (REPO_ROOT / "playbooks" / f"{args.agent_id}.pipeline.yaml")
    playbook_cfg: dict[str, Any] = yaml.safe_load(pb_path.read_text(encoding="utf-8")) if pb_path.exists() else {}
    audit_path = base_dir / f"ingest_kg_audit_{args.agent_id}.json"
    ingest_audit = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else None

    ingest_context: dict[str, Any] | None = None
    if args.ingest_manifest:
        ingest_context = {
            "agent_id": args.agent_id,
            "manifest_path": str(args.ingest_manifest),
            "golden_set_path": str(args.golden_set) if args.golden_set else None,
            "pipeline_path": str(pb_path) if pb_path.exists() else None,
        }

    full_suite = load_eval_suite(args.suite)
    replay_cases = [c for c in full_suite["cases"] if not bool(c.get("immutable_held_out", False))]
    held_out_cases = [c for c in full_suite["cases"] if bool(c.get("immutable_held_out", False))]

    agent = RecursiveImprovementAgent(
        max_iterations=max(1, int(args.max_iterations)),
        max_hypotheses=max(3, int(args.max_iterations)),
    )
    results: list[dict[str, Any]] = []
    try:
        for _ in range(max(1, args.max_cycles)):
            tid = args.trace_id
            if not tid:
                failing = trace_store.list_traces(agent_id=args.agent_id, only_failures=True, limit=5)
                if not failing:
                    break
                tid = failing[0]["trace_id"]
            forbidden_toks = [t for t in (args.agent_id, str(playbook_cfg.get("entity", ""))) if t.strip()]
            cyc = agent.run(
                agent_id=args.agent_id,
                trace_store=trace_store,
                trace_id=tid,
                replay_cases=replay_cases,
                held_out_cases=held_out_cases,
                registry=registry,
                library=library,
                store=store,
                index_db=index_db,
                normalized_docs_dir=base_dir / "normalized_docs",
                playbook_config=playbook_cfg,
                ingest_audit=ingest_audit,
                eval_fn=run_eval_suite,
                forbidden_tokens=forbidden_toks,
                ingest_context=ingest_context,
                require_human_approval=bool(args.require_human_approval),
                governance_store=governance_store,
            )
            results.append(cyc)
            if args.trace_id:
                break
    finally:
        if governance_store is not None:
            governance_store.close()
        library.close()
        registry.close()
        trace_store.close()
        store.close()
        index_db.close()

    out_obj = {"cycles": results}
    payload = json.dumps(out_obj, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).write_text(payload, encoding="utf-8")
    else:
        print(payload)
    return out_obj


def main() -> None:
    run_cli()


if __name__ == "__main__":
    main()
