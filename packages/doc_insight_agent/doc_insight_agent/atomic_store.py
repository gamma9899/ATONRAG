"""Atomic store — L2 prose chunk storage and retrieval.

§1.5 borrow: atomic prose store for L2.
§3.4: atomic_store is prose only — no structured grid data.

Wraps IndexDB prose_chunks for doc_insight_agent consumption.
"""

from __future__ import annotations

import hashlib
import logging
from typing import Any

logger = logging.getLogger(__name__)


class AtomicProseStore:
    """Prose chunk storage backed by IndexDB.

    Chunks are atomic text units (paragraphs, sentences) from documents.
    Used for L2 narrative slot filling — AFTER L1 structured extraction.
    """

    def __init__(self, index_db: Any) -> None:
        """Initialize with an IndexDB instance."""
        self._db = index_db

    def ingest(
        self,
        blocks: list[dict[str, Any]],
        *,
        source_path: str = "",
        source_tag: str = "",
        chunk_size: int = 500,
        chunk_overlap: int = 50,
    ) -> int:
        """Ingest text blocks into prose store.

        Splits blocks into chunks of ~chunk_size chars with overlap.
        Returns number of chunks ingested.

        Args:
            blocks: text blocks from normalize (type='text').
            source_path: originating file path.
            source_tag: manifest tag (e.g., 'transcript', 'narrative_only').
            chunk_size: target chunk size in characters.
            chunk_overlap: overlap between consecutive chunks.
        """
        chunks: list[dict[str, Any]] = []

        for block in blocks:
            if block.get("type") not in ("text", None):
                continue

            text = block.get("text", "") or block.get("content", "")
            if not text or not text.strip():
                continue

            page = block.get("page")
            block_id = block.get("id", "")

            # Split into chunks
            block_chunks = _split_text(text, chunk_size, chunk_overlap)
            for i, chunk_text in enumerate(block_chunks):
                cid = _chunk_id(source_path, block_id, i)
                chunks.append({
                    "chunk_id": cid,
                    "text": chunk_text,
                    "source_path": source_path,
                    "source_tag": source_tag,
                    "page": page,
                    "block_id": block_id,
                })

        if chunks:
            self._db.add_prose_chunks_batch(chunks)

        logger.debug("Ingested %d prose chunks from %s", len(chunks), source_path)
        return len(chunks)

    def query(
        self,
        query: str,
        *,
        limit: int = 5,
        source_tags: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """Query prose store for relevant chunks.

        Uses IndexDB keyword search with alias expansion.
        Returns chunks sorted by relevance.
        """
        results = self._db.search_prose(
            query, limit=limit, source_tags=source_tags,
        )
        return [
            {
                "chunk_id": r.get("chunk_id", ""),
                "text": r.get("text", ""),
                "source_path": r.get("source_path", ""),
                "source_tag": r.get("source_tag", ""),
                "page": r.get("page"),
                "score": r.get("score", 0),
                "anchor": f"prose:{r.get('chunk_id', '')}",
            }
            for r in results
        ]

    @property
    def size(self) -> int:
        """Total chunks in store."""
        return self._db.chunk_count()


def _split_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    """Split text into overlapping chunks.

    Tries to split at sentence boundaries for cleaner chunks.
    """
    if len(text) <= chunk_size:
        return [text.strip()] if text.strip() else []

    chunks: list[str] = []
    start = 0

    while start < len(text):
        end = start + chunk_size

        if end >= len(text):
            chunk = text[start:].strip()
            if chunk:
                chunks.append(chunk)
            break

        # Try to find a sentence boundary near the end
        boundary = _find_sentence_boundary(text, end, window=100)
        if boundary > start:
            end = boundary

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        # Move start with overlap
        start = end - overlap if end - overlap > start else end

    return chunks


def _find_sentence_boundary(text: str, pos: int, window: int = 100) -> int:
    """Find the nearest sentence boundary around position.

    Looks for period, question mark, exclamation, or newline.
    """
    search_start = max(0, pos - window)
    search_end = min(len(text), pos + window)
    segment = text[search_start:search_end]

    # Find sentence-ending characters closest to the center
    best = -1
    center = pos - search_start

    for i, ch in enumerate(segment):
        if ch in ".!?\n" and i <= center + 20:
            if best == -1 or abs(i - center) < abs(best - center):
                best = i

    if best >= 0:
        return search_start + best + 1

    return pos


def _chunk_id(source_path: str, block_id: str, index: int) -> str:
    """Generate deterministic chunk ID."""
    raw = f"{source_path}:{block_id}:{index}"
    return hashlib.md5(raw.encode()).hexdigest()[:12]


# Module-level convenience functions (backward-compatible with Phase A stub API)

_default_store: AtomicProseStore | None = None


def query_prose(
    query: str,
    *,
    limit: int = 5,
    index_db: Any = None,
) -> list[dict[str, Any]]:
    """Query atomic prose store.

    Convenience function. Requires index_db to be functional.
    """
    if index_db is None:
        return []
    store = AtomicProseStore(index_db)
    return store.query(query, limit=limit)


def ingest_prose(
    chunks: list[dict[str, Any]],
    *,
    index_db: Any = None,
    source_path: str = "",
    source_tag: str = "",
) -> int:
    """Ingest prose chunks into atomic store.

    Convenience function. Requires index_db.
    """
    if index_db is None:
        return 0
    store = AtomicProseStore(index_db)
    return store.ingest(chunks, source_path=source_path, source_tag=source_tag)
