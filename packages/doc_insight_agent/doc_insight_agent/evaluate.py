"""Datum evaluate gates — §19.7 reason codes.

datum_gate checks unit, period, collect_tags, conflict, anchor.
Returns (accepted: bool, reason_code: str | None).

Reason codes are §19.7 stable strings — append-only.
"""

from __future__ import annotations

from doc_insight_agent.schema import Datum, Slot
from doc_insight_agent.units import normalize_unit, units_compatible

# §19.7 Stable reason codes — append-only
REASON_UNIT_MISMATCH = "unit_mismatch"
REASON_PERIOD_MISMATCH = "period_mismatch"
REASON_SOURCE_PERIOD_MISMATCH = "source_period_mismatch"
REASON_COLLECT_TAG_MISS = "collect_tag_miss"
REASON_ENTITY_MISMATCH = "entity_mismatch"
REASON_CONFLICT_LOWER_PRIORITY = "conflict_lower_priority"
REASON_NO_ANCHOR = "no_anchor"
REASON_STRUCTURED_STORE_MISS = "structured_store_miss"

ALL_REASON_CODES = [
    REASON_UNIT_MISMATCH,
    REASON_PERIOD_MISMATCH,
    REASON_SOURCE_PERIOD_MISMATCH,
    REASON_COLLECT_TAG_MISS,
    REASON_ENTITY_MISMATCH,
    REASON_CONFLICT_LOWER_PRIORITY,
    REASON_NO_ANCHOR,
    REASON_STRUCTURED_STORE_MISS,
]


def datum_gate(
    datum: Datum,
    slot: Slot,
    *,
    existing_datums: list[Datum] | None = None,
    required_anchor: bool = False,
) -> tuple[bool, str | None]:
    """Evaluate a datum against slot constraints.

    Returns:
        (True, None) if accepted.
        (False, reason_code) if rejected.
    """
    # 1. Unit check
    if slot.get("unit") and datum.get("unit"):
        if not units_compatible(datum["unit"], slot["unit"]):
            return False, REASON_UNIT_MISMATCH

    # 2. Period check
    if slot.get("period") and datum.get("period"):
        if datum["period"] != slot["period"]:
            return False, REASON_PERIOD_MISMATCH

    # 3. collect_tags check
    collect_tags = slot.get("collect_tags", [])
    if collect_tags and datum.get("source_tag"):
        if datum["source_tag"] not in collect_tags:
            return False, REASON_COLLECT_TAG_MISS

    # 4. Entity check
    if slot.get("entity") and datum.get("entity"):
        if datum["entity"].lower() != slot["entity"].lower():
            return False, REASON_ENTITY_MISMATCH

    # 5. Anchor check (required for structured or when flagged)
    if required_anchor and not datum.get("anchor"):
        return False, REASON_NO_ANCHOR

    # 6. Conflict: source priority
    if existing_datums and slot.get("source_priority"):
        priorities = slot["source_priority"]
        new_tag = datum.get("source_tag", "")
        for existing in existing_datums:
            existing_tag = existing.get("source_tag", "")
            if existing_tag in priorities and new_tag in priorities:
                if priorities.index(new_tag) > priorities.index(existing_tag):
                    return False, REASON_CONFLICT_LOWER_PRIORITY

    return True, None


def evaluate_datums(
    datums: list[Datum],
    slot: Slot,
    *,
    required_anchor: bool = False,
) -> tuple[list[Datum], list[tuple[Datum, str]]]:
    """Evaluate a batch of datums against a slot.

    Returns:
        (accepted, rejected) where rejected is list of (datum, reason_code).
    """
    accepted: list[Datum] = []
    rejected: list[tuple[Datum, str]] = []

    for d in datums:
        ok, reason = datum_gate(
            d, slot, existing_datums=accepted, required_anchor=required_anchor,
        )
        if ok:
            accepted.append(d)
        else:
            rejected.append((d, reason or "unknown"))

    return accepted, rejected
