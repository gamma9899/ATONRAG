"""Scorecard — quality assessment (§19.5, §2.4 check node).

INVARIANT (§18.3 T4): NO LLM calls in this module.
"""

from __future__ import annotations

from typing import Any

from doc_insight_agent.schema import (
    Datum,
    InsightPlan,
    Scorecard,
    ScorecardRow,
    ScorecardSummary,
    Slot,
)


def slot_scorecard(
    plan: InsightPlan,
    accepted: dict[str, list[Datum]],
    derived: list[Datum],
    pipeline: dict[str, Any],
) -> Scorecard:
    """Build scorecard — §19.5 shape exactly. NO LLM (T4).

    quality_pass = phase_gates ∧ consistency_gates ∧ (cell_rate ≥ min_cell_rate)
    """
    slots = plan.get("slots", [])
    outline = plan.get("outline", [])

    # Merge derived into accepted view
    all_accepted = dict(accepted)  # shallow copy
    for d in derived:
        all_accepted.setdefault(d["slot_id"], []).append(d)

    rows: list[ScorecardRow] = []
    required_total = 0
    required_confirmed = 0
    anchor_count = 0
    anchor_total = 0
    period_errors = 0

    for slot in slots:
        sid = slot.get("id", "")
        slot_datums = all_accepted.get(sid, [])
        n_datums = len(slot_datums)
        min_samples = slot.get("min_samples", 1)
        required = slot.get("required", False)

        # Determine status
        if n_datums == 0:
            status = "empty"
        elif n_datums >= min_samples:
            status = "confirmed"
        else:
            status = "partial"

        if required:
            required_total += 1
            if status == "confirmed":
                required_confirmed += 1

        # Anchor tracking
        for d in slot_datums:
            anchor_total += 1
            if d.get("anchor"):
                anchor_count += 1

        # Period consistency check
        expected_period = slot.get("period")
        if expected_period:
            for d in slot_datums:
                if d.get("period") and d["period"] != expected_period:
                    period_errors += 1

        # Sources
        sources = list({d.get("source_path", "") for d in slot_datums if d.get("source_path")})

        # Representative value
        value = slot_datums[0].get("value") if slot_datums else None

        rows.append({
            "slot_id": sid,
            "name": slot.get("name", sid),
            "kind": slot.get("kind", "unstructured"),
            "required": required,
            "status": status,
            "n_datums": n_datums,
            "min_samples": min_samples,
            "sources": sources,
            "value": value,
            "note": "",
        })

    # Summary metrics
    required_rate = required_confirmed / required_total if required_total > 0 else 1.0
    anchor_rate = anchor_count / anchor_total if anchor_total > 0 else 1.0

    # Phase pass: all required phases have at least one confirmed slot
    phases = pipeline.get("phases", [])
    phase_pass = True
    for phase in phases:
        if not phase.get("required", False):
            continue
        phase_id = phase.get("id", "")
        phase_slots = [s for s in slots if s.get("phase_id") == phase_id and s.get("required")]
        if phase_slots:
            phase_confirmed = any(
                all_accepted.get(s["id"]) for s in phase_slots
            )
            if not phase_confirmed:
                phase_pass = False

    # Cell rate (golden_cells eval metric)
    min_cell_rate = pipeline.get("quality", {}).get("min_cell_rate", 1.0)
    cell_rate = required_rate  # simplified: cell_rate = required slot fulfillment

    consistency_pass = period_errors == 0
    quality_pass = phase_pass and consistency_pass and (cell_rate >= min_cell_rate)

    # Stop reason
    stop_reason = "quality_pass" if quality_pass else "quality_fail"

    summary: ScorecardSummary = {
        "quality_pass": quality_pass,
        "required_total": required_total,
        "required_confirmed": required_confirmed,
        "required_rate": required_rate,
        "anchor_rate": anchor_rate,
        "phase_pass": phase_pass,
        "consistency_pass": consistency_pass,
        "cell_rate": cell_rate,
        "period_errors": period_errors,
    }

    return {
        "summary": summary,
        "rows": rows,
        "stop_reason": stop_reason,
    }
