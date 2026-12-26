"""Normalize — cache-first format-agnostic document normalization.

Supports PDF, xlsx/xls/csv/tsv, pptx, docx, sqlite/db, parquet (optional pyarrow), html, md/txt.
Normalizes all documents into structured `grid`, `table_meta`, and `text` blocks.
"""

from __future__ import annotations

import csv
import email
import email.policy
import io
import json
import logging
import re
import sqlite3
import tempfile
import zipfile
import zlib
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from shared_doc_kit.types import ensure_dir, sha1_16_file

logger = logging.getLogger(__name__)

PARSER_VERSION = "4"
DEFAULT_TABLE_ROW_THRESHOLD = 50
_IMAGE_EXTS = frozenset({".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"})


def _read_text_auto_encoding(path: Path) -> str:
    """Read text file trying UTF-8-SIG, UTF-8, CP949, EUC-KR, and Latin-1."""
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp949", "euc-kr", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def normalize_file(
    path: str | Path,
    *,
    cache_dir: str | Path = ".cache/normalize",
    tags: list[str] | None = None,
    parsed_dir: str | None = None,
    _zip_depth: int = 0,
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
    elif ext == ".hwpx":
        blocks = _normalize_hwpx(p)
    elif ext == ".hwp":
        blocks = _normalize_hwp(p)
    elif ext in (".sqlite", ".sqlite3", ".db"):
        blocks = _normalize_sqlite(p)
    elif ext == ".parquet":
        blocks = _normalize_parquet(p)
    elif ext in (".json", ".jsonl"):
        blocks = _normalize_json(p, ext)
    elif ext == ".eml":
        blocks = _normalize_eml(p)
    elif ext in _IMAGE_EXTS:
        blocks = _normalize_image(p)
    elif ext == ".zip":
        blocks = _normalize_zip(p, cache_dir=c_dir, tags=tags, depth=_zip_depth)
    elif ext in (".html", ".htm"):
        blocks = _normalize_html(p)
    elif ext in (".md", ".txt"):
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


def _split_banner_rows(
    rows_list: list[list[str]],
    sheet_idx: int,
    sheet_name: str,
) -> tuple[dict[str, Any] | None, list[list[str]]]:
    """Detect a leading single-cell title banner row and separate it from the grid table."""
    if len(rows_list) >= 3:
        first_non_empty = [c.strip() for c in rows_list[0] if c.strip()]
        second_non_empty = [c.strip() for c in rows_list[1] if c.strip()]
        if len(first_non_empty) == 1 and len(second_non_empty) >= 2:
            title_block: dict[str, Any] = {
                "type": "text",
                "text": first_non_empty[0],
                "page": max(0, sheet_idx - 1),
                "loc": f"sheet_{sheet_idx}:title",
                "sheet": sheet_name,
            }
            return title_block, rows_list[1:]
    return None, rows_list


def _normalize_spreadsheet(path: Path, ext: str) -> list[dict[str, Any]]:
    """Normalize CSV, TSV, XLS, and XLSX spreadsheets to grid blocks."""
    blocks: list[dict[str, Any]] = []

    if ext in (".csv", ".tsv"):
        delimiter = "\t" if ext == ".tsv" else ","
        text = _read_text_auto_encoding(path)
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
    elif ext == ".xls":
        blocks = _normalize_xls(path)
    else:
        try:
            import openpyxl

            wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
            for idx, sheet_name in enumerate(wb.sheetnames, start=1):
                ws = wb[sheet_name]
                raw_rows = [
                    [str(c) if c is not None else "" for c in r]
                    for r in ws.iter_rows(values_only=True)
                    if any(str(c).strip() for c in r if c is not None)
                ]
                if raw_rows:
                    banner, grid_rows = _split_banner_rows(raw_rows, idx, sheet_name)
                    if banner is not None:
                        blocks.append(banner)
                    headers = grid_rows[0]
                    data_rows = [dict(zip(headers, r)) for r in grid_rows[1:]]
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


