"""Recon — corpus file inventory collection (§2.4 plan step 1).

collect_inventory scans file metadata WITHOUT reading body content.
"""

from __future__ import annotations

import os
from pathlib import Path

from doc_insight_agent.schema import FileState, coerce_file_state
from shared_doc_kit.types import sha1_16_file


def collect_inventory(corpus_files: list[dict]) -> list[FileState]:
    """Build FileState[] from manifest file entries.

    Reads only metadata (ext, size, tags) — NO body content.
    §2.4 plan step 1.
    """
    states: list[FileState] = []
    for entry in corpus_files:
        local_path = entry.get("local_path", "")
        rel_path = entry.get("rel_path", "")
        p = Path(local_path)

        sha = ""
        if p.exists():
            try:
                sha = sha1_16_file(p)
            except Exception:
                sha = ""

        state = coerce_file_state({
            "path": local_path,
            "rel_path": rel_path,
            "ext": p.suffix.lower() if p.suffix else "",
            "sha1_16": sha,
            "tags": entry.get("tags", []),
            "parsed_dir": entry.get("parsed_dir"),
            "n_blocks": 0,
            "passes": 0,
        })
        states.append(state)

    return states
