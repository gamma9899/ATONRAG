"""Generate synthetic virtual corpus, RDB, manifest, and incomplete golden set for NeoVolt (v2).

Generates cleanly parseable files in `eval/fixtures/neovolt/` using only Python stdlib + pypdf:
1. 2026_1Q_경영실적_최종본_v3.pptx     (OOXML PPTX: confirmed table + narrative summary)
2. 2026_사업부별_매출집계_임시.xlsx     (OOXML XLSX: provisional revenue only, missing OP)
3. 202604_배터리원가_이슈보고서.pdf     (PDF: cost issue table + narrative)
4. 202604_배터리원가_분석노트.docx      (OOXML DOCX: Korean cost table + Ulsan Plant 2 narrative)
5. 2026_월별_생산라인_실적.csv          (120-row CSV for large table_meta + TabularQueryTool)
6. 2026_생산실적_rdb.sqlite             (SQLite RDB table `line_performance` with 120 rows)
7. neovolt_manifest.json                (Corpus manifest)
8. neovolt_golden_set.json              (Deliberately mixed/incomplete Golden Set)
"""

from __future__ import annotations

import csv
import json
import sqlite3
import zipfile
from html import escape
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def _write_pptx(path: Path, slides: list[dict]) -> None:
    """Create a valid minimal OOXML .pptx file containing text paragraphs and <a:tbl> tables."""
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '  <Default Extension="xml" ContentType="application/xml"/>',
        '  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
    ]
    for i in range(1, len(slides) + 1):
        content_types.append(
            f'  <Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        )
    content_types.append("</Types>")

    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        "</Relationships>"
    )

    sld_ids = []
    pres_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for i in range(1, len(slides) + 1):
        sld_ids.append(f'<p:sldId id="{255 + i}" r:id="rId{i}"/>')
        pres_rels.append(
            f'  <Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        )
    pres_rels.append("</Relationships>")

    presentation_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
        ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
        ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        f"<p:sldIdLst>{''.join(sld_ids)}</p:sldIdLst>"
        "</p:presentation>"
    )

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "\n".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("ppt/presentation.xml", presentation_xml)
        zf.writestr("ppt/_rels/presentation.xml.rels", "\n".join(pres_rels))

        for idx, slide in enumerate(slides, start=1):
            paras_xml = "".join(
                f"<a:p><a:r><a:t>{escape(p)}</a:t></a:r></a:p>"
                for p in slide.get("paragraphs", [])
            )
            tables_xml = ""
            for tbl in slide.get("tables", []):
                rows_xml = []
                for row in tbl:
                    cells_xml = "".join(
                        f"<a:tc><a:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>{escape(str(c))}</a:t></a:r></a:p></a:txBody></a:tc>"
                        for c in row
                    )
                    rows_xml.append(f'<a:tr h="370840">{cells_xml}</a:tr>')
                tables_xml += (
                    "<p:graphicFrame><a:graphic><a:graphicData>"
                    f"<a:tbl><a:tblPr/><a:tblGrid/>{''.join(rows_xml)}</a:tbl>"
                    "</a:graphicData></a:graphic></p:graphicFrame>"
                )

            slide_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
                ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
                ' xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                "<p:cSld><p:spTree>"
                "<p:nvGrpSpPr><p:cNvPr id=\"1\" name=\"\"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>"
                "<p:grpSpPr/>"
                f"<p:sp><p:txBody><a:bodyPr/><a:lstStyle/>{paras_xml}</p:txBody></p:sp>"
                f"{tables_xml}"
                "</p:spTree></p:cSld>"
                "</p:sld>"
            )
            zf.writestr(f"ppt/slides/slide{idx}.xml", slide_xml)


def _write_xlsx(path: Path, sheets: list[tuple[str, list[list[str]]]]) -> None:
    """Create a valid minimal OOXML .xlsx file using inlineStr cells."""
    content_types = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '  <Default Extension="xml" ContentType="application/xml"/>',
        '  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
    ]
    sheet_tags = []
    wb_rels = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
    ]
    for idx, (sheet_name, _) in enumerate(sheets, start=1):
        content_types.append(
            f'  <Override PartName="/xl/worksheets/sheet{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        sheet_tags.append(f'<sheet name="{escape(sheet_name)}" sheetId="{idx}" r:id="rId{idx}"/>')
        wb_rels.append(
            f'  <Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{idx}.xml"/>'
        )
    content_types.append("</Types>")
    wb_rels.append("</Relationships>")

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{''.join(sheet_tags)}</sheets>"
        "</workbook>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    def _col_letter(c_idx: int) -> str:
        res = ""
        n = c_idx + 1
        while n > 0:
            n, rem = divmod(n - 1, 26)
            res = chr(65 + rem) + res
        return res

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "\n".join(content_types))
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", "\n".join(wb_rels))

        for idx, (_, rows) in enumerate(sheets, start=1):
            row_xmls = []
            for r_idx, row in enumerate(rows, start=1):
                cells_xml = []
                for c_idx, val in enumerate(row):
                    ref = f"{_col_letter(c_idx)}{r_idx}"
                    cells_xml.append(f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(val))}</t></is></c>')
                row_xmls.append(f'<row r="{r_idx}">{"".join(cells_xml)}</row>')
            sheet_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                f"<sheetData>{''.join(row_xmls)}</sheetData>"
                "</worksheet>"
            )
            zf.writestr(f"xl/worksheets/sheet{idx}.xml", sheet_xml)