def _normalize_xls(path: Path) -> list[dict[str, Any]]:
    """Best-effort legacy .xls parser (xlrd -> disguised HTML/TSV -> UTF-16LE/ASCII rescue)."""
    try:
        import xlrd  # type: ignore[import-not-found]

        wb = xlrd.open_workbook(str(path))
        blocks: list[dict[str, Any]] = []
        for idx, sheet_name in enumerate(wb.sheet_names(), start=1):
            sh = wb.sheet_by_name(sheet_name)
            raw_rows = [
                [str(sh.cell_value(r, c)).strip() for c in range(sh.ncols)]
                for r in range(sh.nrows)
            ]
            raw_rows = [r for r in raw_rows if any(r)]
            if raw_rows:
                banner, grid_rows = _split_banner_rows(raw_rows, idx, sheet_name)
                if banner is not None:
                    blocks.append(banner)
                headers = grid_rows[0]
                data_rows = [dict(zip(headers, r)) for r in grid_rows[1:]]
                blocks.append(
                    _make_grid_block(headers, data_rows, page=idx - 1, loc=f"sheet_{idx}:{sheet_name}", sheet=sheet_name)
                )
        if blocks:
            return blocks
    except Exception:
        pass

    raw = path.read_bytes()
    head = raw[:512].lower()
    # Common Korean ERP export pattern: HTML table or TSV saved with .xls extension
    if b"<table" in head or b"<html" in head:
        decoded = _read_text_auto_encoding(path)
        table_rows: list[list[str]] = []
        for tr_m in re.finditer(r"<tr[^>]*>(.*?)</tr>", decoded, flags=re.IGNORECASE | re.DOTALL):
            cells = [
                re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).strip()
                for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr_m.group(1), flags=re.IGNORECASE | re.DOTALL)
            ]
            if any(cells):
                table_rows.append(cells)
        if len(table_rows) >= 2:
            headers = table_rows[0]
            data_rows = [dict(zip(headers, r)) for r in table_rows[1:]]
            return [_make_grid_block(headers, data_rows, page=0, loc="xls_html_table")]
        clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", decoded)).strip()
        if clean:
            return [{"type": "text", "text": clean, "loc": "xls_html_body"}]

    if not raw.startswith(b"\xd0\xcf\x11\xe0") and b"\t" in head:
        decoded = _read_text_auto_encoding(path)
        rows = list(csv.reader(io.StringIO(decoded), delimiter="\t"))
        rows = [r for r in rows if any(c.strip() for c in r)]
        if len(rows) >= 2:
            headers = rows[0]
            data_rows = [dict(zip(headers, r)) for r in rows[1:]]
            return [_make_grid_block(headers, data_rows, page=0, loc="xls_tsv_table")]

    # Legacy BIFF OLE binary text rescue
    extracted_runs: list[str] = []
    for m in re.finditer(rb"(?:[\x20-\x7e]\x00){4,}", raw):
        txt = m.group(0).decode("utf-16le", errors="ignore").strip()
        if txt and txt not in extracted_runs:
            extracted_runs.append(txt)
    if extracted_runs:
        return [
            {
                "type": "text",
                "text": "\n".join(extracted_runs[:120]),
                "loc": "xls_recovered_text",
                "format_warning": "legacy_xls_partial_extraction",
            }
        ]
    return [
        {
            "type": "text",
            "text": f"[Legacy .xls binary requires xlrd or conversion to .xlsx: {path.name}]",
            "loc": "xls_warning",
            "format_warning": "legacy_xls_requires_xlsx_conversion",
        }
    ]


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
                    s_name = sheet_names[idx] if idx < len(sheet_names) else f"Sheet{idx + 1}"
                    banner, grid_rows = _split_banner_rows(rows_list, idx + 1, s_name)
                    if banner is not None:
                        blocks.append(banner)
                    headers = grid_rows[0]
                    data_rows = [dict(zip(headers, r)) for r in grid_rows[1:]]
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
    """Pure-stdlib OOXML parser for .pptx files extracting tables (<a:tbl>), text, and notes."""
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

                # Extract tables first (handling gridSpan merged cells)
                tables = root.findall(f".//{{{a_ns}}}tbl")
                for t_idx, tbl in enumerate(tables, start=1):
                    raw_rows: list[list[str]] = []
                    for tr in tbl.findall(f"{{{a_ns}}}tr"):
                        cells: list[str] = []
                        for tc in tr.findall(f"{{{a_ns}}}tc"):
                            if tc.attrib.get("hMerge") in ("1", "true"):
                                continue
                            cell_texts = [
                                t.text.strip()
                                for t in tc.findall(f".//{{{a_ns}}}t")
                                if t.text and t.text.strip()
                            ]
                            cell_val = " ".join(cell_texts)
                            try:
                                span = max(1, int(tc.attrib.get("gridSpan", "1")))
                            except ValueError:
                                span = 1
                            cells.append(cell_val)
                            for _ in range(span - 1):
                                cells.append("")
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
                # Extract image/shape alt-text descriptions when provided
                for cnv in root.findall(f".//{{{p_ns}}}cNvPr"):
                    for attr in ("descr", "title"):
                        alt = (cnv.attrib.get(attr) or "").strip()
                        if alt and len(alt) >= 4 and alt not in para_texts and not re.match(r"^(?:Picture|Image|Shape|Rectangle)\s+\d+$", alt, re.I):
                            para_texts.append(f"[alt:{alt}]")
                if para_texts:
                    blocks.append(
                        {
                            "type": "text",
                            "text": "\n".join(para_texts),
                            "page": slide_num,
                            "loc": f"slide_{slide_num}",
                        }
                    )

            # Extract embedded OOXML charts (ppt/charts/chartN.xml)
            c_ns = "http://schemas.openxmlformats.org/drawingml/2006/chart"
            chart_files = sorted(
                (name for name in zf.namelist() if re.match(r"ppt/charts/chart\d+\.xml$", name)),
                key=lambda s: int(re.search(r"chart(\d+)\.xml$", s).group(1)),  # type: ignore[union-attr]
            )
            for ch_name in chart_files:
                ch_num = int(re.search(r"chart(\d+)\.xml$", ch_name).group(1))  # type: ignore[union-attr]
                try:
                    c_root = ET.fromstring(zf.read(ch_name))
                    title_parts = [
                        t.text.strip()
                        for t in c_root.findall(f".//{{{c_ns}}}title//{{{a_ns}}}t")
                        if t.text and t.text.strip()
                    ]
                    chart_title = " ".join(title_parts).strip()
                    rows_out: list[dict[str, Any]] = []
                    cats: list[str] = []
                    for ser in c_root.findall(f".//{{{c_ns}}}ser"):
                        s_name_els = ser.findall(f".//{{{c_ns}}}tx//{{{c_ns}}}v")
                        s_name = " ".join(el.text.strip() for el in s_name_els if el.text and el.text.strip()) or f"series_{len(rows_out) + 1}"
                        ser_cats = [
                            el.text.strip()
                            for el in ser.findall(f".//{{{c_ns}}}cat//{{{c_ns}}}v")
                            if el.text and el.text.strip()
                        ]
                        if ser_cats and not cats:
                            cats = ser_cats
                        vals = [
                            el.text.strip()
                            for el in ser.findall(f".//{{{c_ns}}}val//{{{c_ns}}}v")
                            if el.text and el.text.strip()
                        ]
                        if vals:
                            row_d: dict[str, Any] = {"series": s_name}
                            for idx_v, v_txt in enumerate(vals):
                                col_lbl = cats[idx_v] if idx_v < len(cats) else f"p{idx_v + 1}"
                                row_d[col_lbl] = v_txt
                            rows_out.append(row_d)
                    if rows_out:
                        ch_headers = list(dict.fromkeys(k for r in rows_out for k in r.keys()))
                        blocks.append(
                            _make_grid_block(ch_headers, rows_out, page=ch_num, loc=f"chart_{ch_num}")
                        )
                    if chart_title:
                        blocks.append(
                            {
                                "type": "text",
                                "text": f"[Chart {ch_num}] {chart_title}",
                                "page": ch_num,
                                "loc": f"chart_{ch_num}/title",
                            }
                        )
                except Exception as ce:
                    logger.debug("PPTX chart parse skipped for %s: %s", ch_name, ce)

            # Extract speaker notes (ppt/notesSlides/notesSlideN.xml)
            note_files = sorted(
                (
                    name
                    for name in zf.namelist()
                    if re.match(r"ppt/notesSlides/notesSlide\d+\.xml$", name)
                ),
                key=lambda s: int(re.search(r"notesSlide(\d+)\.xml$", s).group(1)),  # type: ignore[union-attr]
            )
            for n_name in note_files:
                note_num = int(re.search(r"notesSlide(\d+)\.xml$", n_name).group(1))  # type: ignore[union-attr]
                n_root = ET.fromstring(zf.read(n_name))
                note_lines: list[str] = []
                for p_el in n_root.findall(f".//{{{a_ns}}}p"):
                    line = "".join(t.text or "" for t in p_el.findall(f".//{{{a_ns}}}t")).strip()
                    if line and not re.fullmatch(r"\d+", line):
                        note_lines.append(line)
                if note_lines:
                    blocks.append(
                        {
                            "type": "text",
                            "text": "\n".join(note_lines),
                            "page": note_num,
                            "loc": f"slide_{note_num}/notes",
                            "chunk_kind": "footnote",
                        }
                    )
    except Exception as e:
        logger.warning("PPTX parse failed for %s: %s", path, e)
        blocks.append({"type": "text", "text": f"[PPTX extraction failed: {path.name}]"})
    return blocks


