"""Ledger — DatumCache for accepted fact persistence (§2.4 prepare step 9).

scope=agent_id. Read/merge for lookup seed.
Controlled by DIA_WRITE_LEDGER.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from doc_insight_agent.schema import Datum


class DatumCache:
    """Scoped datum cache — persists accepted facts per agent_id.

    Used by lookup to seed extraction, reducing re-extraction on repeat queries.
    """

    def __init__(self, scope: str, cache_dir: str = "") -> None:
        self.scope = scope
        self._cache_dir = Path(cache_dir) if cache_dir else Path(".cache")
        self._data: dict[str, list[Datum]] = {}
        self._load()

    @property
    def _file_path(self) -> Path:
        return self._cache_dir / f"ledger_{self.scope}.jsonl"

    def _load(self) -> None:
        """Load existing ledger if present."""
        p = self._file_path
        if not p.exists():
            return
        try:
            for line in p.read_text(encoding="utf-8").strip().splitlines():
                if line.strip():
                    datum = json.loads(line)
                    slot_id = datum.get("slot_id", "")
                    self._data.setdefault(slot_id, []).append(datum)
        except (json.JSONDecodeError, OSError):
            pass

    def get(self, slot_id: str) -> list[Datum]:
        """Get cached datums for a slot."""
        return self._data.get(slot_id, [])

    def get_all(self) -> dict[str, list[Datum]]:
        """Get all cached datums."""
        return dict(self._data)

    def put(self, datum: Datum) -> None:
        """Add a datum to the cache."""
        slot_id = datum.get("slot_id", "")
        self._data.setdefault(slot_id, []).append(datum)

    def merge(self, accepted: dict[str, list[Datum]]) -> None:
        """Merge accepted datums into cache."""
        for slot_id, datums in accepted.items():
            for d in datums:
                self.put(d)

    def write(self) -> None:
        """Persist cache to disk as JSONL."""
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        lines = []
        for datums in self._data.values():
            for d in datums:
                lines.append(json.dumps(d, ensure_ascii=False))
        self._file_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def clear(self) -> None:
        """Clear in-memory cache."""
        self._data.clear()
