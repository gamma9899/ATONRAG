"""PDF split parse — handles large PDF decomposition and chunk merging.

§3.2: Split parse triggers on page count / file size thresholds.
Ingest executes split parse; downstream normalize sees a merged single artifact.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Defaults from §3.2 and §9.2
DEFAULT_SPLIT_MAX_PAGES = 80
DEFAULT_SPLIT_MAX_MB = 8.0
DEFAULT_SPLIT_CHUNK_PAGES = 50
DEFAULT_SPLIT_OVERLAP_PAGES = 2


def get_split_config() -> dict[str, Any]:
    """Load split configuration from environment variables."""
    return {
        "max_pages": int(os.environ.get("DOCLING_SPLIT_MAX_PAGES", DEFAULT_SPLIT_MAX_PAGES)),
        "max_mb": float(os.environ.get("DOCLING_SPLIT_MAX_MB", DEFAULT_SPLIT_MAX_MB)),
        "chunk_pages": int(os.environ.get("DOCLING_SPLIT_CHUNK_PAGES", DEFAULT_SPLIT_CHUNK_PAGES)),
        "overlap_pages": int(os.environ.get("DOCLING_SPLIT_OVERLAP_PAGES", DEFAULT_SPLIT_OVERLAP_PAGES)),
    }


def pdf_stats(path: str | Path) -> dict[str, Any]:
    """Extract statistics from a PDF file."""
    p = Path(path)
    if not p.exists():
        return {
            "pages": 0,
            "size_bytes": 0,
            "size_mb": 0.0,
            "is_encrypted": False,
            "exists": False,
        }

    size_bytes = p.stat().st_size
    size_mb = size_bytes / (1024 * 1024)

    pages = 0
    is_encrypted = False

    try:
        from pypdf import PdfReader
        reader = PdfReader(str(p))
        is_encrypted = reader.is_encrypted
        if not is_encrypted:
            pages = len(reader.pages)
    except Exception as e:
        logger.warning("Could not inspect PDF %s with pypdf: %s", p, e)

    return {
        "pages": pages,
        "size_bytes": size_bytes,
        "size_mb": round(size_mb, 2),
        "is_encrypted": is_encrypted,
        "exists": True,
    }


def should_split_pdf(
    pages: int,
    size_bytes: int,
    *,
    max_pages: int | None = None,
    max_mb: float | None = None,
) -> bool:
    """Determine if a PDF should be split into multiple parse jobs (§3.2)."""
    cfg = get_split_config()
    limit_pages = max_pages if max_pages is not None else cfg["max_pages"]
    limit_mb = max_mb if max_mb is not None else cfg["max_mb"]

    size_mb = size_bytes / (1024 * 1024)

    if pages > limit_pages:
        return True
    if size_mb > limit_mb:
        return True
    return False


def build_split_ranges(
    n_pages: int,
    chunk_pages: int = DEFAULT_SPLIT_CHUNK_PAGES,
    overlap_pages: int = DEFAULT_SPLIT_OVERLAP_PAGES,
) -> list[tuple[int, int]]:
    """Build 0-based [start_page, end_page) ranges with overlap (§3.2 Step 5a).

    Example for 120 pages, chunk 50, overlap 2:
    [(0, 50), (48, 98), (96, 120)]
    """
    if n_pages <= 0:
        return []

    if chunk_pages <= 0:
        chunk_pages = DEFAULT_SPLIT_CHUNK_PAGES
    if overlap_pages < 0:
        overlap_pages = 0
    if overlap_pages >= chunk_pages:
        overlap_pages = max(0, chunk_pages - 1)

    step = chunk_pages - overlap_pages
    ranges: list[tuple[int, int]] = []
    start = 0

    while start < n_pages:
        end = min(start + chunk_pages, n_pages)
        ranges.append((start, end))
        if end >= n_pages:
            break
        start += step

    return ranges


def slice_pdf(
    src_path: str | Path,
    start_page: int,
    end_page: int,
    out_path: str | Path,
) -> Path:
    """Slice a PDF from start_page to end_page (0-based) into out_path."""
    from pypdf import PdfReader, PdfWriter

    src = Path(src_path)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    reader = PdfReader(str(src))
    writer = PdfWriter()

    total_pages = len(reader.pages)
    valid_start = max(0, start_page)
    valid_end = min(end_page, total_pages)

    for p in range(valid_start, valid_end):
        writer.add_page(reader.pages[p])

    with open(out, "wb") as f:
        writer.write(f)

    return out


def merge_split_chunks(
    chunks_records: list[list[dict[str, Any]]],
    split_ranges: list[tuple[int, int]],
) -> list[dict[str, Any]]:
    """Merge parsed chunk outputs, adjusting page offsets and deduplicating (§3.2 Step 5d).

    Args:
        chunks_records: list of block lists for each split chunk.
        split_ranges: corresponding (start_page, end_page) for each chunk.

    Returns:
        Merged block list with adjusted page numbers and duplicate overlap blocks pruned.
    """
    merged: list[dict[str, Any]] = []
    seen_fingerprints: set[str] = set()

    for idx, (blocks, (start_page, _)) in enumerate(zip(chunks_records, split_ranges)):
        for b in blocks:
            item = dict(b)
            # Adjust page offset
            orig_page = item.get("page")
            if orig_page is not None:
                item["page"] = orig_page + start_page

            # Create block fingerprint for deduplication
            b_type = item.get("type", "text")
            b_page = item.get("page", 0)

            if b_type == "grid":
                content_sig = json.dumps(item.get("headers", []), sort_keys=True) + ":" + str(len(item.get("rows", [])))
            else:
                text_content = item.get("text", "") or item.get("content", "")
                content_sig = hashlib.md5(text_content.strip().encode("utf-8")).hexdigest()

            fingerprint = f"{b_type}:{b_page}:{content_sig}"

            if fingerprint in seen_fingerprints:
                continue

            seen_fingerprints.add(fingerprint)
            merged.append(item)

    return merged
