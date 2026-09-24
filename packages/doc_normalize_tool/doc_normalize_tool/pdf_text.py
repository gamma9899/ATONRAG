"""PDF text extraction fallback — pypdf based.

Used when Docling is unavailable or DIA_NORMALIZE_LIVE=0.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def extract_pdf_text(path: str | Path) -> list[dict[str, Any]]:
    """Extract text from PDF pages using pypdf.

    Returns list of text blocks with page numbers.
    """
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
    except ImportError:
        logger.error("pypdf not installed")
        return []
    except Exception as e:
        logger.warning("PDF extraction failed: %s", e)
        return []


def pdf_page_count(path: str | Path) -> int:
    """Get PDF page count without full extraction."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return len(reader.pages)
    except Exception:
        return 0