def _extract_docx_notes_xml(zf: zipfile.ZipFile, xml_path: str, tag_name: str, loc_prefix: str, w_ns: str) -> list[dict[str, Any]]:
    """Extract OOXML footnotes or endnotes skipping separator entries."""
    out: list[dict[str, Any]] = []
    if xml_path not in zf.namelist():
        return out
    try:
        root = ET.fromstring(zf.read(xml_path))
        for note_el in root.findall(f"{{{w_ns}}}{tag_name}"):
            note_type = note_el.attrib.get(f"{{{w_ns}}}type", "") or note_el.attrib.get("type", "")
            if note_type in ("separator", "continuationSeparator"):
                continue
            raw_id = note_el.attrib.get(f"{{{w_ns}}}id", "") or note_el.attrib.get("id", "")
            try:
                if raw_id != "" and int(raw_id) <= 0:
                    continue
            except ValueError:
                pass
            lines = [
                "".join(t.text or "" for t in p_el.findall(f".//{{{w_ns}}}t")).strip()
                for p_el in note_el.findall(f".//{{{w_ns}}}p")
            ]
            text = "\n".join(ln for ln in lines if ln).strip()
            if text:
                fn_id = raw_id or str(len(out) + 1)
                out.append(
                    {
                        "type": "text",
                        "text": text,
                        "page": 1,
                        "loc": f"{loc_prefix}_{fn_id}",
                        "chunk_kind": "footnote",
                    }
                )
    except Exception as e:
        logger.debug("DOCX %s parse skipped: %s", xml_path, e)
    return out


