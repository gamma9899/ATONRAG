"""Debug dump — dev-only state serialization."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def dump_state(state: dict[str, Any], path: str | Path) -> None:
    """Dump full agent state to JSON for debugging.

    Dev-only — not used in production.
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)

    # Make JSON-serializable
    serializable = _make_serializable(state)
    p.write_text(json.dumps(serializable, ensure_ascii=False, indent=2), encoding="utf-8")


def _make_serializable(obj: Any) -> Any:
    """Recursively make object JSON-serializable."""
    if isinstance(obj, dict):
        return {str(k): _make_serializable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_make_serializable(v) for v in obj]
    if isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    return str(obj)
