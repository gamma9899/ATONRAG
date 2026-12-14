"""Normalize — cache-first format-agnostic document normalization.

Supports PDF, xlsx/xls/csv/tsv, pptx, docx, sqlite/db, parquet (optional pyarrow), html, md/txt.
Normalizes all documents into structured `grid`, `table_meta`, and `text` blocks.
"""

from __future__ import annotations

import csv
import io
import json
import logging
import re
import sqlite3
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from shared_doc_kit.types import ensure_dir, sha1_16_file

logger = logging.getLogger(__name__)

PARSER_VERSION = "2"
DEFAULT_TABLE_ROW_THRESHOLD = 50


def normalize_file(
    path: str | Path,
    *,
    cache_dir: str | Path = ".cache/normalize",
    tags: list[str] | None = None,
    parsed_dir: str | None = None,
) -> list[dict[str, Any]]:
    """Normalize a file into blocks (grid, table_meta, text).

    Cache-first: if cache exists for content hash + parser version, use it.
    """
    p = Path(path)
    if not p.exists():
        logger.warning("File not found: %s", path)
        return []

    ext = p.suffix.lower()
    content_hash = sha1_16_file(p)
    cache_key = f"{content_hash}_{PARSER_VERSION}"

    c_dir = ensure_dir(Path(cache_dir))
    cache_file = c_dir / f"{cache_key}.json"

    if cache_file.exists():
        try:
            blocks = json.loads(cache_file.read_text(encoding="utf-8"))
            logger.debug("Cache hit for %s", p.name)
            return blocks
        except (json.JSONDecodeError, OSError):
            pass

    blocks: list[dict[str, Any]] = []

    if ext in (".xlsx", ".xls", ".csv", ".tsv"):
        blocks = _normalize_spreadsheet(p, ext)
    elif ext == ".pdf":
        blocks = _normalize_pdf(p, parsed_dir=parsed_dir)
    elif ext == ".pptx":
        blocks = _normalize_pptx(p)
    elif ext == ".docx":
        blocks = _normalize_docx(p)
    elif ext in (".sqlite", ".sqlite3", ".db"):
        blocks = _normalize_sqlite(p)
    elif ext == ".parquet":
        blocks = _normalize_parquet(p)
    elif ext in (".html", ".htm"):
        blocks = _normalize_html(p)
    elif ext in (".md", ".txt", ".json", ".jsonl"):
        blocks = _normalize_text(p)
    else:
        blocks = _normalize_text(p)

    source_path = str(p)
    for i, b in enumerate(blocks):
        b.setdefault("id", f"{content_hash}_{i}")
        b["source_path"] = source_path
        b["source_tags"] = tags or []

    try:
        cache_file.write_text(json.dumps(blocks, ensure_ascii=False), encoding="utf-8")
    except OSError as e:
        logger.warning("Could not write cache: %s", e)

    return blocks


def _make_grid_block(
    headers: list[str],
    data_rows: list[dict[str, Any]],
    *,
    page: int = 0,
    loc: str = "",
    sheet: str | None = None,
    query_ref: str = "",
) -> dict[str, Any]:
    block: dict[str, Any] = {
        "type": "grid",
        "headers": headers,
        "rows": data_rows,
        "page": page,
        "row_count": len(data_rows),
        "large_table": len(data_rows) > DEFAULT_TABLE_ROW_THRESHOLD,
    }
    if loc:
        block["loc"] = loc
    if sheet:
        block["sheet"] = sheet
    if query_ref:
        block["query_ref"] = query_ref
    return block


def _normalize_spreadsheet(path: Path, ext: str) -> list[dict[str, Any]]:
    """Normalize CSV, TSV, and XLSX spreadsheets to grid blocks."""
    blocks: list[dict[str, Any]] = []

    if ext in (".csv", ".tsv"):
        delimiter = "\t" if ext == ".tsv" else ","
        text = path.read_text(encoding="utf-8", errors="replace")
        reader = csv.reader(io.StringIO(text), delimiter=delimiter)
        rows = list(reader)
        if rows:
            headers = rows[0]
            data_rows = [dict(zip(headers, r)) for r in rows[1:]]
            blocks.append(
                _make_grid_block(
                    headers,
                    data_rows,
                    page=0,
                    loc="sheet_1",
                    query_ref=f"csv://{path.resolve()}",
                )
            )
    else:
        try:
            import openpyxl

            wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
            for idx, sheet_name in enumerate(wb.sheetnames, start=1):
                ws = wb[sheet_name]
                rows = list(ws.iter_rows(values_only=True))
                if rows:
                    headers = [str(c) if c else "" for c in rows[0]]
                    data_rows = [
                        dict(zip(headers, [str(c) if c is not None else "" for c in r]))
                        for r in rows[1:]
                    ]
                    blocks.append(
                        _make_grid_block(
                            headers,
                            data_rows,
                            page=0,
                            loc=f"sheet_{idx}:{sheet_name}",
                            sheet=sheet_name,
                        )
                    )
            wb.close()
        except ImportError:
            blocks = _parse_xlsx_ooxml(path)

    return blocks