def _normalize_docx(path: Path) -> list[dict[str, Any]]:
    """Pure-stdlib OOXML parser for .docx files extracting tables (<w:tbl>), paragraphs, and notes."""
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
                    for el in child.iter():
                        if el.tag.endswith("}docPr"):
                            for attr in ("descr", "title"):
                                alt = (el.attrib.get(attr) or "").strip()
                                if alt and len(alt) >= 4:
                                    para_buf.append(f"[alt:{alt}]")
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
                        cells: list[str] = []
                        for tc in tr.findall(f"{{{w_ns}}}tc"):
                            cell_val = "".join(t.text or "" for t in tc.findall(f".//{{{w_ns}}}t")).strip()
                            span = 1
                            gs_el = tc.find(f"{{{w_ns}}}tcPr/{{{w_ns}}}gridSpan")
                            if gs_el is not None:
                                raw_span = gs_el.attrib.get(f"{{{w_ns}}}val", "") or gs_el.attrib.get("val", "")
                                try:
                                    span = max(1, int(raw_span))
                                except ValueError:
                                    span = 1
                            cells.append(cell_val)
                            for _ in range(span - 1):
                                cells.append("")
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
            # Extract OOXML footnotes & endnotes when present
            blocks.extend(_extract_docx_notes_xml(zf, "word/footnotes.xml", "footnote", "footnote", w_ns))
            blocks.extend(_extract_docx_notes_xml(zf, "word/endnotes.xml", "endnote", "endnote", w_ns))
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


def _normalize_hwpx(path: Path) -> list[dict[str, Any]]:
    """Pure-stdlib parser for Korean Hangul OOXML (.hwpx) archives."""
    blocks: list[dict[str, Any]] = []
    try:
        with zipfile.ZipFile(path, "r") as zf:
            sec_files = sorted(
                name
                for name in zf.namelist()
                if re.match(r"Contents/section\d+\.xml$", name, flags=re.IGNORECASE)
            )
            for s_idx, sec_name in enumerate(sec_files, start=1):
                root = ET.fromstring(zf.read(sec_name))
                para_lines: list[str] = []
                tbl_idx = 0
                for el in root.iter():
                    local_tag = el.tag.split("}")[-1]
                    if local_tag == "tbl":
                        tbl_idx += 1
                        raw_rows: list[list[str]] = []
                        for tr in el:
                            if tr.tag.split("}")[-1] != "tr":
                                continue
                            cells: list[str] = []
                            for tc in tr:
                                if tc.tag.split("}")[-1] != "tc":
                                    continue
                                cell_txts = [
                                    t.text.strip()
                                    for t in tc.iter()
                                    if t.tag.split("}")[-1] == "t" and t.text and t.text.strip()
                                ]
                                cells.append(" ".join(cell_txts))
                            if any(cells):
                                raw_rows.append(cells)
                        if len(raw_rows) >= 2:
                            headers = raw_rows[0]
                            data_rows = [dict(zip(headers, r)) for r in raw_rows[1:]]
                            blocks.append(
                                _make_grid_block(headers, data_rows, page=s_idx, loc=f"section_{s_idx}/table_{tbl_idx}")
                            )
                    elif local_tag == "p":
                        # Skip paragraphs nested directly inside table cells
                        txt = "".join(
                            t.text or ""
                            for t in el.iter()
                            if t.tag.split("}")[-1] == "t"
                        ).strip()
                        if txt and txt not in para_lines:
                            para_lines.append(txt)
                if para_lines:
                    blocks.append(
                        {
                            "type": "text",
                            "text": "\n".join(para_lines),
                            "page": s_idx,
                            "loc": f"section_{s_idx}",
                        }
                    )
    except Exception as e:
        logger.warning("HWPX parse failed for %s: %s", path, e)
        blocks.append(
            {
                "type": "text",
                "text": f"[HWPX extraction failed: {path.name}]",
                "loc": "hwpx_warning",
                "format_warning": "hwpx_parse_error",
            }
        )
    return blocks


