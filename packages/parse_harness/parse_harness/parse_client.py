"""Parse client — Docling parser wrapper with high-fidelity local fallback.

Generates parsed directory with chunks.jsonl and document.md.
Downstream doc_normalize_tool consumes this directory as a cache.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any

from parse_harness.pdf_split_parse import (
    build_split_ranges,
    merge_split_chunks,
    pdf_stats,
    should_split_pdf,
    slice_pdf,
)

logger = logging.getLogger(__name__)


def parse_pdf_to_dir(
    pdf_path: str | Path,
    output_dir: str | Path,
    *,
    split_if_large: bool = True,
    max_pages: int | None = None,
    max_mb: float | None = None,
) -> Path:
    """Parse a PDF into a standardized parsed/ directory.

    Emits:
        - chunks.jsonl: Line-delimited JSON blocks (grid and text).
        - document.md: Reconstructed full markdown view.
        - job.json: Parsing metadata sidecar.

    Args:
        pdf_path: Path to source PDF.
        output_dir: Directory where parsed artifacts are stored.
        split_if_large: If True, automatically split large PDFs per §3.2.
        max_pages: Optional override for page count threshold.
        max_mb: Optional override for file size threshold.

    Returns:
        Path to output_dir containing parsed artifacts.
    """
    pdf = Path(pdf_path)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    stats = pdf_stats(pdf)
    pages = stats.get("pages", 0)
    size_bytes = stats.get("size_bytes", 0)

    if split_if_large and should_split_pdf(pages, size_bytes, max_pages=max_pages, max_mb=max_mb):
        logger.info("PDF %s exceeds threshold (pages=%d, size=%d bytes); splitting...", pdf.name, pages, size_bytes)
        blocks = _parse_split_pdf(pdf, out, pages)
    else:
        blocks = _parse_single_pdf(pdf)

    # Write merged artifacts
    jsonl_path = out / "chunks.jsonl"
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for b in blocks:
            f.write(json.dumps(b, ensure_ascii=False) + "\n")

    md_path = out / "document.md"
    md_content = _blocks_to_markdown(blocks)
    md_path.write_text(md_content, encoding="utf-8")

    # Sidecar job metadata (§3.2 Step 5e)
    n_grid = sum(1 for b in blocks if b.get("type") == "grid")
    n_text = sum(1 for b in blocks if b.get("type") == "text")

    job_info = {
        "source_path": str(pdf),
        "pages": pages,
        "size_bytes": size_bytes,
        "n_blocks": len(blocks),
        "n_grid": n_grid,
        "n_text": n_text,
        "split_applied": split_if_large and should_split_pdf(pages, size_bytes, max_pages=max_pages, max_mb=max_mb),
    }
    (out / "job.json").write_text(json.dumps(job_info, indent=2, ensure_ascii=False), encoding="utf-8")

    return out


def _parse_single_pdf(pdf_path: Path) -> list[dict[str, Any]]:
    """Parse single PDF, trying docling first, falling back to structured pypdf."""
    try:
        from docling.document_converter import DocumentConverter
        converter = DocumentConverter()
        conv_result = converter.convert(str(pdf_path))
        doc = conv_result.document
        return _docling_doc_to_blocks(doc)
    except Exception as e:
        logger.debug("Docling parser unavailable or failed (%s); using built-in extractor", e)
        return _fallback_pdf_to_blocks(pdf_path)


def _parse_split_pdf(pdf_path: Path, output_dir: Path, total_pages: int) -> list[dict[str, Any]]:
    """Slice PDF, parse each chunk, and merge results (§3.2 Step 5)."""
    ranges = build_split_ranges(total_pages)
    chunk_records: list[list[dict[str, Any]]] = []
    tmp_slices_dir = output_dir / ".slices"
    tmp_slices_dir.mkdir(parents=True, exist_ok=True)

    for i, (start_page, end_page) in enumerate(ranges):
        slice_file = tmp_slices_dir / f"chunk_{i:02d}_{start_page}_{end_page}.pdf"
        slice_pdf(pdf_path, start_page, end_page, slice_file)
        chunk_blocks = _parse_single_pdf(slice_file)
        chunk_records.append(chunk_blocks)

    return merge_split_chunks(chunk_records, ranges)


def _docling_doc_to_blocks(doc: Any) -> list[dict[str, Any]]:
    """Convert Docling Document model into SIGA-RAG grid/text blocks."""
    blocks: list[dict[str, Any]] = []

    # Export tables
    if hasattr(doc, "tables"):
        for i, table in enumerate(doc.tables):
            df = table.export_to_dataframe() if hasattr(table, "export_to_dataframe") else None
            if df is not None and not df.empty:
                headers = [str(c) for c in df.columns]
                rows = [dict(zip(headers, [str(val) if val is not None else "" for val in r])) for r in df.values]
                page = getattr(table, "page_no", 0)
                blocks.append({
                    "id": f"grid_{i}",
                    "type": "grid",
                    "headers": headers,
                    "rows": rows,
                    "page": page,
                })

    # Export texts
    if hasattr(doc, "texts"):
        for i, text_item in enumerate(doc.texts):
            content = getattr(text_item, "text", "")
            page = getattr(text_item, "page_no", 0)
            if content and content.strip():
                blocks.append({
                    "id": f"text_{i}",
                    "type": "text",
                    "text": content.strip(),
                    "page": page,
                })

    return blocks


def _fallback_pdf_to_blocks(pdf_path: Path) -> list[dict[str, Any]]:
    """Built-in structured extractor using pypdf + tabular line parsing."""
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    blocks: list[dict[str, Any]] = []
    block_seq = 0

    for page_idx, page in enumerate(reader.pages):
        raw_text = page.extract_text() or ""
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

        current_text_lines: list[str] = []
        table_lines: list[str] = []

        def flush_text() -> None:
            nonlocal block_seq
            if current_text_lines:
                combined = " ".join(current_text_lines)
                blocks.append({
                    "id": f"block_{block_seq}",
                    "type": "text",
                    "text": combined,
                    "page": page_idx,
                })
                block_seq += 1
                current_text_lines.clear()

        def flush_table() -> None:
            nonlocal block_seq
            if len(table_lines) >= 2:
                grid = _parse_table_lines(table_lines, page_idx)
                if grid:
                    grid["id"] = f"block_{block_seq}"
                    blocks.append(grid)
                    block_seq += 1
                    table_lines.clear()
                    return
            # If not parsed as valid grid, fold back into text
            current_text_lines.extend(table_lines)
            table_lines.clear()

        for line in lines:
            if _is_table_line(line):
                flush_text()
                table_lines.append(line)
            else:
                if table_lines:
                    flush_table()
                current_text_lines.append(line)

        if table_lines:
            flush_table()
        flush_text()

    return blocks


def _is_table_line(line: str) -> bool:
    """Detect if a text line resembles a tabular row."""
    # Delimiter-based table (markdown / pipe / tab / comma-aligned)
    if "|" in line and line.count("|") >= 2:
        return True
    if "\t" in line and line.count("\t") >= 2:
        return True

    # Multi-column space alignment (e.g. "매출액    1,234    1,100    12.2%")
    cols = re.split(r"\s{2,}|\t+", line.strip())
    if len(cols) >= 3:
        # Check if at least one column looks numeric or percentage
        num_count = sum(1 for c in cols if re.search(r"\d", c))
        if num_count >= 1:
            return True

    return False


def _parse_table_lines(lines: list[str], page: int) -> dict[str, Any] | None:
    """Parse list of table lines into a grid block."""
    parsed_rows: list[list[str]] = []

    for line in lines:
        if "|" in line:
            parts = [p.strip() for p in line.split("|")]
            # Strip empty leading/trailing pipes if present
            if parts and not parts[0]:
                parts.pop(0)
            if parts and not parts[-1]:
                parts.pop()
            # Ignore markdown separator line (e.g. |---|---|)
            if all(re.match(r"^[-:]+$", p) for p in parts if p):
                continue
            if parts:
                parsed_rows.append(parts)
        elif "\t" in line:
            parts = [p.strip() for p in line.split("\t") if p.strip()]
            if parts:
                parsed_rows.append(parts)
        else:
            parts = [p.strip() for p in re.split(r"\s{2,}", line) if p.strip()]
            if parts:
                parsed_rows.append(parts)

    if len(parsed_rows) < 2:
        return None

    headers = parsed_rows[0]
    data_rows = []

    for r in parsed_rows[1:]:
        # Align column count
        row_dict = {}
        for idx, h in enumerate(headers):
            val = r[idx] if idx < len(r) else ""
            row_dict[h] = val
        data_rows.append(row_dict)

    return {
        "type": "grid",
        "headers": headers,
        "rows": data_rows,
        "page": page,
    }


def _blocks_to_markdown(blocks: list[dict[str, Any]]) -> str:
    """Reconstruct document markdown representation from blocks."""
    lines: list[str] = []
    for b in blocks:
        if b.get("type") == "grid":
            headers = b.get("headers", [])
            rows = b.get("rows", [])
            if headers:
                lines.append("| " + " | ".join(headers) + " |")
                lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
                for r in rows:
                    lines.append("| " + " | ".join(str(r.get(h, "")) for h in headers) + " |")
                lines.append("")
        else:
            text = b.get("text", "") or b.get("content", "")
            if text:
                lines.append(text)
                lines.append("")
    return "\n".join(lines)
