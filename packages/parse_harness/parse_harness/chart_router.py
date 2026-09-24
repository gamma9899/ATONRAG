"""Chart router & structurer — chart-heavy PDF quality routing.

§3.2 Step 6: chart_router / chart_structurer (optional) — incomplete series → repair or route B.
§3.3: Tenant-agnostic chart/VLM assistance.
"""

from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)


def route_chart_blocks(blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Inspect blocks and route/repair chart and visual elements.

    Identifies:
        - Image blocks or caption blocks with chart cues
        - Incomplete time-series data
    Applies route tagging ('route_a_direct' or 'route_b_structurer').
    """
    routed: list[dict[str, Any]] = []

    for block in blocks:
        b = dict(block)
        b_type = b.get("type")

        if b_type == "grid":
            # Check for incomplete series in grid
            headers = b.get("headers", [])
            rows = b.get("rows", [])
            if _is_incomplete_series(headers, rows):
                b["chart_route"] = "route_b_structurer"
                b["series_issue"] = "missing_data_points"
            else:
                b["chart_route"] = "route_a_direct"
        elif b_type in ("image", "figure", "chart"):
            b["chart_route"] = "route_b_structurer"
        else:
            text = b.get("text", "")
            if _looks_like_chart_caption(text):
                b["chart_cue"] = True

        routed.append(b)

    return routed


def _is_incomplete_series(headers: list[str], rows: list[dict[str, Any]]) -> bool:
    """Check if grid has empty values in critical cells."""
    if not rows:
        return True
    empty_cells = 0
    total_cells = len(rows) * len(headers)
    if total_cells == 0:
        return True

    for r in rows:
        for h in headers:
            v = str(r.get(h, "")).strip()
            if not v or v in ("-", "N/A", "null"):
                empty_cells += 1

    return (empty_cells / total_cells) > 0.6


def _looks_like_chart_caption(text: str) -> bool:
    """Detect if text line is a chart or graph caption."""
    patterns = [
        r"\[그림\s*\d+\]",
        r"\[차트\s*\d+\]",
        r"\[도표\s*\d+\]",
        r"Figure\s*\d+[:.]",
        r"Chart\s*\d+[:.]",
    ]
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)