def _normalize_hwp(path: Path) -> list[dict[str, Any]]:
    """Best-effort legacy Hangul (.hwp OLE binary) parser with graceful warning fallback."""
    try:
        import olefile  # type: ignore[import-not-found]

        texts: list[str] = []
        with olefile.OleFileIO(str(path)) as ole:
            for entry in ole.listdir():
                if len(entry) >= 2 and entry[0] == "BodyText" and entry[1].startswith("Section"):
                    raw_stream = ole.openstream(entry).read()
                    try:
                        data = zlib.decompress(raw_stream, -15)
                    except zlib.error:
                        data = raw_stream
                    decoded = data.decode("utf-16le", errors="ignore")
                    cleaned = " ".join(re.findall(r"[가-힣A-Za-z0-9.,:%/()\-]+", decoded))
                    if cleaned:
                        texts.append(cleaned)
        if texts:
            return [{"type": "text", "text": "\n".join(texts), "loc": "hwp_body"}]
    except Exception:
        pass
    return [
        {
            "type": "text",
            "text": f"[Legacy .hwp binary requires olefile or conversion to .hwpx: {path.name}]",
            "loc": "hwp_warning",
            "format_warning": "legacy_hwp_requires_hwpx_conversion",
        }
    ]


def _flatten_json(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            items.extend(_flatten_json(v, key))
    elif isinstance(obj, list):
        if obj and all(not isinstance(x, (dict, list)) for x in obj):
            items.append((prefix or "items", ", ".join(str(x) for x in obj)))
        else:
            for idx, v in enumerate(obj):
                items.extend(_flatten_json(v, f"{prefix}[{idx}]"))
    else:
        items.append((prefix or "value", "" if obj is None else str(obj)))
    return items


def _normalize_json(path: Path, ext: str) -> list[dict[str, Any]]:
    """Structured parser for .json and .jsonl emitting grid and concise text blocks."""
    raw_text = _read_text_auto_encoding(path).strip()
    if not raw_text:
        return []
    blocks: list[dict[str, Any]] = []
    try:
        if ext == ".jsonl":
            records = [json.loads(ln) for ln in raw_text.splitlines() if ln.strip()]
            dict_rows = [r for r in records if isinstance(r, dict)]
            if dict_rows:
                headers = list(dict.fromkeys(str(k) for r in dict_rows for k in r.keys()))
                norm_rows = [
                    {h: (json.dumps(r.get(h), ensure_ascii=False) if isinstance(r.get(h), (dict, list)) else ("" if r.get(h) is None else str(r.get(h)))) for h in headers}
                    for r in dict_rows
                ]
                blocks.append(_make_grid_block(headers, norm_rows, page=0, loc="jsonl_table"))
                return blocks
            return [{"type": "text", "text": raw_text, "loc": "jsonl_text"}]

        data = json.loads(raw_text)
        if isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
            headers = list(dict.fromkeys(str(k) for r in data for k in r.keys()))
            norm_rows = [
                {h: (json.dumps(r.get(h), ensure_ascii=False) if isinstance(r.get(h), (dict, list)) else ("" if r.get(h) is None else str(r.get(h)))) for h in headers}
                for r in data
            ]
            blocks.append(_make_grid_block(headers, norm_rows, page=0, loc="json_table"))
            return blocks
        if isinstance(data, dict):
            flat = _flatten_json(data)
            if flat:
                grid_rows = [{"key": k, "value": v} for k, v in flat[:200]]
                blocks.append(_make_grid_block(["key", "value"], grid_rows, page=0, loc="json_kv"))
                summary_lines = [f"{k}: {v}" for k, v in flat[:100]]
                blocks.append({"type": "text", "text": "\n".join(summary_lines), "loc": "json_summary"})
                return blocks
        return [{"type": "text", "text": raw_text, "loc": "json_text"}]
    except Exception as e:
        logger.warning("Structured JSON parse failed for %s: %s; falling back to text", path, e)
        return [{"type": "text", "text": raw_text, "loc": "document"}]


def _normalize_eml(path: Path) -> list[dict[str, Any]]:
    """Parse RFC 5322 email (.eml) headers, plain/HTML body, and attachment names."""
    try:
        msg = email.message_from_bytes(path.read_bytes(), policy=email.policy.default)
        header_lines = [
            f"Subject: {msg.get('Subject', '')}",
            f"From: {msg.get('From', '')}",
            f"To: {msg.get('To', '')}",
            f"Date: {msg.get('Date', '')}",
        ]
        body_parts: list[str] = []
        attachments: list[str] = []
        if msg.is_multipart():
            for part in msg.walk():
                disp = str(part.get_content_disposition() or "")
                fname = part.get_filename()
                if disp == "attachment" or fname:
                    if fname:
                        attachments.append(str(fname))
                    continue
                ctype = part.get_content_type()
                if ctype == "text/plain":
                    body_parts.append(str(part.get_content()))
                elif ctype == "text/html" and not body_parts:
                    html_txt = str(part.get_content())
                    clean_html = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html_txt)).strip()
                    if clean_html:
                        body_parts.append(clean_html)
        else:
            ctype = msg.get_content_type()
            payload = str(msg.get_content())
            if ctype == "text/html":
                payload = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", payload)).strip()
            body_parts.append(payload)

        if attachments:
            header_lines.append(f"Attachments: {', '.join(attachments)}")
        full_text = "\n".join(header_lines).strip()
        body_txt = "\n".join(p.strip() for p in body_parts if p and p.strip())
        if body_txt:
            full_text = f"{full_text}\n\n{body_txt}"
        return [{"type": "text", "text": full_text, "loc": "email_body"}]
    except Exception as e:
        logger.warning("EML parse failed for %s: %s", path, e)
        return [{"type": "text", "text": _read_text_auto_encoding(path), "loc": "email_raw"}]


