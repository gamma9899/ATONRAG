"""LangGraph execution graph for SIGA-RAG (§2.2, §2.4).

Topology:
START → prepare → plan → extract → derive → synthesize → check → END
         │ empty query ─────────────────────────────────────→ END

Stages:
1. prepare: agent resolution, manifest loading, pipeline gating, config scope.
2. plan: inventory collection, lexicon building, scenario matching, outline lock.
3. extract: lookup or loop path, grid extraction, datum evaluation, L2 prose.
4. derive: deterministic calculation via OPS registry (no LLM).
5. synthesize: code-rendered tables first, section prose prompts, markdown output.
6. check: slot scorecard, cell rate, stop reason, warning aggregation (no LLM).
"""

from __future__ import annotations

import copy
import json
import logging
import os
from pathlib import Path
from typing import Any, Generator

from doc_insight_agent.config import Budget, Config
from doc_insight_agent.derive import compute_derived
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
    build_insight_plan,
    scenario_match,
    seed_plan_from_pipeline,
)
from doc_insight_agent.recon import collect_inventory
from doc_insight_agent.render import (
    build_section_prompts,
    load_playbook,
    synthesize_by_sections,
)
from doc_insight_agent.retrieval import fill_narrative_slots
from doc_insight_agent.scorecard import slot_scorecard
from doc_normalize_tool.normalize import normalize_file
from parse_harness.parse_client import parse_pdf_to_dir
from apps.siga_chat.agents_registry import get_agent

logger = logging.getLogger(__name__)


class SIGAGraphState(dict):
    """Execution state container across the 6 graph nodes."""
    pass


def prepare_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 1: prepare (§2.4)."""
    query = state.get("query", "").strip()
    if not query:
        state["error"] = "empty_query"
        state["final_answer"] = ""
        state["stop_early"] = True
        return state

    agent_id = state.get("agent_id", "demo_corp")
    agent = get_agent(agent_id)
    if not agent:
        state["error"] = f"Unknown agent_id: {agent_id}"
        state["final_answer"] = ""
        state["stop_early"] = True
        return state

    state["agent_info"] = agent.to_dict()
    state["playbook_path"] = agent.playbook_path
    state["playbook_text"] = load_playbook(agent.playbook_path)

    # Load and gate pipeline
    params = state.get("params") or {}
    raw_pipeline = load_pipeline(agent.pipeline_path)
    pipeline = apply_pipeline_params(raw_pipeline, params)

    scenario_id = params.get("scenario_id") or scenario_match(pipeline, query, params)
    if scenario_id:
        params["scenario_id"] = scenario_id
    pipeline = apply_question_gating(pipeline, params)

    state["pipeline"] = pipeline
    state["scenario_id"] = scenario_id
    state["params"] = params

    # Config & budget
    cfg = state.get("config") or Config.from_env()
    state["config"] = cfg
    state["budget"] = Budget.from_config(cfg)

    # Load corpus manifest & files
    manifest_path = agent.manifest_path
    files: list[dict[str, Any]] = []
    blocks_by_file: dict[str, list[dict[str, Any]]] = {}

    if manifest_path and Path(manifest_path).exists():
        m_data = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        files = m_data.get("files", [])

        cache_dir = Path(".cache") / "normalize"
        parsed_base = Path(".cache") / "parsed"

        for entry in files:
            loc = entry.get("local_path", "")
            if not loc:
                continue
            f_path = Path(loc)
            if not f_path.exists():
                continue

            tags = entry.get("tags", [])
            p_dir = None
            if f_path.suffix.lower() == ".pdf":
                p_dir = parsed_base / f_path.stem
                if not p_dir.exists():
                    try:
                        parse_pdf_to_dir(f_path, p_dir)
                    except Exception as e:
                        logger.warning("Could not pre-parse %s: %s", f_path, e)
                        p_dir = None

            blocks = normalize_file(
                f_path,
                cache_dir=cache_dir,
                tags=tags,
                parsed_dir=str(p_dir) if p_dir else None,
            )
            blocks_by_file[str(f_path)] = blocks

    state["files"] = files
    state["blocks_by_file"] = blocks_by_file
    return state


def plan_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 2: plan (§2.4)."""
    if state.get("stop_early"):
        return state

    query = state["query"]
    files = state["files"]
    pipeline = state["pipeline"]
    config = state["config"]
    budget = state["budget"]
    blocks_by_file = state["blocks_by_file"]

    inventory = collect_inventory(files)
    state["inventory"] = inventory

    # Build or seed plan
    scenario_id = state.get("scenario_id")
    if config.use_llm:
        from doc_insight_agent.lexicon import build_lexicon
        from doc_insight_agent.llm_client import LLMClient

        grids = [b for b_list in blocks_by_file.values() for b in b_list if b.get("type") in ("grid", "table")]
        lexicon = build_lexicon(grids, pipeline)
        state["lexicon"] = lexicon

        llm_client = None
        try:
            llm_client = LLMClient(config, budget)
        except Exception:
            pass

        plan = build_insight_plan(query, inventory, lexicon, pipeline, config, budget, llm_client=llm_client)
    else:
        plan = seed_plan_from_pipeline(pipeline, query, state.get("params"))

    state["plan"] = plan
    return state


