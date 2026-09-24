"""Public API — run_insight_agent, build_insight_plan, as_agent_tools.

§2.3 module contract: this is the entry point for both LangGraph nodes
and thin callers (§17.3 eval/corpus_parent).
"""

from __future__ import annotations

import logging
from typing import Any

from doc_insight_agent.config import Budget, Config
from doc_insight_agent.derive import compute_derived
from doc_insight_agent.evaluate import evaluate_datums
from doc_insight_agent.extract import extract_from_blocks
from doc_insight_agent.footnotes import build_footnotes
from doc_insight_agent.ledger import DatumCache
from doc_insight_agent.lexicon import build_lexicon
from doc_insight_agent.llm_client import LLMClient
from doc_insight_agent.lookup import run_lookup
from doc_insight_agent.loop import run_loop
from doc_insight_agent.notes import load_notes, merge_notes_into_plan
from doc_insight_agent.pipeline import (
    apply_pipeline_params,
    apply_question_gating,
    get_derive_steps,
    get_methods,
    load_pipeline,
)
from doc_insight_agent.plan import (
    build_insight_plan as _build_plan,
    scenario_match,
    seed_plan_from_pipeline,
)
from doc_insight_agent.recon import collect_inventory
from doc_insight_agent.render import (
    build_section_prompts,
    load_playbook,
    synthesize_by_sections,
)
from doc_insight_agent.schema import Datum, InsightPlan, Scorecard, coerce_plan
from doc_insight_agent.scorecard import slot_scorecard

logger = logging.getLogger(__name__)


def run_insight_agent(
    files: list[dict[str, Any]],
    playbook_path: str,
    pipeline_path: str,
    params: dict[str, Any] | None = None,
    config: Config | None = None,
    *,
    blocks_by_file: dict[str, list[dict[str, Any]]] | None = None,
    query: str = "",
    agent_id: str = "",
    notes_path: str = "",
) -> dict[str, Any]:
    """Full insight agent run — plan → extract → derive → render → scorecard.

    §17.3: thin caller interface. Returns dict with same fields as graph
    check node for chat/corpus path parity.
    """
    config = config or Config.from_env()
    params = params or {}
    budget = Budget.from_config(config)

    # --- prepare ---
    if not query.strip():
        return {
            "final_answer": "",
            "error": "empty_query",
            "scorecard": {},
            "warnings": [],
            "checks": {},
        }

    pipeline = load_pipeline(pipeline_path)
    pipeline = apply_pipeline_params(pipeline, params)

    # Scenario match
    scenario_id = params.get("scenario_id") or scenario_match(pipeline, query, params)
    if scenario_id:
        params["scenario_id"] = scenario_id

    pipeline = apply_question_gating(pipeline, params)

    playbook_text = load_playbook(playbook_path)

    # --- plan ---
    inventory = collect_inventory(files)
    lexicon = build_lexicon(
        [b for blocks in (blocks_by_file or {}).values() for b in blocks if b.get("type") in ("grid", "table")],
        pipeline,
    )

    llm_client = None
    if config.use_llm:
        try:
            llm_client = LLMClient(config, budget)
        except Exception as e:
            logger.warning("Could not create LLM client: %s", e)

    plan = _build_plan(query, inventory, lexicon, pipeline, config, budget, llm_client=llm_client)

    # Notes merge
    if config.notes and notes_path:
        notes = load_notes(notes_path)
        if notes and scenario_id:
            plan = merge_notes_into_plan(plan, notes, scenario_id)

    # --- extract ---
    blocks_map = blocks_by_file or {}
    file_states = collect_inventory(files)

    if config.lookup:
        extract_result = run_lookup(plan, file_states, blocks_map, config, budget)
    else:
        extract_result = run_loop(plan, file_states, blocks_map, config, budget, llm_client=llm_client)

    accepted = extract_result["accepted"]
    rejected = extract_result.get("rejected", [])
    extract_warnings = extract_result.get("warnings", [])
    stop_reason = extract_result.get("stop_reason", "")

    # --- derive ---
    derived, derive_warnings = compute_derived(
        get_derive_steps(pipeline),
        get_methods(pipeline),
        accepted,
        plan.get("slots", []),
    )

    # --- synthesize ---
    prompts = build_section_prompts(plan, accepted, derived, playbook_text)
    draft_answer = synthesize_by_sections(
        prompts, config, budget,
        llm_client=llm_client,
        playbook_text=playbook_text,
    )

    # --- check ---
    sc = slot_scorecard(plan, accepted, derived, pipeline)

    # Ledger write if enabled
    if config.write_ledger and agent_id:
        cache = DatumCache(scope=agent_id, cache_dir=config.cache_dir)
        cache.merge(accepted)
        cache.write()

    # Aggregate warnings
    all_warnings = extract_warnings + [w.get("reason", str(w)) for w in derive_warnings]

    return {
        "final_answer": draft_answer,
        "scorecard": sc,
        "warnings": all_warnings,
        "checks": sc.get("summary", {}),
        "plan": plan,
        "accepted_count": sum(len(v) for v in accepted.values()),
        "derived_count": len(derived),
        "rejected_count": len(rejected),
        "stop_reason": sc.get("stop_reason", stop_reason),
    }


def build_insight_plan(
    query: str,
    files: list[dict[str, Any]],
    pipeline_path: str,
    params: dict[str, Any] | None = None,
    config: Config | None = None,
    *,
    blocks_by_file: dict[str, list[dict[str, Any]]] | None = None,
) -> InsightPlan:
    """Build insight plan only — for smoke tests and plan inspection.

    Does not run extract/derive/synthesize.
    """
    config = config or Config.from_env()
    params = params or {}
    budget = Budget.from_config(config)

    pipeline = load_pipeline(pipeline_path)
    pipeline = apply_pipeline_params(pipeline, params)

    scenario_id = params.get("scenario_id") or scenario_match(pipeline, query, params)
    if scenario_id:
        params["scenario_id"] = scenario_id
    pipeline = apply_question_gating(pipeline, params)

    inventory = collect_inventory(files)
    grids = [b for blocks in (blocks_by_file or {}).values() for b in blocks if b.get("type") in ("grid", "table")]
    lexicon = build_lexicon(grids, pipeline)

    llm_client = None
    if config.use_llm:
        try:
            llm_client = LLMClient(config, budget)
        except Exception:
            pass

    return _build_plan(query, inventory, lexicon, pipeline, config, budget, llm_client=llm_client)


def as_agent_tools(config: Config | None = None) -> dict[str, Any]:
    """Export insight agent functions as tool descriptors.

    For LangGraph node registration and external tool integration.
    """
    return {
        "run_insight_agent": {
            "func": run_insight_agent,
            "description": "Run full SIGA insight agent pipeline",
        },
        "build_insight_plan": {
            "func": build_insight_plan,
            "description": "Build insight plan without execution",
        },
    }