def _normalize_image(path: Path) -> list[dict[str, Any]]:
    """Standalone image OCR using optional rapidocr_onnxruntime with graceful fallback."""
    try:
        from rapidocr_onnxruntime import RapidOCR  # type: ignore[import-not-found]

        engine = RapidOCR()
        result, _ = engine(str(path))
        lines = [str(item[1]).strip() for item in (result or []) if len(item) >= 2 and str(item[1]).strip()]
        if lines:
            return [{"type": "text", "text": "\n".join(lines), "loc": "image_ocr"}]
        return [{"type": "text", "text": f"[Image contains no detected text: {path.name}]", "loc": "image_meta"}]
    except ImportError:
        return [
            {
                "type": "text",
                "text": f"[Image OCR unavailable (install ocr-lite): {path.name}]",
                "loc": "image_meta",
                "format_warning": "ocr_unavailable",
            }
        ]
    except Exception as e:
        logger.warning("Image OCR failed for %s: %s", path, e)
        return [
            {
                "type": "text",
                "text": f"[Image OCR failed: {path.name}]",
                "loc": "image_meta",
                "format_warning": "ocr_error",
            }
        ]


def _normalize_zip(
    path: Path,
    *,
    cache_dir: Path,
    tags: list[str] | None = None,
    depth: int = 0,
    max_members: int = 25,
) -> list[dict[str, Any]]:
    """Safely inspect ZIP container archives (reject path traversal, depth <= 1)."""
    if depth >= 2:
        return [
            {
                "type": "text",
                "text": f"[Nested ZIP skipped at depth {depth}: {path.name}]",
                "loc": "zip_warning",
                "format_warning": "zip_max_depth",
            }
        ]
    blocks: list[dict[str, Any]] = []
    skipped_unsafe: list[str] = []
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir).resolve()
            with zipfile.ZipFile(path, "r") as zf:
                members = [m for m in zf.infolist() if not m.is_dir()][:max_members]
                for info in members:
                    member_name = info.filename
                    if member_name.startswith("/") or member_name.startswith("\\") or ".." in Path(member_name).parts:
                        skipped_unsafe.append(member_name)
                        continue
                    target = (tmp_root / member_name).resolve()
                    try:
                        target.relative_to(tmp_root)
                    except ValueError:
                        skipped_unsafe.append(member_name)
                        continue
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(info, "r") as src_f, open(target, "wb") as dst_f:
                        dst_f.write(src_f.read())
                    sub_blocks = normalize_file(
                        target,
                        cache_dir=cache_dir,
                        tags=tags,
                        _zip_depth=depth + 1,
                    )
                    for sb in sub_blocks:
                        sb_copy = dict(sb)
                        inner_loc = str(sb_copy.get("loc") or "body")
                        sb_copy["loc"] = f"zip:{member_name}::{inner_loc}"
                        sb_copy["zip_member"] = member_name
                        blocks.append(sb_copy)
        if skipped_unsafe:
            blocks.append(
                {
                    "type": "text",
                    "text": f"[Unsafe ZIP entries rejected: {', '.join(skipped_unsafe)}]",
                    "loc": "zip_security_audit",
                    "format_warning": "zip_path_traversal_rejected",
                }
            )
    except Exception as e:
        logger.warning("ZIP parse failed for %s: %s", path, e)
        blocks.append(
            {
                "type": "text",
                "text": f"[ZIP extraction failed: {path.name}]",
                "loc": "zip_warning",
                "format_warning": "zip_parse_error",
            }
        )
    return blocks


