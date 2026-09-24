"""Plan — insight plan builder (§2.4 plan node).

seed_plan_from_pipeline creates deterministic seed.
build_insight_plan adds LLM-assisted slot detail (when DIA_USE_LLM=1).
"""

from __future__ import annotations

import logging
from typing import Any

from doc_insight_agent.config import Budget, Config
from doc_insight_agent.lexicon import build_lexicon
from doc_insight_agent.lexicon_tree import build_lexicon_tree
from doc_insight_agent.schema import InsightPlan, Slot, coerce_plan, coerce_slot

logger = logging.getLogger(__name__)


def seed_plan_from_pipeline(
    pipeline: dict[str, Any],
    query: str,
    params: dict[str, Any] | None = None,
) -> InsightPlan:
    """Create deterministic plan seed from pipeline YAML.

    No LLM call — pure pipeline → plan transformation.
    """
    params = params or {}

    plan = coerce_plan({
        "question": query,
        "objective": pipeline.get("objective", query),
        "entity": pipeline.get("entity"),
        "foreign_entities": pipeline.get("foreign_entities", []),
        "outline": list(pipeline.get("outline", [])),
        "slots": list(pipeline.get("slots", [])),
        "methods": list(pipeline.get("methods", [])),
        "confidence": "draft",
        "rounds": 0,
        "replans": 0,
        "gaps": [],
    })

    # Apply time_scope / entity from params
    if params.get("time_scope"):
        for slot in plan["slots"]:
            if not slot.get("period"):
                slot["period"] = params["time_scope"]

    if params.get("entity"):
        plan["entity"] = params["entity"]

    return plan


def build_insight_plan(
    query: str,
    inventory: list[dict[str, Any]],
    lexicon: dict[str, Any],
    pipeline: dict[str, Any],
    config: Config,
    budget: Budget,
    *,
    llm_client: Any = None,
) -> InsightPlan:
    """Build full insight plan — LLM-assisted when available.

    §2.4 plan steps 1-10.

    If DIA_USE_LLM=0 or llm_client is None, returns seed plan only.
    """
    params = pipeline.get("params_hint", {})
    plan = seed_plan_from_pipeline(pipeline, query, params)

    # Build lexicon tree for 2-stage plan if enabled
    if config.plan_tree:
        tree = build_lexicon_tree(lexicon)
        plan.setdefault("gaps", [])
        # Tree metadata helps LLM plan but doesn't change seed
        logger.debug("Lexicon tree: %d categories", len(tree.get("categories", {})))

    # LLM plan enhancement
    if config.use_llm and llm_client is not None:
        try:
            plan = _llm_enhance_plan(plan, lexicon, query, llm_client, budget)
        except RuntimeError:
            logger.warning("LLM unavailable for plan enhancement, using seed")

    prune_empty_outline_sections(plan)
    plan["confidence"] = "confirmed"
    budget.track_llm_call()  # Count the plan round
    plan["rounds"] = plan.get("rounds", 0) + 1

    return plan


def _llm_enhance_plan(
    plan: InsightPlan,
    lexicon: dict[str, Any],
    query: str,
    llm_client: Any,
    budget: Budget,
) -> InsightPlan:
    """Use LLM to refine plan — add slot details, adjust outline."""
    surface_keys = list(lexicon.get("surfaces", {}).keys())[:50]

    messages = [
        {"role": "system", "content": (
            "You are a data analysis planner. Given a question and available data labels, "
            "refine the analysis plan by identifying which slots need data and suggesting "
            "extraction priorities. Respond in JSON."
        )},
        {"role": "user", "content": (
            f"Question: {query}\n"
            f"Available labels: {surface_keys}\n"
            f"Current slots: {[s['id'] for s in plan.get('slots', [])]}\n"
            f"Outline sections: {[s['id'] for s in plan.get('outline', [])]}\n"
            "Refine the plan: identify gaps, adjust slot priorities."
        )},
    ]

    try:
        result = llm_client.chat_json(messages, max_tokens=2048)
        # Merge LLM suggestions into plan
        if isinstance(result, dict):
            if "gaps" in result and isinstance(result["gaps"], list):
                plan["gaps"] = result["gaps"]
    except Exception as e:
        logger.warning("LLM plan enhancement failed: %s", e)

    return plan


def prune_empty_outline_sections(plan: InsightPlan) -> None:
    """Remove outline sections that have no required slots assigned.

    §2.4 plan step 7.
    """
    slot_sections = {s.get("section_id") for s in plan.get("slots", []) if s.get("required")}
    # Keep sections that have required slots, or are intro/bridge/always-keep
    plan["outline"] = [
        sec for sec in plan.get("outline", [])
        if (sec.get("id") in slot_sections
            or sec.get("intro")
            or sec.get("bridge")
            or sec.get("form") == "text")  # text sections may not have slots
    ]


def scenario_match(
    pipeline: dict[str, Any],
    query: str,
    params: dict[str, Any] | None = None,
) -> str | None:
    """Match query to a scenario_id from pipeline.scenarios[].

    §16.2 matching algorithm:
    1. Token overlap
    2. materialization_phase lexical cues
    3. Pattern boosts (allocation, compare, policy, contract)
    """
    params = params or {}
    scenarios = pipeline.get("scenarios", [])
    if not scenarios:
        return None

    query_lower = query.lower()
    query_tokens = set(query_lower.split())

    best_id: str | None = None
    best_score = 0.0

    for scenario in scenarios:
        sid = scenario.get("id", "")
        question = scenario.get("question", "").lower()
        keywords = [k.lower() for k in scenario.get("keywords", [])]

        # Token overlap score
        scenario_tokens = set(question.split()) | set(keywords)
        overlap = len(query_tokens & scenario_tokens)
        score = overlap / max(len(query_tokens), 1)

        # Phase cues boost
        if any(w in query_lower for w in ("예상", "preview", "forecast", "전망")):
            if "pre" in sid or "preview" in sid:
                score += 0.3
        if any(w in query_lower for w in ("실적", "post", "official", "확정")):
            if "post" in sid:
                score += 0.3

        # Pattern boosts (§16.7 matching algorithm)
        if any(w in query_lower for w in ("비율", "allocation", ":")):
            if "allocation" in sid:
                score += 0.3
        if any(w in query_lower for w in ("비교", "compare", "vs")):
            if "comparison" in sid or "peer" in sid:
                score += 0.3
        if any(w in query_lower for w in ("규정", "정책", "policy", "regulation", "compliance")):
            if "policy" in sid:
                score += 0.3
        if any(w in query_lower for w in ("계약", "조항", "clause", "msa", "의무")):
            if "contract" in sid:
                score += 0.3

        if score > best_score:
            best_score = score
            best_id = sid

    # Minimum threshold
    if best_score < 0.1:
        return None

    return best_id