def _write_docx(path: Path, paragraphs: list[str], tables: list[list[list[str]]]) -> None:
    """Create a valid minimal OOXML .docx file with UTF-8 Korean paragraphs and tables."""
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '  <Default Extension="xml" ContentType="application/xml"/>'
        '  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        "</Relationships>"
    )
    body_parts = [f"<w:p><w:r><w:t>{escape(p)}</w:t></w:r></w:p>" for p in paragraphs]
    for tbl in tables:
        tr_xml = []
        for row in tbl:
            tc_xml = "".join(
                f"<w:tc><w:p><w:r><w:t>{escape(str(c))}</w:t></w:r></w:p></w:tc>"
                for c in row
            )
            tr_xml.append(f"<w:tr>{tc_xml}</w:tr>")
        body_parts.append(f"<w:tbl>{''.join(tr_xml)}</w:tbl>")

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{''.join(body_parts)}</w:body>"
        "</w:document>"
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("word/document.xml", document_xml)


def _write_pdf(path: Path, lines: list[str]) -> None:
    """Build a valid single-page PDF via Type1 Helvetica for reliable pypdf extraction."""
    stream_ops = ["BT", "/F1 11 Tf", "60 740 Td"]
    for idx, line in enumerate(lines):
        escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        if idx > 0:
            stream_ops.append("0 -18 Td")
        stream_ops.append(f"({escaped}) Tj")
    stream_ops.append("ET")
    stream_bytes = "\n".join(stream_ops).encode("latin-1")

    pdf_parts = [
        b"%PDF-1.4\n",
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
    ]
    obj4 = f"4 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1") + stream_bytes + b"\nendstream\nendobj\n"
    obj5 = b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"

    offsets = [0]
    buf = bytearray(pdf_parts[0])
    for part in pdf_parts[1:] + [obj4, obj5]:
        offsets.append(len(buf))
        buf.extend(part)

    xref_offset = len(buf)
    buf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        buf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    buf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("latin-1")
    )

    reader = PdfReader(BytesIO(bytes(buf)))
    writer = PdfWriter()
    writer.add_page(reader.pages[0])
    with open(path, "wb") as f:
        writer.write(f)