_INLINE_STOPWORD_KEYS = frozenset(
    {
        "에서",
        "으로",
        "로",
        "대비",
        "기준",
        "전분기",
        "전기",
        "당기",
        "전년",
        "전년동기",
        "약",
        "총",
        "평균",
        "규모",
        "수준",
        "to",
        "in",
        "of",
        "for",
        "at",
        "by",
        "from",
        "and",
        "the",
        "up",
        "decline",
    }
)
_INLINE_CLAUSE_FRAGMENTS = (
    "경우",
    "하며",
    "이며",
    "되었으며",
    "완료해",
    "지연될",
    "상승으로",
    "비용으로",
    "감소하였다",
    "성장하였다",
    "급등하였다",
    "포함되어",
    "decline to",
)
_INLINE_NUM_UNIT_RE = re.compile(
    r"(?<![0-9.,])([+-]?\d{1,3}(?:,\d{3})*(?:\.\d+)?|[+-]?\d+(?:\.\d+)?)\s*"
    r"(억원|조원|천만원|백만원|만원|원|USD/kg|MWh|%p|%)"
)
_PERIOD_ONLY_LABEL_RE = re.compile(
    r"^(?:전분기|전기|당기|전년|전년동기|전월|금월|직전분기|\d{4}[qQ][1-4]|\d{4}년(?:\s*[1-4]분기)?)$"
)
_CLAUSE_SPLIT_RE = re.compile(
    r"(?:(?:으로|에서|이며|하며|하고|되었으며|완료해|확대로|감소로|하락으로|상승으로|비용으로|경우|때|caused\s+by)\s+|:\s*)"
)


def _parse_raw_float(raw_val: str) -> float | None:
    try:
        return float(str(raw_val).replace(",", "").strip())
    except ValueError:
        return None


def validate_inline_metric(
    key: str,
    raw_val: str,
    numeric_val: float | None,
    unit: str,
    snippet: str,
    *,
    extractor_rules: dict[str, Any] | None = None,
) -> tuple[bool, str | None]:
    """Validate an extracted inline metric candidate and return (accepted, reason_code)."""
    er = extractor_rules or {}
    min_len = max(1, int(er.get("min_key_len", 2) or 2))
    max_len = max(min_len, int(er.get("max_key_len", 28) or 28))
    extra_stops = {str(s).strip().lower() for s in (er.get("extra_stop_keys") or []) if str(s).strip()}

    clean_key = re.sub(r"\s+", " ", key).strip()
    if numeric_val is None:
        return False, "non_numeric"
    if len(clean_key) < min_len or len(clean_key) > max_len:
        return False, "invalid_key_length"
    if "(" in clean_key or ")" in clean_key:
        return False, "unbalanced_paren_key"
    if re.fullmatch(r"[\d.,\-+/%]+", clean_key):
        return False, "numeric_only_key"
    if (
        clean_key.lower() in _INLINE_STOPWORD_KEYS
        or clean_key.lower() in extra_stops
        or _PERIOD_ONLY_LABEL_RE.match(clean_key)
    ):
        return False, "stopword_key"
    low_key = clean_key.lower()
    if any(frag in low_key for frag in _INLINE_CLAUSE_FRAGMENTS):
        return False, "clause_fragment_key"
    if numeric_val == 0.0 and re.search(r"[1-9]", str(snippet or "")):
        # Detect truncation defects where a non-zero number was clipped into 0
        if not re.search(r"(?<![0-9.,])0+(?:\.0+)?\s*(?:" + re.escape(unit) + r")", str(snippet or "")):
            return False, "zero_truncation_defect"
    return True, None


