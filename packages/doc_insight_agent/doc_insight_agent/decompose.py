"""Decompose — L3 open question decomposition.

§1.4 L3: scenario/pipeline 밖 개방형·복합 질문.
§2.4 plan step 8: DIA_OPEN_DECOMPOSE=1 이고 scenario miss 시 decompose.

Borrows task decomposition pattern from PIKE (§1.5).
"""

from __future__ import annotations

import logging
from typing import Any

from doc_insight_agent.schema import InsightPlan, coerce_plan, coerce_slot

logger = logging.getLogger(__name__)


def decompose_open_question_rule(
    query: str,
    plan: InsightPlan,
    *,
    llm_client: Any = None,
    budget_cap: int = 3,
) -> InsightPlan:
    """Decompose an open/complex question into sub-slots.

    §2.4 plan step 8:
    - Triggered when DIA_OPEN_DECOMPOSE=1 and scenario miss
    - Breaks compound questions into sub-questions
    - Creates sub-slots for each, with budget cap

    Args:
        query: original user query.
        plan: current insight plan (from seed or scenario miss).
        llm_client: optional LLM client for intelligent decomposition.
        budget_cap: max sub-questions to generate.

    Returns:
        Updated plan with sub-slots added.
    """
    # Detect compound question markers
    sub_questions = _rule_based_decompose(query, budget_cap)

    if not sub_questions:
        # Single question — no decomposition needed
        return plan

    logger.info("Decomposed into %d sub-questions", len(sub_questions))

    # If LLM available, try LLM-assisted decomposition for better results
    if llm_client is not None:
        try:
            sub_questions = _llm_decompose(query, llm_client, budget_cap)
        except Exception as e:
            logger.warning("LLM decompose failed, using rule-based: %s", e)

    # Create sub-slots for each sub-question
    new_slots = []
    new_outline = list(plan.get("outline", []))

    for i, sub_q in enumerate(sub_questions[:budget_cap]):
        slot_id = f"slot_decomposed_{i}"
        section_id = f"sec_decomposed_{i}"

        # Add outline section for the sub-question
        new_outline.append({
            "id": section_id,
            "title": sub_q[:80],
            "form": "text",
            "why": f"Sub-question {i+1} from decomposition",
        })

        # Add slot for the sub-question
        new_slots.append(coerce_slot({
            "id": slot_id,
            "kind": "unstructured",
            "name": sub_q[:100],
            "section_id": section_id,
            "required": False,  # Decomposed slots are best-effort
            "min_samples": 1,
        }))

    plan["slots"] = list(plan.get("slots", [])) + new_slots
    plan["outline"] = new_outline
    plan["gaps"] = plan.get("gaps", []) + [
        f"decomposed:{len(sub_questions)} sub-questions (confidence degraded)"
    ]

    return plan


def _rule_based_decompose(query: str, budget_cap: int) -> list[str]:
    """Rule-based question decomposition.

    Detects compound questions by looking for:
    - Conjunction markers (그리고, and, 또한, 그리고, 및)
    - Semicolons
    - Question mark sequences
    - Numbered lists
    """
    import re

    # Check for conjunction patterns
    # Korean conjunctions
    ko_patterns = [
        r"(?:[,\?]\s*|\s+)그리고\s+",
        r"(?:[,\?]\s*|\s+)또한\s+",
        r"\s+및\s+",
    ]
    # English conjunctions
    en_patterns = [
        r"\?\s*(?:and|also|additionally)\s+",
        r"[,]\s*and\s+",
    ]
    # Universal
    universal_patterns = [
        r"\?\s+",  # Multiple questions separated by ?
        r";\s+",   # Semicolon separation
    ]

    all_patterns = ko_patterns + en_patterns + universal_patterns

    # Try to split
    for pattern in all_patterns:
        parts = re.split(pattern, query, flags=re.IGNORECASE)
        if len(parts) > 1:
            sub_questions = [p.strip() for p in parts if p.strip() and len(p.strip()) > 5]
            if len(sub_questions) > 1:
                return sub_questions[:budget_cap]

    # Check for numbered patterns (1. ... 2. ... or 1) ... 2) ...), supporting both newline and inline
    numbered = re.findall(r"(?:^|\n|\s)\d+[.)]\s*(.+?)(?=(?:\s+\d+[.)]|\n\s*\d+[.)]|\Z))", query)
    if len(numbered) > 1:
        valid_items = [q.strip() for q in numbered if q.strip()]
        if len(valid_items) > 1:
            return valid_items[:budget_cap]

    return []


def _llm_decompose(
    query: str,
    llm_client: Any,
    budget_cap: int,
) -> list[str]:
    """LLM-assisted decomposition for complex questions."""
    messages = [
        {
            "role": "system",
            "content": (
                "You decompose complex questions into simpler sub-questions. "
                f"Return at most {budget_cap} sub-questions as a JSON array of strings. "
                "Each sub-question should be self-contained and answerable independently."
            ),
        },
        {
            "role": "user",
            "content": f"Decompose this question:\n{query}",
        },
    ]

    result = llm_client.chat_json(messages, max_tokens=1024)

    if isinstance(result, dict):
        # Look for array in response
        for key in ("sub_questions", "questions", "parts"):
            if key in result and isinstance(result[key], list):
                return [str(q) for q in result[key]][:budget_cap]

    if isinstance(result, list):
        return [str(q) for q in result][:budget_cap]

    return []
