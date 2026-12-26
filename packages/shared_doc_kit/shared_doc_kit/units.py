"""Shared canonical unit and scale normalization helpers.

Placed in shared_doc_kit so doc_normalize_tool and doc_ontology_tool can
normalize numeric values without introducing a circular dependency on
doc_insight_agent.
"""

from __future__ import annotations

_CURRENCY_TO_EOK_FACTOR: dict[str, float] = {
    "조원": 10000.0,
    "조 원": 10000.0,
    "억원": 1.0,
    "억 원": 1.0,
    "천만원": 0.1,
    "백만원": 0.01,
    "만원": 0.0001,
}

_UNIT_CANONICAL_MAP: dict[str, str] = {
    "조원": "억원",
    "조 원": "억원",
    "억원": "억원",
    "억 원": "억원",
    "천만원": "억원",
    "백만원": "억원",
    "만원": "억원",
    "원": "원",
    "%": "%",
    "pct": "%",
    "percent": "%",
    "퍼센트": "%",
    "%p": "%p",
    "pp": "%p",
    "bps": "bps",
    "bp": "bps",
    "usd/kg": "USD/kg",
    "mwh": "MWh",
}


def canonicalize_unit_value(numeric_value: float | None, unit: str | None) -> tuple[float | None, str]:
    """Convert raw (numeric_value, unit) into canonical scale/unit pair.

    Korean currency scale units (조원, 억원, 천만원, 백만원, 만원) are normalized
    to '억원' so cross-document values such as 1.2조원 and 12,000억원 compare equal.
    """
    raw_unit = str(unit or "").strip()
    if not raw_unit:
        return numeric_value, ""

    low = raw_unit.lower()
    if raw_unit in _CURRENCY_TO_EOK_FACTOR:
        factor = _CURRENCY_TO_EOK_FACTOR[raw_unit]
        if numeric_value is None:
            return None, "억원"
        return round(numeric_value * factor, 6), "억원"

    if raw_unit in _UNIT_CANONICAL_MAP:
        return numeric_value, _UNIT_CANONICAL_MAP[raw_unit]
    if low in _UNIT_CANONICAL_MAP:
        return numeric_value, _UNIT_CANONICAL_MAP[low]

    return numeric_value, raw_unit