def _clean_inline_key(raw_left: str) -> str:
    """Extract a concise trailing noun-phrase key from text immediately before a number."""
    # Remove trailing parenthetical acronyms such as (CAPEX) right before particles
    s = re.sub(r"\([A-Za-z0-9_/-]{2,12}\)(?=\s*(?:은|는|이|가|을|를|의|에|로|으로)?\s*$)", "", raw_left)
    s = re.sub(r"^\)+\s*(?:은|는|이|가|을|를|의|에|로|으로)?\s*", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    # Keep only the segment after the last clause delimiter/connector
    parts = [p.strip() for p in _CLAUSE_SPLIT_RE.split(s) if p.strip()]
    if parts:
        s = parts[-1]
    # Remove leading connectors or section markers
    s = re.sub(r"^(?:다만|또한|첫째|둘째|셋째|그리고|및|즉|단|약|총)\s+", "", s).strip()
    # Strip trailing comparison words, then strip ONE grammatical particle (never over-strip 단가 -> 단)
    s = re.sub(r"\s+(?:전분기|전기|당기|전년동기|전년|대비|기준|약|총|향|규모|수준)$", "", s).strip()
    s = re.sub(r"(?:은|는|이|가|을|를|의|에|로|으로)$", "", s).strip()
    s = re.sub(r"\s+(?:전분기|전기|당기|전년동기|전년|대비|기준|약|총|향|규모|수준)$", "", s).strip()
    return s


def extract_inline_metrics_with_audit(
    text: str,
    source_doc: str,
    loc: str = "",
    *,
    extractor_rules: dict[str, Any] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract inline quantitative metrics alongside rejected candidates with reason codes."""
    if not text:
        return [], []

    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    prev_end = 0

    for match in _INLINE_NUM_UNIT_RE.finditer(text):
        m_start, m_end = match.span()
        val_str = match.group(1)
        unit = match.group(2)
        numeric_val = _parse_raw_float(val_str)

        # Slice preceding text starting after the previous metric match (no overlap corruption)
        raw_left_full = text[max(prev_end, m_start - 48) : m_start]
        prev_end = m_end

        # Check if wrapped directly in parentheses like "전분기(4,040억원)" or "프로젝트(4,500억원)"
        is_paren = raw_left_full.rstrip().endswith("(") and m_end < len(text) and text[m_end : m_end + 1] == ")"
        if is_paren:
            before_paren = raw_left_full.rstrip()[:-1]
            # Bound to current clause delimiter
            before_paren = re.split(r"[\n.!?;,·•]", before_paren)[-1]
            key = _clean_inline_key(before_paren)
            if _PERIOD_ONLY_LABEL_RE.match(key):
                rejected.append(
                    {
                        "key": key,
                        "value": f"{val_str}{unit}",
                        "source_doc": source_doc,
                        "loc": loc,
                        "reason_code": "comparison_reference_skipped",
                    }
                )
                continue
        else:
            # Bound left slice at sentence/clause punctuation and closing parens
            clause_slice = re.split(r"[\n.!?;,·•]", raw_left_full)[-1]
            if ")" in clause_slice:
                after_paren = clause_slice.rsplit(")", 1)[-1].strip()
                # Preserve label before acronym parens like "연간 설비투자(CAPEX)는 "
                if re.fullmatch(r"(?:은|는|이|가|을|를|의|에|로|으로)?", after_paren):
                    key = _clean_inline_key(clause_slice)
                else:
                    key = _clean_inline_key(after_paren)
            else:
                key = _clean_inline_key(clause_slice)

        snippet = text[max(0, m_start - 16) : min(len(text), m_end + 8)].strip()
        ok, reason = validate_inline_metric(
            key, val_str, numeric_val, unit, snippet, extractor_rules=extractor_rules
        )
        if not ok:
            rejected.append(
                {
                    "key": key,
                    "value": f"{val_str}{unit}",
                    "source_doc": source_doc,
                    "loc": loc,
                    "reason_code": reason or "rejected",
                }
            )
            continue

        key_pair = (key, f"{val_str}{unit}")
        if key_pair in seen:
            continue
        seen.add(key_pair)
        accepted.append(
            {
                "key": key,
                "value": val_str,
                "unit": unit,
                "source_doc": source_doc,
                "loc": loc,
                "snippet": f"{key}: {val_str}{unit}",
            }
        )

    return accepted, rejected


def extract_inline_metrics(text: str, source_doc: str, loc: str = "") -> list[dict[str, Any]]:
    """Extract validated structured quantitative metric mentions embedded inside narrative prose."""
    accepted, _rejected = extract_inline_metrics_with_audit(text, source_doc, loc)
    return accepted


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
    """Normalize HTML to text blocks (auto-encoding extraction)."""
    text = _read_text_auto_encoding(path)
    clean = re.sub(r"<[^>]+>", " ", text)
    clean = re.sub(r"\s+", " ", clean).strip()
    if clean:
        return [{"type": "text", "text": clean, "loc": "html_body"}]
    return []


def _normalize_text(path: Path) -> list[dict[str, Any]]:
    """Normalize text/markdown files with automatic Korean/UTF-8 encoding detection."""
    text = _read_text_auto_encoding(path)
    if text.strip():
        return [{"type": "text", "text": text, "loc": "document"}]
    return []
