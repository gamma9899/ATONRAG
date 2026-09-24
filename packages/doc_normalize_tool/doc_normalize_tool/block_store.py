"""Block store — in-memory grid and text block storage.

Blocks are the normalized output of documents.
Grid blocks contain structured table data; text blocks are prose.
"""

from __future__ import annotations

from typing import Any


class BlockStore:
    """In-memory block storage for normalized document content.

    Blocks have:
        id: unique block identifier
        type: 'grid' | 'text'
        content/text: raw content
        headers: column headers (grid)
        rows: data rows (grid)
        page: source page number
        source_path: originating file
    """

    def __init__(self) -> None:
        self._blocks: dict[str, dict[str, Any]] = {}
        self._by_file: dict[str, list[str]] = {}

    def add(self, block: dict[str, Any]) -> None:
        """Add a block to the store."""
        bid = block.get("id", "")
        if not bid:
            bid = f"block_{len(self._blocks)}"
            block["id"] = bid

        self._blocks[bid] = block

        source = block.get("source_path", "")
        if source:
            self._by_file.setdefault(source, []).append(bid)

    def get(self, block_id: str) -> dict[str, Any] | None:
        """Get a block by ID."""
        return self._blocks.get(block_id)

    def get_by_file(self, source_path: str) -> list[dict[str, Any]]:
        """Get all blocks for a source file."""
        ids = self._by_file.get(source_path, [])
        return [self._blocks[bid] for bid in ids if bid in self._blocks]

    def get_grids(self, source_path: str | None = None) -> list[dict[str, Any]]:
        """Get all grid blocks, optionally filtered by source file."""
        blocks = self._blocks.values()
        if source_path:
            block_ids = self._by_file.get(source_path, [])
            blocks = [self._blocks[bid] for bid in block_ids if bid in self._blocks]

        return [b for b in blocks if b.get("type") in ("grid", "table")]

    def get_text_blocks(self, source_path: str | None = None) -> list[dict[str, Any]]:
        """Get all text blocks, optionally filtered by source file."""
        blocks = self._blocks.values()
        if source_path:
            block_ids = self._by_file.get(source_path, [])
            blocks = [self._blocks[bid] for bid in block_ids if bid in self._blocks]

        return [b for b in blocks if b.get("type") == "text"]

    def all_blocks(self) -> list[dict[str, Any]]:
        """Get all blocks."""
        return list(self._blocks.values())

    def file_paths(self) -> list[str]:
        """Get all source file paths."""
        return list(self._by_file.keys())

    @property
    def size(self) -> int:
        """Total number of blocks."""
        return len(self._blocks)

    def blocks_by_file_dict(self) -> dict[str, list[dict[str, Any]]]:
        """Return {file_path: [blocks]} dict for extract/lookup consumption."""
        result: dict[str, list[dict[str, Any]]] = {}
        for path, ids in self._by_file.items():
            result[path] = [self._blocks[bid] for bid in ids if bid in self._blocks]
        return result
