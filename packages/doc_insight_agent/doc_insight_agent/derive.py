"""Derive — deterministic OPS registry (§19.4).

INVARIANT (§1.3 #3, §18.3 T3): NO LLM calls in this module.
All computation is deterministic code — derive.OPS only.

If input is missing or denominator is 0, datum is NOT created + reason recorded.
"""

from __future__ import annotations

import logging
import statistics
from typing import Any, Callable

from doc_insight_agent.schema import Datum, Method, Slot, coerce_datum

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# OPS registry — §19.4 verbatim
# ---------------------------------------------------------------------------

OpFunc = Callable[[list[float], dict[str, Any]], float | None]


def _op_sum(values: list[float], args: dict[str, Any]) -> float | None:
    return sum(values) if values else None


def _op_mean(values: list[float], args: dict[str, Any]) -> float | None:
    return statistics.mean(values) if values else None


def _op_median(values: list[float], args: dict[str, Any]) -> float | None:
    return statistics.median(values) if values else None


def _op_trimmed_mean(values: list[float], args: dict[str, Any]) -> float | None:
    if not values:
        return None
    trim = args.get("trim", 1)
    if len(values) <= 2 * trim:
        return statistics.mean(values)
    sorted_vals = sorted(values)
    trimmed = sorted_vals[trim:-trim]
    return statistics.mean(trimmed) if trimmed else None


def _op_diff(values: list[float], args: dict[str, Any]) -> float | None:
    if len(values) < 2:
        return None
    return values[0] - values[1]


def _op_ratio(values: list[float], args: dict[str, Any]) -> float | None:
    if len(values) < 2 or values[1] == 0:
        return None
    scale = args.get("scale", 100)
    return values[0] / values[1] * scale


def _op_yoy(values: list[float], args: dict[str, Any]) -> float | None:
    """Year-over-year percentage change: (cur - base) / base * 100."""
    if len(values) < 2 or values[1] == 0:
        return None
    return (values[0] - values[1]) / values[1] * 100


def _op_qoq_pct(values: list[float], args: dict[str, Any]) -> float | None:
    """Quarter-over-quarter percentage change."""
    if len(values) < 2 or values[1] == 0:
        return None
    return (values[0] - values[1]) / values[1] * 100


def _op_qoq_delta(values: list[float], args: dict[str, Any]) -> float | None:
    """Quarter-over-quarter absolute delta."""
    if len(values) < 2:
        return None
    return values[0] - values[1]


def _op_scale(values: list[float], args: dict[str, Any]) -> float | None:
    if not values:
        return None
    factor = args.get("factor", 1)
    return values[0] * factor


def _op_allocate_by_share(values: list[float], args: dict[str, Any]) -> float | None:
    """total × share / scale. §19.4: scale defaults 100 for %, 1 for ratio."""
    if len(values) < 2:
        return None
    total, share = values[0], values[1]
    scale = args.get("scale", 100)
    if scale == 0:
        return None
    return total * share / scale


# The OPS registry — §19.4 contract
OPS: dict[str, OpFunc] = {
    "sum": _op_sum,
    "mean": _op_mean,
    "median": _op_median,
    "trimmed_mean": _op_trimmed_mean,
    "diff": _op_diff,
    "ratio": _op_ratio,
    "yoy": _op_yoy,
    "qoq_pct": _op_qoq_pct,
    "qoq_delta": _op_qoq_delta,
    "scale": _op_scale,
    "allocate_by_share": _op_allocate_by_share,
}


# ---------------------------------------------------------------------------
# compute_derived — pipeline derive[] execution
# ---------------------------------------------------------------------------


def compute_derived(
    derive_steps: list[dict[str, Any]],
    methods: list[Method],
    accepted_datums: dict[str, list[Datum]],
    slots: list[Slot],
) -> tuple[list[Datum], list[dict[str, str]]]:
    """Execute derive pipeline steps — deterministic OPS only, NO LLM.

    Args:
        derive_steps: pipeline derive[] list (or method chain).
        methods: pipeline methods[] for op/args lookup.
        accepted_datums: slot_id → list of accepted Datum.
        slots: all slots for metadata lookup.

    Returns:
        (derived_datums, warnings) — warnings for skipped steps.
    """
    derived: list[Datum] = []
    warnings: list[dict[str, str]] = []

    method_map = {m["id"]: m for m in methods}
    slot_map = {s["id"]: s for s in slots}

    for slot in slots:
        if slot.get("kind") != "derived":
            continue

        method_id = slot.get("method_id")
        if not method_id:
            warnings.append({
                "slot_id": slot["id"],
                "reason": "no_method_id",
            })
            continue

        method = method_map.get(method_id)
        if not method:
            warnings.append({
                "slot_id": slot["id"],
                "reason": f"method_not_found:{method_id}",
            })
            continue

        op_name = method.get("op")
        if not op_name or op_name not in OPS:
            warnings.append({
                "slot_id": slot["id"],
                "reason": f"unknown_op:{op_name}",
            })
            continue

        # Resolve input values
        input_ids = slot.get("inputs", [])
        input_values: list[float] = []
        missing_inputs = False

        for inp_id in input_ids:
            datums_for_input = accepted_datums.get(inp_id, [])
            if not datums_for_input:
                missing_inputs = True
                break
            # Take the first confirmed datum value
            val = datums_for_input[0].get("value")
            if val is None:
                missing_inputs = True
                break
            try:
                input_values.append(float(val))
            except (TypeError, ValueError):
                missing_inputs = True
                break

        if missing_inputs:
            # §19.4: "입력 미확정 → datum 생성 안 함 + reason 기록"
            warnings.append({
                "slot_id": slot["id"],
                "reason": "missing_input_datums",
                "inputs": str(input_ids),
            })
            continue

        # Execute op
        op_func = OPS[op_name]
        op_args = method.get("args", {})
        result = op_func(input_values, op_args)

        if result is None:
            warnings.append({
                "slot_id": slot["id"],
                "reason": "op_returned_none",
                "op": op_name,
            })
            continue

        # Create derived datum
        d = coerce_datum({
            "slot_id": slot["id"],
            "value": result,
            "unit": slot.get("unit"),
            "unit_normalized": True,
            "period": slot.get("period"),
            "entity": slot.get("entity"),
            "confidence": "confirmed",
            "derivation": f"{op_name}({', '.join(input_ids)})",
            "source_path": "derive",
            "source_tag": "derived",
        })
        derived.append(d)

    return derived, warnings
