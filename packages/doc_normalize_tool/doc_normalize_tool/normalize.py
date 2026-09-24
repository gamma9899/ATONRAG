"""Normalize — cache-first document normalization.

PDF/xlsx/html → blocks (grid + text) + optional document.md.
Cache key: content hash + parser version.
"""

from __future__ import annotations

import csv
import io
import json
import logging
from pathlib import Path
from typing import Any

from doc_normalize_tool.block_store import BlockStore
from shared_doc_kit.types import ensure_dir, sha1_16_file

logger = logging.getLogger(__name__)

PARSER_VERSION = "1"


def normalize_file(
    path: str | Path,
    *,
    cache_dir: str | Path = ".cache/normalize",
    tags: list[str] | None = None,
    parsed_dir: str | None = None,
) -> list[dict[str, Any]]:
    """Normalize a file into blocks (grid + text).

    Cache-first: if cache exists for content hash + parser version, use it.

    Returns list of blocks suitable for BlockStore.add().
    """
    p = Path(path)
    if not p.exists():
        logger.warning("File not found: %s", path)
        return []

    ext = p.suffix.lower()
    content_hash = sha1_16_file(p)
    cache_key = f"{content_hash}_{PARSER_VERSION}"

    # Check cache
    c_dir = ensure_dir(Path(cache_dir))
    cache_file = c_dir / f"{cache_key}.json"

    if cache_file.exists():
        try:
            blocks = json.loads(cache_file.read_text(encoding="utf-8"))
            logger.debug("Cache hit for %s", p.name)
            return blocks
        except (json.JSONDecodeError, OSError):
            pass

    # Parse based on extension
    blocks: list[dict[str, Any]] = []

    if ext in (".xlsx", ".xls", ".csv", ".tsv"):
        blocks = _normalize_spreadsheet(p, ext)
    elif ext == ".pdf":
        blocks = _normalize_pdf(p, parsed_dir=parsed_dir)
    elif ext in (".html", ".htm"):
        blocks = _normalize_html(p)
    elif ext in (".md", ".txt", ".json", ".jsonl"):
        blocks = _normalize_text(p)
    else:
        blocks = _normalize_text(p)

    # Tag all blocks
    source_path = str(p)
    for i, b in enumerate(blocks):
        b.setdefault("id", f"{content_hash}_{i}")
        b["source_path"] = source_path
        b["source_tags"] = tags or []

    # Write cache
    try:
        cache_file.write_text(json.dumps(blocks, ensure_ascii=False), encoding="utf-8")
    except OSError as e:
        logger.warning("Could not write cache: %s", e)

    return blocks


def _normalize_spreadsheet(path: Path, ext: str) -> list[dict[str, Any]]:
    """Normalize spreadsheet to grid blocks."""
    blocks: list[dict[str, Any]] = []

    if ext == ".csv":
        text = path.read_text(encoding="utf-8", errors="replace")
        reader = csv.reader(io.StringIO(text))
        rows = list(reader)
        if rows:
            headers = rows[0]
            data_rows = [dict(zip(headers, r)) for r in rows[1:]]
            blocks.append({
                "type": "grid",
                "headers": headers,
                "rows": data_rows,
                "page": 0,
            })
    elif ext == ".tsv":
        text = path.read_text(encoding="utf-8", errors="replace")
        reader = csv.reader(io.StringIO(text), delimiter="\t")
        rows = list(reader)
        if rows:
            headers = rows[0]
            data_rows = [dict(zip(headers, r)) for r in rows[1:]]
            blocks.append({
                "type": "grid",
                "headers": headers,
                "rows": data_rows,
                "page": 0,
            })
    else:
        # .xlsx — try openpyxl, fall back to text
        try:
            import openpyxl
            wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                rows = list(ws.iter_rows(values_only=True))
                if rows:
                    headers = [str(c) if c else "" for c in rows[0]]
                    data_rows = [dict(zip(headers, [str(c) if c is not None else "" for c in r])) for r in rows[1:]]
                    blocks.append({
                        "type": "grid",
                        "headers": headers,
                        "rows": data_rows,
                        "page": 0,
                        "sheet": sheet_name,
                    })
            wb.close()
        except ImportError:
            logger.warning("openpyxl not available, treating xlsx as binary")
            blocks.append({
                "type": "text",
                "text": f"[Binary spreadsheet: {path.name}]",
            })

    return blocks


def _normalize_pdf(
    path: Path,
    *,
    parsed_dir: str | None = None,
) -> list[dict[str, Any]]:
    """Normalize PDF to blocks.

    If parsed_dir exists (from Docling/ingest), use pre-parsed jsonl.
    Otherwise fall back to pypdf text extraction.
    """
    if parsed_dir:
        return _load_parsed_dir(parsed_dir, str(path))

    return _pdf_text_fallback(path)


def _load_parsed_dir(parsed_dir: str, source_path: str) -> list[dict[str, Any]]:
    """Load pre-parsed blocks from Docling output directory."""
    blocks: list[dict[str, Any]] = []
    pd = Path(parsed_dir)

    # Look for HRC jsonl
    for jsonl_file in sorted(pd.glob("*.jsonl")):
        try:
            for line in jsonl_file.read_text(encoding="utf-8").strip().splitlines():
                if line.strip():
                    block = json.loads(line)
                    block["source_path"] = source_path
                    blocks.append(block)
        except (json.JSONDecodeError, OSError) as e:
            logger.warning("Error reading %s: %s", jsonl_file, e)

    # Look for markdown
    for md_file in pd.glob("*.md"):
        text = md_file.read_text(encoding="utf-8", errors="replace")
        if text.strip():
            blocks.append({
                "type": "text",
                "text": text,
                "source_path": source_path,
            })

    return blocks


def _pdf_text_fallback(path: Path) -> list[dict[str, Any]]:
    """Extract text from PDF using pypdf (fallback)."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        blocks: list[dict[str, Any]] = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                blocks.append({
                    "type": "text",
                    "text": text,
                    "page": i,
                })
        return blocks
    except Exception as e:
        logger.warning("PDF text extraction failed for %s: %s", path, e)
        return [{"type": "text", "text": f"[PDF extraction failed: {path.name}]"}]


def _normalize_html(path: Path) -> list[dict[str, Any]]:
    """Normalize HTML to text blocks (simple extraction)."""
    import re
    text = path.read_text(encoding="utf-8", errors="replace")
    # Strip HTML tags
    clean = re.sub(r"<[^>]+>", " ", text)
    clean = re.sub(r"\s+", " ", clean).strip()
    if clean:
        return [{"type": "text", "text": clean}]
    return []


def _normalize_text(path: Path) -> list[dict[str, Any]]:
    """Normalize text/markdown files."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.strip():
        return [{"type": "text", "text": text}]
    return []