def _parse_xlsx_ooxml(path: Path) -> list[dict[str, Any]]:
    """Pure-stdlib OOXML parser for .xlsx files when openpyxl is not installed."""
    blocks: list[dict[str, Any]] = []
    ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    try:
        with zipfile.ZipFile(path, "r") as zf:
            shared_strings: list[str] = []
            if "xl/sharedStrings.xml" in zf.namelist():
                ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
                for si in ss_root.findall(".//main:si", ns):
                    parts = [t.text or "" for t in si.findall(".//main:t", ns)]
                    shared_strings.append("".join(parts))

            sheet_names: list[str] = []
            if "xl/workbook.xml" in zf.namelist():
                wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
                for sh in wb_root.findall(".//main:sheet", ns):
                    sheet_names.append(sh.attrib.get("name", f"Sheet{len(sheet_names) + 1}"))

            sheet_files = sorted(
                name
                for name in zf.namelist()
                if name.startswith("xl/worksheets/sheet") and name.endswith(".xml")
            )
            for idx, sf in enumerate(sheet_files):
                root = ET.fromstring(zf.read(sf))
                rows_list: list[list[str]] = []
                for row_el in root.findall(".//main:row", ns):
                    row_vals: list[str] = []
                    for c_el in row_el.findall("main:c", ns):
                        c_type = c_el.attrib.get("t", "")
                        if c_type == "inlineStr":
                            texts = [t.text or "" for t in c_el.findall(".//main:t", ns)]
                            val = "".join(texts)
                        elif c_type == "s":
                            v_el = c_el.find("main:v", ns)
                            if v_el is not None and v_el.text is not None:
                                s_idx = int(v_el.text)
                                val = shared_strings[s_idx] if s_idx < len(shared_strings) else ""
                            else:
                                val = ""
                        else:
                            v_el = c_el.find("main:v", ns)
                            val = v_el.text if (v_el is not None and v_el.text is not None) else ""
                        row_vals.append(val)
                    if any(v.strip() for v in row_vals):
                        rows_list.append(row_vals)

                if rows_list:
                    headers = rows_list[0]
                    data_rows = [dict(zip(headers, r)) for r in rows_list[1:]]
                    s_name = sheet_names[idx] if idx < len(sheet_names) else f"Sheet{idx + 1}"
                    blocks.append(
                        _make_grid_block(
                            headers,
                            data_rows,
                            page=idx,
                            loc=f"sheet_{idx + 1}:{s_name}",
                            sheet=s_name,
                        )
                    )
    except Exception as e:
        logger.warning("OOXML xlsx parse failed for %s: %s", path, e)
        blocks.append({"type": "text", "text": f"[Binary spreadsheet: {path.name}]"})
    return blocks


def _normalize_pptx(path: Path) -> list[dict[str, Any]]:
    """Pure-stdlib OOXML parser for .pptx files extracting tables (<a:tbl>) and text."""
    blocks: list[dict[str, Any]] = []
    a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    p_ns = "http://schemas.openxmlformats.org/presentationml/2006/main"
    try:
        with zipfile.ZipFile(path, "r") as zf:
            slide_files = sorted(
                (
                    name
                    for name in zf.namelist()
                    if re.match(r"ppt/slides/slide\d+\.xml$", name)
                ),
                key=lambda s: int(re.search(r"slide(\d+)\.xml$", s).group(1)),  # type: ignore[union-attr]
            )
            for s_name in slide_files:
                slide_num = int(re.search(r"slide(\d+)\.xml$", s_name).group(1))  # type: ignore[union-attr]
                root = ET.fromstring(zf.read(s_name))

                # Extract tables first
                tables = root.findall(f".//{{{a_ns}}}tbl")
                for t_idx, tbl in enumerate(tables, start=1):
                    raw_rows: list[list[str]] = []
                    for tr in tbl.findall(f"{{{a_ns}}}tr"):
                        cells: list[str] = []
                        for tc in tr.findall(f"{{{a_ns}}}tc"):
                            cell_texts = [
                                t.text.strip()
                                for t in tc.findall(f".//{{{a_ns}}}t")
                                if t.text and t.text.strip()
                            ]
                            cells.append(" ".join(cell_texts))
                        if any(cells):
                            raw_rows.append(cells)
                    if len(raw_rows) >= 2:
                        headers = raw_rows[0]
                        data_rows = [dict(zip(headers, r)) for r in raw_rows[1:]]
                        blocks.append(
                            _make_grid_block(
                                headers,
                                data_rows,
                                page=slide_num,
                                loc=f"slide_{slide_num}/table_{t_idx}",
                            )
                        )

                # Extract paragraphs outside graphicFrame tables
                para_texts: list[str] = []
                for sp in root.findall(f".//{{{p_ns}}}sp"):
                    for p_el in sp.findall(f".//{{{a_ns}}}p"):
                        line = "".join(t.text or "" for t in p_el.findall(f".//{{{a_ns}}}t")).strip()
                        if line:
                            para_texts.append(line)
                if para_texts:
                    blocks.append(
                        {
                            "type": "text",
                            "text": "\n".join(para_texts),
                            "page": slide_num,
                            "loc": f"slide_{slide_num}",
                        }
                    )
    except Exception as e:
        logger.warning("PPTX parse failed for %s: %s", path, e)
        blocks.append({"type": "text", "text": f"[PPTX extraction failed: {path.name}]"})
    return blocks