def extract_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 3: extract (§2.4)."""
    if state.get("stop_early"):
        return state

    plan = state["plan"]
    files = state["files"]
    blocks_by_file = state["blocks_by_file"]
    config = state["config"]
    budget = state["budget"]
    inventory = state["inventory"]

    llm_client = None
    if config.use_llm:
        try:
            from doc_insight_agent.llm_client import LLMClient
            llm_client = LLMClient(config, budget)
        except Exception:
            pass

    if config.lookup:
        extract_result = run_lookup(plan, inventory, blocks_by_file, config, budget)
    else:
        extract_result = run_loop(plan, inventory, blocks_by_file, config, budget, llm_client=llm_client)

    accepted = extract_result["accepted"]
    rejected = extract_result.get("rejected", [])
    warnings = extract_result.get("warnings", [])
    stop_reason = extract_result.get("stop_reason", "")

    # Optional L2 narrative fill (if index_db available)
    index_db = state.get("index_db")
    if index_db:
        narrative_datums = fill_narrative_slots(
            plan.get("slots", []),
            accepted,
            query=state["query"],
            index_db=index_db,
        )
        for sid, d_list in narrative_datums.items():
            accepted.setdefault(sid, []).extend(d_list)

    state["accepted"] = accepted
    state["rejected"] = rejected
    state["extract_warnings"] = warnings
    state["stop_reason"] = stop_reason
    return state


def derive_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 4: derive (§2.4)."""
    if state.get("stop_early"):
        return state

    pipeline = state["pipeline"]
    accepted = state["accepted"]
    slots = state["plan"].get("slots", [])

    derived, derive_warnings = compute_derived(
        get_derive_steps(pipeline),
        get_methods(pipeline),
        accepted,
        slots,
    )

    state["derived"] = derived
    state["derive_warnings"] = derive_warnings
    return state


def synthesize_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 5: synthesize (§2.4)."""
    if state.get("stop_early"):
        return state

    plan = state["plan"]
    accepted = state["accepted"]
    derived = state["derived"]
    playbook_text = state["playbook_text"]
    config = state["config"]
    budget = state["budget"]

    llm_client = None
    if config.use_llm:
        try:
            from doc_insight_agent.llm_client import LLMClient
            llm_client = LLMClient(config, budget)
        except Exception:
            pass

    prompts = build_section_prompts(plan, accepted, derived, playbook_text)
    final_answer = synthesize_by_sections(
        prompts,
        config,
        budget,
        llm_client=llm_client,
        playbook_text=playbook_text,
    )

    state["prompts"] = prompts
    state["final_answer"] = final_answer
    return state


def check_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 6: check (§2.4)."""
    if state.get("stop_early"):
        return state

    plan = state["plan"]
    accepted = state["accepted"]
    derived = state["derived"]
    pipeline = state["pipeline"]

    sc = slot_scorecard(plan, accepted, derived, pipeline)
    state["scorecard"] = sc
    state["checks"] = sc.get("summary", {})

    all_warnings = (
        state.get("extract_warnings", [])
        + [w.get("reason", str(w)) for w in state.get("derive_warnings", [])]
    )
    state["warnings"] = all_warnings
    return state


class SIGAGraph:
    """Deterministic LangGraph runner for the 6-stage core loop."""

    STAGES = ["prepare", "plan", "extract", "derive", "synthesize", "check"]

    def __init__(self) -> None:
        self.nodes = {
            "prepare": prepare_node,
            "plan": plan_node,
            "extract": extract_node,
            "derive": derive_node,
            "synthesize": synthesize_node,
            "check": check_node,
        }

    def invoke(self, initial_state: dict[str, Any]) -> dict[str, Any]:
        """Execute all nodes synchronously to completion."""
        state = SIGAGraphState(initial_state)
        for stage_name in self.STAGES:
            fn = self.nodes[stage_name]
            state = fn(state)
            if state.get("stop_early"):
                break
        return state

    def stream(
        self, initial_state: dict[str, Any]
    ) -> Generator[tuple[str, dict[str, Any]], None, None]:
        """Stream execution stage-by-stage for SSE (§6.4).

        Yields (next_stage_label, current_state) at each boundary.
        """
        state = SIGAGraphState(initial_state)

        # Stage 0: accepted
        yield ("accepted", state)

        # Transitioning to first node: prepare
        yield ("prepare", state)

        for i, stage_name in enumerate(self.STAGES):
            fn = self.nodes[stage_name]
            state = fn(state)

            if state.get("stop_early"):
                yield ("done", state)
                return

            # Emit next stage label as required by §6.4 Rule 4
            next_stage = self.STAGES[i + 1] if i + 1 < len(self.STAGES) else "done"
            yield (next_stage, state)