def generate_neovolt_fixtures(out_dir: Path | str = "eval/fixtures/neovolt") -> dict[str, Path]:
    """Generate all synthetic NeoVolt v2 fixtures, large tables, RDB, manifest, and golden set."""
    dest = Path(out_dir)
    dest.mkdir(parents=True, exist_ok=True)

    # 1. Authoritative PPTX report (confirmed numbers + narrative)
    pptx_path = dest / "2026_1Q_경영실적_최종본_v3.pptx"
    _write_pptx(
        pptx_path,
        slides=[
            {
                "paragraphs": ["네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)"],
                "tables": [
                    [
                        ["항목", "2025Q4", "2026Q1", "비고"],
                        ["매출액", "4,040억원", "4,250억원", "확정"],
                        ["영업이익", "410억원", "340억원", "확정"],
                        ["당기순이익", "310억원", "255억원", "확정"],
                    ]
                ],
            },
            {
                "paragraphs": [
                    "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.",
                    "다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
                ],
                "tables": [],
            },
        ],
    )

    # 2. Provisional XLSX sheet (outdated revenue 4,120 & missing 영업이익)
    xlsx_path = dest / "2026_사업부별_매출집계_임시.xlsx"
    _write_xlsx(
        xlsx_path,
        sheets=[
            (
                "매출집계_잠정",
                [
                    ["사업부", "기간", "매출(억원)", "상태"],
                    ["EV셀", "2026Q1", "2720", "잠정"],
                    ["ESS", "2026Q1", "1400", "잠정"],
                    ["매출액", "2026Q1", "4120", "잠정"],
                ],
            )
        ],
    )

    # 3. Cost issue PDF report
    pdf_path = dest / "202604_배터리원가_이슈보고서.pdf"
    _write_pdf(
        pdf_path,
        [
            "NeoVolt 2026Q1 Battery Cost Issue Report",
            "Item | 2025Q4 | 2026Q1 | QoQ",
            "Lithium Price (USD/kg) | 12.5 | 14.75 | +18.0%",
            "Ulsan Plant 2 Yield (%) | 91.2 | 84.5 | -6.7%p",
            "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%.",
        ],
    )

    # 4. Korean cost issue DOCX report (Korean table + Ulsan Plant 2 narrative)
    docx_path = dest / "202604_배터리원가_분석노트.docx"
    _write_docx(
        docx_path,
        paragraphs=[
            "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.",
            "첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.",
            "둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
        ],
        tables=[
            [
                ["원가 항목", "2025Q4", "2026Q1", "상태"],
                ["리튬 단가", "12.5 USD/kg", "14.75 USD/kg", "확정"],
                ["울산2공장 수율", "91.2%", "84.5%", "확정"],
            ]
        ],
    )

    # 5. Large production line CSV (120 rows -> triggers APathTableMeta)
    csv_path = dest / "2026_월별_생산라인_실적.csv"
    months = [
        "2025-04", "2025-05", "2025-06", "2025-07", "2025-08", "2025-09",
        "2025-10", "2025-11", "2025-12", "2026-01", "2026-02", "2026-03",
    ]
    lines_spec = [
        ("울산1공장", "L1"), ("울산1공장", "L2"), ("울산1공장", "L3"),
        ("울산2공장", "U2-L1"), ("울산2공장", "U2-L2"), ("울산2공장", "U2-L3"),
        ("청주공장", "C1"), ("청주공장", "C2"), ("청주공장", "C3"), ("청주공장", "C4"),
    ]
    tabular_rows: list[dict[str, object]] = []
    for m_idx, month in enumerate(months):
        is_q1_2026 = month.startswith("2026-")
        for l_idx, (plant, line_id) in enumerate(lines_spec):
            if plant == "울산2공장":
                yield_pct = 84.5 if is_q1_2026 else 91.2
                defect_pct = 5.4 if is_q1_2026 else 2.1
                output_mwh = 420 + (l_idx * 5) + (m_idx % 3)
            elif plant == "울산1공장":
                yield_pct = 94.0
                defect_pct = 1.5
                output_mwh = 510 + (l_idx * 8)
            else:
                yield_pct = 93.2
                defect_pct = 1.8
                output_mwh = 480 + (l_idx * 6)

            tabular_rows.append(
                {
                    "month": month,
                    "plant": plant,
                    "line_id": line_id,
                    "output_mwh": output_mwh,
                    "yield_pct": yield_pct,
                    "defect_rate_pct": defect_pct,
                }
            )

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["month", "plant", "line_id", "output_mwh", "yield_pct", "defect_rate_pct"],
        )
        writer.writeheader()
        writer.writerows(tabular_rows)

    # 6. SQLite RDB mirror (same 120 rows for RDB TabularQueryTool demo)
    sqlite_path = dest / "2026_생산실적_rdb.sqlite"
    if sqlite_path.exists():
        sqlite_path.unlink()
    conn = sqlite3.connect(str(sqlite_path))
    try:
        conn.execute(
            """
            CREATE TABLE line_performance (
                month TEXT NOT NULL,
                plant TEXT NOT NULL,
                line_id TEXT NOT NULL,
                output_mwh REAL NOT NULL,
                yield_pct REAL NOT NULL,
                defect_rate_pct REAL NOT NULL
            )
            """
        )
        conn.executemany(
            "INSERT INTO line_performance (month, plant, line_id, output_mwh, yield_pct, defect_rate_pct) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (r["month"], r["plant"], r["line_id"], r["output_mwh"], r["yield_pct"], r["defect_rate_pct"])
                for r in tabular_rows
            ],
        )
        conn.commit()
    finally:
        conn.close()

    # 6b. Outdated v1 draft PPTX (creates 3-way conflict vs v3 final & temporary xlsx)
    pptx_draft_path = dest / "2026_1Q_경영실적_초안_v1.pptx"
    _write_pptx(
        pptx_draft_path,
        slides=[
            {
                "paragraphs": ["네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치)"],
                "tables": [
                    [
                        ["항목", "2025Q4", "2026Q1", "상태"],
                        ["매출액", "4,040억원", "4,180억원", "초안"],
                        ["영업이익", "410억원", "370억원", "초안"],
                    ]
                ],
            }
        ],
    )

    # 6c. 2Q Strategy & Order Guidance DOCX
    docx_strategy_path = dest / "2026_2Q_경영전략_및_수주전망_회의록.docx"
    _write_docx(
        docx_strategy_path,
        paragraphs=[
            "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.",
            "북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.",
            "울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.",
            "유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.",
            "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
            "[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
        ],
        tables=[
            [
                ["항목", "2026Q1", "2026Q2", "비고"],
                ["매출 가이던스", "4,250억원", "4,600억원", "확정"],
                ["목표 영업이익률", "8.0%", "10.5%", "확정"],
                ["울산2공장 목표 수율", "84.5%", "91.0%", "확정"],
                ["연간 CAPEX", "920억원", "3,800억원", "확정"],
            ]
        ],
    )

    # 6d. Global Order Pipeline Tracker XLSX
    xlsx_orders_path = dest / "2026_글로벌_수주파이프라인_트래커.xlsx"
    _write_xlsx(
        xlsx_orders_path,
        sheets=[
            (
                "수주파이프라인",
                [
                    ["프로젝트명", "고객사", "예상규모(억원)", "진행상태"],
                    ["북미 EV셀 3세대", "ApexAuto", "12000", "협의지연"],
                    ["유럽 ESS 그리드", "EuroGrid", "4500", "확정"],
                    ["국내 ESS 2차", "K-Energy", "2800", "검토중"],
                ],
            )
        ],
    )

    # 7. Manifest
    manifest_path = dest / "neovolt_manifest.json"
    manifest = {
        "agent_id": "neovolt",
        "files": [
            {
                "rel_path": "reports/2026_1Q_경영실적_최종본_v3.pptx",
                "local_path": str(pptx_path.resolve()),
                "tags": ["authoritative_report", "pptx"],
            },
            {
                "rel_path": "tables/2026_사업부별_매출집계_임시.xlsx",
                "local_path": str(xlsx_path.resolve()),
                "tags": ["provisional_sheet", "xlsx"],
            },
            {
                "rel_path": "reports/202604_배터리원가_이슈보고서.pdf",
                "local_path": str(pdf_path.resolve()),
                "tags": ["cost_issue_report", "pdf"],
            },
            {
                "rel_path": "reports/202604_배터리원가_분석노트.docx",
                "local_path": str(docx_path.resolve()),
                "tags": ["cost_issue_note", "docx"],
            },
            {
                "rel_path": "tables/2026_월별_생산라인_실적.csv",
                "local_path": str(csv_path.resolve()),
                "tags": ["production_table", "csv"],
            },
            {
                "rel_path": "rdb/2026_생산실적_rdb.sqlite",
                "local_path": str(sqlite_path.resolve()),
                "tags": ["production_rdb", "sqlite"],
            },
            {
                "rel_path": "drafts/2026_1Q_경영실적_초안_v1.pptx",
                "local_path": str(pptx_draft_path.resolve()),
                "tags": ["draft_report", "pptx"],
            },
            {
                "rel_path": "strategy/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "local_path": str(docx_strategy_path.resolve()),
                "tags": ["strategy_note", "docx"],
            },
            {
                "rel_path": "sales/2026_글로벌_수주파이프라인_트래커.xlsx",
                "local_path": str(xlsx_orders_path.resolve()),
                "tags": ["order_tracker", "xlsx"],
            },
        ],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # 8. Deliberately incomplete / mixed Golden Set
    golden_path = dest / "neovolt_golden_set.json"
    golden_set = [
        {
            "id": "g1",
            "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?",
            "source_paths": ["2026_1Q_경영실적_최종본_v3.pptx"],
            "recommended_answer": "2026년 1분기 확정 매출액은 4,250억원입니다.",
            "keywords": ["매출액", "확정"],
        },
        {
            "id": "g2",
            "question": "1분기 리튬 단가 변동 추이는?",
            # source_paths deliberately omitted
            "recommended_answer": "전분기 대비 +18.0% 상승",
            "keywords": ["리튬 단가"],
        },
        {
            "id": "g3",
            # question only, both source_paths and recommended_answer omitted
            "question": "울산2공장 생산 수율 현황 알려줘",
        },
        {
            "id": "g4",
            # question only, both source_paths and recommended_answer omitted
            "question": "북미 고객사 수주 리스크와 2분기 가이던스",
        },
    ]
    golden_path.write_text(json.dumps(golden_set, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "pptx": pptx_path,
        "pptx_draft": pptx_draft_path,
        "xlsx": xlsx_path,
        "xlsx_orders": xlsx_orders_path,
        "pdf": pdf_path,
        "docx": docx_path,
        "docx_strategy": docx_strategy_path,
        "csv": csv_path,
        "sqlite": sqlite_path,
        "manifest": manifest_path,
        "golden_set": golden_path,
    }


if __name__ == "__main__":
    generated = generate_neovolt_fixtures(Path(__file__).resolve().parent)
    print("Generated NeoVolt v2 fixtures:")
    for k, v in generated.items():
        print(f"  {k}: {v}")