def _normalize_docx(path: Path) -> list[dict[str, Any]]:
    """Pure-stdlib OOXML parser for .docx files extracting tables (<w:tbl>) and paragraphs."""
    blocks: list[dict[str, Any]] = []
    w_ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    try:
        with zipfile.ZipFile(path, "r") as zf:
            if "word/document.xml" not in zf.namelist():
                return []
            root = ET.fromstring(zf.read("word/document.xml"))
            body = root.find(f"{{{w_ns}}}body")
            if body is None:
                return []

            para_buf: list[str] = []
            tbl_idx = 0
            para_idx = 0
            for child in body:
                tag = child.tag.split("}")[-1]
                if tag == "p":
                    txt = "".join(t.text or "" for t in child.findall(f".//{{{w_ns}}}t")).strip()
                    if txt:
                        para_buf.append(txt)
                elif tag == "tbl":
                    if para_buf:
                        para_idx += 1
                        blocks.append(
                            {
                                "type": "text",
                                "text": "\n".join(para_buf),
                                "page": 1,
                                "loc": f"section_{para_idx}",
                            }
                        )
                        para_buf = []
                    tbl_idx += 1
                    raw_rows: list[list[str]] = []
                    for tr in child.findall(f"{{{w_ns}}}tr"):
                        cells = [
                            "".join(t.text or "" for t in tc.findall(f".//{{{w_ns}}}t")).strip()
                            for tc in tr.findall(f"{{{w_ns}}}tc")
                        ]
                        if any(cells):
                            raw_rows.append(cells)
                    if len(raw_rows) >= 2:
                        headers = raw_rows[0]
                        data_rows = [dict(zip(headers, r)) for r in raw_rows[1:]]
                        blocks.append(
                            _make_grid_block(
                                headers,
                                data_rows,
                                page=1,
                                loc=f"table_{tbl_idx}",
                            )
                        )
            if para_buf:
                para_idx += 1
                blocks.append(
                    {
                        "type": "text",
                        "text": "\n".join(para_buf),
                        "page": 1,
                        "loc": f"section_{para_idx}",
                    }
                )
    except Exception as e:
        logger.warning("DOCX parse failed for %s: %s", path, e)
        blocks.append({"type": "text", "text": f"[DOCX extraction failed: {path.name}]"})
    return blocks


def _normalize_sqlite(path: Path) -> list[dict[str, Any]]:
    """Inspect SQLite RDB tables and emit table_meta blocks for hybrid querying."""
    blocks: list[dict[str, Any]] = []
    try:
        conn = sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
            for row in tables:
                t_name = row["name"]
                if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", t_name):
                    continue
                cols_info = conn.execute(f'PRAGMA table_info("{t_name}")').fetchall()
                headers = [c["name"] for c in cols_info]
                cnt = conn.execute(f'SELECT COUNT(*) AS cnt FROM "{t_name}"').fetchone()["cnt"]
                sample = [
                    dict(r) for r in conn.execute(f'SELECT * FROM "{t_name}" LIMIT 5').fetchall()
                ]
                blocks.append(
                    {
                        "type": "table_meta",
                        "table_name": t_name,
                        "headers": headers,
                        "row_count": cnt,
                        "sample_rows": sample,
                        "loc": f"rdb_table:{t_name}",
                        "query_ref": f"sqlite://{path.resolve()}::{t_name}",
                        "page": 0,
                    }
                )
        finally:
            conn.close()
    except Exception as e:
        logger.warning("SQLite inspect failed for %s: %s", path, e)
    return blocks


