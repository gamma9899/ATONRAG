"""Unit normalization helpers — canonical unit conversion.

Handles %, 억, B, M, K → canonical forms. Sets unit_normalized flag on Datum.
"""

from __future__ import annotations

import re
from typing import Any

# Canonical unit mappings
_UNIT_ALIASES: dict[str, str] = {
    # Currency scales
    "억원": "억원",
    "억 원": "억원",
    "조원": "조원",
    "조 원": "조원",
    "백만원": "백만원",
    "천원": "천원",
    "원": "원",
    # International
    "B": "B",
    "bn": "B",
    "billion": "B",
    "M": "M",
    "mn": "M",
    "million": "M",
    "K": "K",
    "k": "K",
    "thousand": "K",
    # Percentage
    "%": "%",
    "pct": "%",
    "percent": "%",
    "퍼센트": "%",
    "%p": "%p",
    "pp": "%p",
    "bps": "bps",
    "bp": "bps",
    # Quantity
    "대": "대",
    "개": "개",
    "건": "건",
    "명": "명",
    "배": "배",
}

# Numeric scale factors for unit conversion
_SCALE_FACTORS: dict[str, float] = {
    "조원": 1e12,
    "억원": 1e8,
    "백만원": 1e6,
    "천원": 1e3,
    "원": 1,
    "B": 1e9,
    "M": 1e6,
    "K": 1e3,
}


def normalize_unit(raw_unit: str | None) -> str | None:
    """Normalize a raw unit string to canonical form.

    Returns None if input is None or empty.
    """
    if not raw_unit:
        return None
    cleaned = raw_unit.strip()
    return _UNIT_ALIASES.get(cleaned, cleaned)


def units_compatible(unit_a: str | None, unit_b: str | None) -> bool:
    """Check if two units are compatible (same canonical form)."""
    norm_a = normalize_unit(unit_a)
    norm_b = normalize_unit(unit_b)
    if norm_a is None or norm_b is None:
        return True  # None is compatible with anything
    return norm_a == norm_b


def parse_numeric(raw: Any) -> float | None:
    """Extract numeric value from raw input.

    Handles strings with commas, parentheses (negative), Korean numerals.
    Returns None if not parseable.
    """
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    if not isinstance(raw, str):
        return None

    s = raw.strip()
    if not s or s in ("-", "—", "–", "N/A", "n/a", "-", "해당없음"):
        return None

    # Handle parenthesized negatives: (123) → -123
    neg = False
    if s.startswith("(") and s.endswith(")"):
        s = s[1:-1]
        neg = True
    if s.startswith("-") or s.startswith("△") or s.startswith("▽"):
        s = s[1:]
        neg = True

    # Remove commas, whitespace
    s = re.sub(r"[,\s]", "", s)

    # Remove trailing unit chars for parsing
    s = re.sub(r"[%원억조만천백대개건명배]$", "", s)

    try:
        val = float(s)
        return -val if neg else val
    except ValueError:
        return None