def _normalize_parquet(path: Path) -> list[dict[str, Any]]:
    """Inspect Parquet files if pyarrow is installed, else emit safe metadata fallback."""
    try:
        import pyarrow.parquet as pq

        pf = pq.ParquetFile(str(path))
        schema_names = pf.schema.names
        total_rows = pf.metadata.num_rows
        table = pf.read_row_group(0) if pf.num_row_groups > 0 else None
        sample = table.slice(0, 5).to_pylist() if table is not None else []
        return [
            {
                "type": "table_meta",
                "table_name": path.stem,
                "headers": schema_names,
                "row_count": total_rows,
                "sample_rows": sample,
                "loc": f"parquet:{path.name}",
                "query_ref": f"parquet://{path.resolve()}",
                "page": 0,
            }
        ]
    except ImportError:
        logger.warning("pyarrow not available; emitting minimal parquet metadata block for %s", path.name)
        return [
            {
                "type": "table_meta",
                "table_name": path.stem,
                "headers": [],
                "row_count": 0,
                "sample_rows": [],
                "loc": f"parquet:{path.name}",
                "query_ref": f"parquet://{path.resolve()}",
                "page": 0,
            }
        ]
    except Exception as e:
        logger.warning("Parquet inspect failed for %s: %s", path, e)
        return []


def extract_inline_metrics(text: str, source_doc: str, loc: str = "") -> list[dict[str, Any]]:
    """Extract structured quantitative metric mentions embedded inside narrative prose."""
    if not text:
        return []

    pattern = re.compile(
        r"([가-힣A-Za-z0-9_ ]{2,24}?)\s*(?:은|는|이|가|:)?\s*"
        r"([+-]?\d[\d,]*\.?\d*)\s*(억원|조원|만원|원|USD/kg|MWh|%|%p)"
    )
    results: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for match in pattern.finditer(text):
        raw_label = re.sub(r"\s+", " ", match.group(1)).strip()
        # Clean trailing particles from label
        label = re.sub(r"(?:대비|기준|약|총|으로|로)$", "", raw_label).strip()
        val = match.group(2)
        unit = match.group(3)
        if not label or len(label) < 2:
            continue
        key_pair = (label, f"{val}{unit}")
        if key_pair in seen:
            continue
        seen.add(key_pair)
        results.append(
            {
                "key": label,
                "value": val,
                "unit": unit,
                "source_doc": source_doc,
                "loc": loc,
                "snippet": match.group(0).strip(),
            }
        )
    return results


def _normalize_pdf(
    path: Path,
    *,
    parsed_dir: str | None = None,
) -> list[dict[str, Any]]:
    """Normalize PDF to blocks."""
    if parsed_dir:
        return _load_parsed_dir(parsed_dir, str(path))

    return _pdf_text_fallback(path)


def _load_parsed_dir(parsed_dir: str, source_path: str) -> list[dict[str, Any]]:
    """Load pre-parsed blocks from Docling/parse_harness output directory."""
    blocks: list[dict[str, Any]] = []
    pd = Path(parsed_dir)

    for jsonl_file in sorted(pd.glob("*.jsonl")):
        try:
            for line in jsonl_file.read_text(encoding="utf-8").strip().splitlines():
                if line.strip():
                    block = json.loads(line)
                    block["source_path"] = source_path
                    blocks.append(block)
        except (json.JSONDecodeError, OSError) as e:
            logger.warning("Error reading %s: %s", jsonl_file, e)

    # Only include markdown files if no jsonl blocks were loaded (avoids duplicate chunks)
    if not blocks:
        for md_file in pd.glob("*.md"):
            text = md_file.read_text(encoding="utf-8", errors="replace")
            if text.strip():
                blocks.append(
                    {
                        "type": "text",
                        "text": text,
                        "source_path": source_path,
                    }
                )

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
                blocks.append(
                    {
                        "type": "text",
                        "text": text,
                        "page": i,
                        "loc": f"page_{i + 1}",
                    }
                )
        return blocks
    except Exception as e:
        logger.warning("PDF text extraction failed for %s: %s", path, e)
        return [{"type": "text", "text": f"[PDF extraction failed: {path.name}]"}]


def _normalize_html(path: Path) -> list[dict[str, Any]]:
    """Normalize HTML to text blocks (simple extraction)."""
    text = path.read_text(encoding="utf-8", errors="replace")
    clean = re.sub(r"<[^>]+>", " ", text)
    clean = re.sub(r"\s+", " ", clean).strip()
    if clean:
        return [{"type": "text", "text": clean, "loc": "html_body"}]
    return []


def _normalize_text(path: Path) -> list[dict[str, Any]]:
    """Normalize text/markdown files."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if text.strip():
        return [{"type": "text", "text": text, "loc": "document"}]
    return []
