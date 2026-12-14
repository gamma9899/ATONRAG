"""Generate an editable 16:9 PowerPoint deck for ATON-RAG (Google Slides compatible).

Run via:
    uv run --with python-pptx python docs/generate_aton_slides_pptx.py
"""
# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

FONT_NAME = "Malgun Gothic"
SLIDE_W = 13.333
SLIDE_H = 7.5

PALETTES: dict[str, dict[str, RGBColor]] = {
    "navy": {
        "fill": RGBColor(0x0F, 0x17, 0x2A),
        "border": RGBColor(0x0F, 0x17, 0x2A),
        "title": RGBColor(0xFF, 0xFF, 0xFF),
        "body": RGBColor(0xE2, 0xE8, 0xF0),
    },
    "slate": {
        "fill": RGBColor(0xF8, 0xFA, 0xFC),
        "border": RGBColor(0xCB, 0xD5, 0xE1),
        "title": RGBColor(0x0F, 0x17, 0x2A),
        "body": RGBColor(0x33, 0x41, 0x55),
    },
    "blue": {
        "fill": RGBColor(0xEF, 0xF6, 0xFF),
        "border": RGBColor(0x25, 0x63, 0xEB),
        "title": RGBColor(0x1E, 0x3A, 0x8A),
        "body": RGBColor(0x1E, 0x40, 0xAF),
    },
    "green": {
        "fill": RGBColor(0xEC, 0xFD, 0xF5),
        "border": RGBColor(0x05, 0x96, 0x69),
        "title": RGBColor(0x06, 0x5F, 0x46),
        "body": RGBColor(0x04, 0x78, 0x57),
    },
    "purple": {
        "fill": RGBColor(0xF5, 0xF3, 0xFF),
        "border": RGBColor(0x7C, 0x3A, 0xED),
        "title": RGBColor(0x4C, 0x1D, 0x95),
        "body": RGBColor(0x5B, 0x21, 0xB6),
    },
    "amber": {
        "fill": RGBColor(0xFF, 0xFB, 0xEB),
        "border": RGBColor(0xD9, 0x77, 0x06),
        "title": RGBColor(0x92, 0x40, 0x0E),
        "body": RGBColor(0x78, 0x35, 0x0F),
    },
    "rose": {
        "fill": RGBColor(0xFF, 0xF1, 0xF2),
        "border": RGBColor(0xE1, 0x1D, 0x48),
        "title": RGBColor(0x9F, 0x12, 0x39),
        "body": RGBColor(0x88, 0x13, 0x37),
    },
    "dark_code": {
        "fill": RGBColor(0x1E, 0x29, 0x3B),
        "border": RGBColor(0x33, 0x41, 0x55),
        "title": RGBColor(0x38, 0xBD, 0xF8),
        "body": RGBColor(0xE2, 0xE8, 0xF0),
    },
}


def _set_font(run, size_pt: float, color: RGBColor, bold: bool = False) -> None:
    run.font.name = FONT_NAME
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    run.font.bold = bold


def add_header(slide, num: int, total: int, title: str, subtitle: str) -> None:
    badge = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5),
        Inches(0.25),
        Inches(1.35),
        Inches(0.34),
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = PALETTES["navy"]["fill"]
    badge.line.fill.background()
    tf = badge.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "ATON-RAG"
    _set_font(r, 10.5, RGBColor(0xFF, 0xFF, 0xFF), bold=True)

    t_box = slide.shapes.add_textbox(Inches(1.98), Inches(0.20), Inches(9.9), Inches(0.42))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = title
    _set_font(r_t, 19, RGBColor(0x0F, 0x17, 0x2A), bold=True)

    num_box = slide.shapes.add_textbox(Inches(11.9), Inches(0.25), Inches(0.93), Inches(0.34))
    tf_n = num_box.text_frame
    p_n = tf_n.paragraphs[0]
    p_n.alignment = PP_ALIGN.RIGHT
    r_n = p_n.add_run()
    r_n.text = f"{num} / {total}"
    _set_font(r_n, 10.5, RGBColor(0x64, 0x74, 0x8B), bold=True)

    sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.68), Inches(12.33), Inches(0.30))
    tf_s = sub_box.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = tf_s.margin_top = tf_s.margin_bottom = 0
    p_s = tf_s.paragraphs[0]
    r_s = p_s.add_run()
    r_s.text = subtitle
    _set_font(r_s, 10.5, RGBColor(0x47, 0x55, 0x69), bold=False)

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.03), Inches(12.333), Inches(0.02)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
    line.line.fill.background()


def add_footer(slide, label: str, text: str) -> None:
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(6.78), Inches(12.333), Inches(0.48)
    )
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0xF1, 0xF5, 0xF9)
    box.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    box.line.width = Pt(1)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.16)
    tf.margin_right = Inches(0.16)
    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = f"[{label}]  "
    _set_font(r1, 10, RGBColor(0x0F, 0x17, 0x2A), bold=True)
    r2 = p.add_run()
    r2.text = text
    _set_font(r2, 10, RGBColor(0x33, 0x41, 0x55), bold=False)


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    lines: list[str],
    *,
    palette: str = "slate",
    title_size: float = 11.5,
    body_size: float = 9.5,
    center: bool = False,
):
    pal = PALETTES[palette]
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.adjustments[0] = 0.06
    shape.fill.solid()
    shape.fill.fore_color.rgb = pal["fill"]
    shape.line.color.rgb = pal["border"]
    shape.line.width = Pt(1.5)

    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP if not center else MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.10)
    tf.margin_bottom = Inches(0.08)

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
    p0.space_after = Pt(4)
    r0 = p0.add_run()
    r0.text = title
    _set_font(r0, title_size, pal["title"], bold=True)

    for ln in lines:
        p = tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
        p.space_after = Pt(2)
        r = p.add_run()
        r.text = ln
        _set_font(r, body_size, pal["body"], bold=False)
    return shape


def add_oval(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    *,
    palette: str = "purple",
    font_size: float = 10,
):
    pal = PALETTES[palette]
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = pal["fill"]
    shape.line.color.rgb = pal["border"]
    shape.line.width = Pt(1.5)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    _set_font(r, font_size, pal["title"], bold=True)
    return shape


def add_arrow(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    *,
    direction: str = "right",
    color: RGBColor = RGBColor(0x64, 0x74, 0x8B),
    label: str = "",
):
    shape_map = {
        "right": MSO_SHAPE.RIGHT_ARROW,
        "down": MSO_SHAPE.DOWN_ARROW,
        "left": MSO_SHAPE.LEFT_ARROW,
    }
    arr = slide.shapes.add_shape(
        shape_map[direction], Inches(left), Inches(top), Inches(width), Inches(height)
    )
    arr.fill.solid()
    arr.fill.fore_color.rgb = color
    arr.line.fill.background()
    if label:
        l_box = slide.shapes.add_textbox(
            Inches(left - 0.35), Inches(top - 0.28), Inches(width + 0.7), Inches(0.26)
        )
        tf = l_box.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = label
        _set_font(r, 8.5, RGBColor(0x47, 0x55, 0x69), bold=True)
    return arr


def add_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    *,
    col_widths: list[float] | None = None,
    header_color: RGBColor = RGBColor(0x0F, 0x17, 0x2A),
    font_size: float = 9.0,
):
    t_shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tbl = t_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_color
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = h
        _set_font(r, font_size, RGBColor(0xFF, 0xFF, 0xFF), bold=True)

    for r_idx, row in enumerate(rows, start=1):
        bg = RGBColor(0xFF, 0xFF, 0xFF) if r_idx % 2 == 1 else RGBColor(0xF8, 0xFA, 0xFC)
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            _set_font(r, font_size, RGBColor(0x1E, 0x29, 0x3B), bold=(c_idx == 0))
    return t_shape


def build_deck(out_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]
    total = 9

    # ------------------------------------------------------------------
    # Slide 1: Overview, Problem Definition & NeoVolt Virtual Scenario
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    add_header(
        s1, 1, total,
        "현황 및 문제 정의 — ATON-RAG 아키텍처 도입 배경",
        "Agentic Tool-Orchestrated Ontology Network RAG  |  Clean-Room 가상 시나리오: 친환경 배터리 기업 '네오볼트(NeoVolt)'",
    )
    add_card(
        s1, 0.5, 1.22, 4.15, 2.38,
        "1. 현업 원천 데이터의 한계 (DX 미비)",
        [
            "• 부서/팀별 독자 폴더·용어·양식 운영 (암묵지 의존)",
            "• 최신 확정 수치가 DB가 아닌 보고서(pptx/pdf) 내 표로 누적",
            "• 엑셀(xlsx)이 미갱신 잠정치인 경우 수치 충돌 빈번",
            "• 질문-경로-모범답안 골든셋(Golden Set) 불충분·누락 다수",
        ],
        palette="rose",
    )
    add_arrow(s1, 4.78, 2.25, 0.45, 0.30, label="결과")
    add_card(
        s1, 5.35, 1.22, 3.25, 2.38,
        "2. 기존 RAG의 구조적 병목",
        [
            "• 후보 문서 무작위 전수 탐색으로 지연",
            "• 키워드 불일치 시(예: '재무성과') 누락",
            "• 수치 환각 검증 부담 가중",
            "• 다중 문서 멀티홉 복합 질의 대응 불가",
        ],
        palette="slate",
    )
    add_arrow(s1, 8.72, 2.25, 0.45, 0.30, label="해결")
    add_card(
        s1, 9.30, 1.22, 3.53, 0.74,
        "해결축 ① Dual-Track (A/B + exp)",
        ["형식 무관 정형(JSON+exp) · 비정형(RAG) 분리"],
        palette="blue", title_size=10.5, body_size=9,
    )
    add_card(
        s1, 9.30, 2.04, 3.53, 0.74,
        "해결축 ② 검색 중심 경량 온톨로지",
        ["exp 주도 엣지 자동 생성 & 파생어 네트워크"],
        palette="purple", title_size=10.5, body_size=9,
    )
    add_card(
        s1, 9.30, 2.86, 3.53, 0.74,
        "해결축 ③ Batch Tool Registry + 멀티홉",
        ["배치 도구 등록 + 런타임 동적 워크플로우 조립"],
        palette="amber", title_size=10.5, body_size=9,
    )

    add_table(
        s1, 0.5, 3.82, 12.333, 2.72,
        ["가상 원천 파일명 (NeoVolt)", "형식", "실제 내부 데이터 구성", "현업 재현 문제 상황 (Conflict)"],
        [
            ["2026_1Q_경영실적_최종본_v3.pptx", "보고서", "slide_1 실적표(매출 4,250억, 영업익 340억 확정) + 요약", "최신 확정 수치가 엑셀이 아닌 PPTX 표에만 존재"],
            ["2026_사업부별_매출집계_임시.xlsx", "테이블", "1Q 잠정 매출 4,120억 (영업이익 컬럼 누락)", "엑셀만 정형 DB로 취급 시 구버전 잠정치 오답 위험"],
            ["202604_배터리원가_분석노트.docx/.pdf", "보고서", "표(리튬 단가 +18.0%) + 울산2공장 수율 저하 서술", "원인(서술)과 수치(표)가 여러 문서에 파편화"],
            ["2026_월별_생산라인_실적.csv / .sqlite", "대용량", "120행 공장·라인별 월간 가동률 및 생산 수율(84.5%)", "대용량 원천 데이터는 전부 JSON 변환 불가"],
        ],
        col_widths=[3.2, 0.95, 4.35, 3.833],
        font_size=9.2,
    )
    add_footer(s1, "Portfolio Principle", "Zero-Core-Pollution: 코어 패키지(packages/)에는 기업명·수치 하드코딩 0건 — 모든 도메인 데이터는 playbooks/와 eval/fixtures/로 격리")

    # ------------------------------------------------------------------
    # Slide 2: Batch Processing Overview (+ Batch Tool Registry)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header(
        s2, 2, total,
        "배치 작업 개요 — 원천데이터 AI-Ready 전처리 & Tool Registry 등록",
        "(1) 형식 무관 추출/분류 → (2A/2B) Dual-Track 1차 가공 → (3) 2차 가공(경량 온톨로지 증강 + Batch Tool Registry 자동 등록)",
    )
    add_card(
        s2, 0.5, 1.55, 2.55, 4.45,
        "원천 데이터 Pool",
        [
            "📄 보고서 형식",
            "  · pptx, docx, pdf",
            "  · 표/차트 + 서술 혼재",
            "",
            "📊 테이블 형식",
            "  · xlsx, csv, parquet, RDB",
            "  · 소규모 표 & 대용량",
        ],
        palette="slate",
    )
    add_arrow(s2, 3.13, 3.55, 0.42, 0.30)
    add_card(
        s2, 3.62, 2.20, 1.95, 3.00,
        "(1) 추출 및 분류",
        [
            "확장자 무관 전수 파싱",
            "",
            "문서 내 데이터 성격별로",
            "정형 Queue vs",
            "비정형 Queue 분리",
            "",
            "(source_doc 공통키 보존)",
        ],
        palette="navy",
        title_size=11,
        body_size=9.0,
    )
    add_arrow(s2, 5.65, 2.40, 0.42, 0.28, label="정형")
    add_arrow(s2, 5.65, 4.70, 0.42, 0.28, label="비정형")

    add_card(
        s2, 6.15, 1.35, 2.85, 2.40,
        "(2A) 1차 가공 — A 경로",
        [
            "• Semi-Ontology JSON 생성",
            "• key : value + 단위/시점/상태",
            "• 고유 맥락 문장(exp) 부여",
            "• 대용량(>50행) → table_meta",
        ],
        palette="blue",
    )
    add_card(
        s2, 6.15, 3.95, 2.85, 2.35,
        "(2B) 1차 가공 — B 경로",
        [
            "• Vector RAG 청크 생성",
            "• BM25 + 벡터 하이브리드 색인",
            "• 동일 source_doc 기반",
            "  linked_a_nodes 교차 태깅",
        ],
        palette="green",
    )
    add_arrow(s2, 9.08, 2.40, 0.42, 0.28)
    add_arrow(s2, 9.08, 4.70, 0.42, 0.28)

    add_card(
        s2, 9.58, 1.35, 3.25, 2.40,
        "(3) 2차 가공: 경량 온톨로지 증강",
        [
            "• exp 주도 개념/지표/인과 엣지 구축",
            "• 확정 > 잠정 `supersedes` 자동 판별",
            "• 불완전 골든셋(질문만) 보조 반영",
            "• SQLite OntologyStore 저장",
        ],
        palette="purple",
    )
    add_card(
        s2, 9.58, 3.95, 3.25, 2.35,
        "Batch Tool Registry 자동 등록",
        [
            "• 적재된 소스·테이블별 전용 툴 스펙",
            "  (Tool Card) 자동 생성 및 등록",
            "• 예: TabularQueryTool(라인실적 DB)",
            "• 런타임 플래너가 검색해 동적 조립",
        ],
        palette="amber",
    )
    add_footer(s2, "Core Idea", "배치 단계에서 지식(Ontology)뿐만 아니라 데이터 접근 도구(Tool Registry)까지 함께 준비해 런타임 에이전틱 워크플로우에 공급")

    # ------------------------------------------------------------------
    # Slide 3: Batch Detail (1) — Format-Agnostic Extract & Classify
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header(
        s3, 3, total,
        "배치 작업 상세 (1) — 형식 무관 원천데이터 추출 및 분류 예시",
        "파일 확장자(pptx vs xlsx)가 아니라 문서 내부 데이터 요소의 성격(정형/대용량/비정형)에 따라 A/B 경로로 정밀 라우팅",
    )
    add_card(
        s3, 0.5, 1.22, 4.10, 1.25,
        "📄 2026_1Q_경영실적_최종본_v3.pptx",
        ["• slide_1 표: 매출 4,250억 / 영업이익 340억 (확정)", "• slide_2 문단: EV셀 출하 증가 및 원가 부담 코멘트"],
        palette="slate", title_size=10.5, body_size=9.0,
    )
    add_card(
        s3, 0.5, 2.58, 4.10, 1.18,
        "📊 2026_사업부별_매출집계_임시.xlsx",
        ["• sheet_1 표: EV셀 2,720억, ESS 1,400억, 합계 4,120억 (잠정)", "• 비고: 영업이익 미기재, 임시 집계 버전"],
        palette="slate", title_size=10.5, body_size=9.0,
    )
    add_card(
        s3, 0.5, 3.88, 4.10, 1.25,
        "📄 202604_배터리원가_분석노트.docx / .pdf",
        ["• 표: 리튬 단가 +18.0%, 울산2공장 수율 84.5%", "• 서술: 초기 라인 안정화 과정에서 수율 저하 발생"],
        palette="slate", title_size=10.5, body_size=9.0,
    )
    add_card(
        s3, 0.5, 5.24, 4.10, 1.22,
        "🗄️ 2026_월별_생산라인_실적.csv / .sqlite",
        ["• 120행 테이블: month, plant, line_id, yield_pct, defect_rate", "• 50행 초과 대용량 원천 데이터"],
        palette="slate", title_size=10.5, body_size=9.0,
    )

    add_arrow(s3, 4.72, 3.65, 0.45, 0.30)
    add_card(
        s3, 5.28, 1.75, 2.55, 4.10,
        "Dual-Track Router",
        [
            "1. OOXML / PDF 파싱",
            "   (외부 라이브러리 없이",
            "    표·문단 구조 복원)",
            "",
            "2. 문장 내 수치 추출",
            "   (extract_inline_metrics)",
            "",
            "3. source_doc + loc",
            "   공통 연결키 유지",
        ],
        palette="navy",
        title_size=11.5,
        body_size=9.2,
    )
    add_arrow(s3, 7.95, 2.00, 0.45, 0.28)
    add_arrow(s3, 7.95, 3.70, 0.45, 0.28)
    add_arrow(s3, 7.95, 5.40, 0.45, 0.28)

    add_card(
        s3, 8.50, 1.25, 4.33, 1.60,
        "A 경로 Queue: APathFact (소규모 정형)",
        [
            "• 보고서 표(pptx/docx/pdf) + 요약 xlsx 셀 + 본문 수치",
            "• 예: 매출액=4,250억(확정) vs 매출액=4,120억(잠정)",
        ],
        palette="blue",
    )
    add_card(
        s3, 8.50, 3.05, 4.33, 1.60,
        "B 경로 Queue: BPathChunk (비정형 서술)",
        [
            "• 슬라이드/문단 단위 원인 분석·경영진 코멘트",
            "• 예: '울산2공장 초기 가동 수율 저하로 원가 상승'",
        ],
        palette="green",
    )
    add_card(
        s3, 8.50, 4.85, 4.33, 1.60,
        "A 경로 Queue: APathTableMeta (대용량)",
        [
            "• 50행 초과 CSV/Parquet/SQLite RDB 스키마 & 통계",
            "• Tool Registry에 TabularQueryTool 타겟으로 등록",
        ],
        palette="amber",
    )
    add_footer(s3, "Routing Key", "동일 보고서(예: 경영실적_최종본_v3.pptx) 내 표는 A 경로, 요약 코멘트는 B 경로로 나뉘되 'source_doc'로 항상 재결합 가능")

    # ------------------------------------------------------------------
    # Slide 4: Batch Detail (2A) — A Path (JSON + exp)
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header(
        s4, 4, total,
        "배치 작업 상세 (2A) — 1차 가공: A 경로 (JSON + exp 맥락 문장)",
        "단순 Key:Value의 문맥 유실 한계를 해결하기 위해, LLM이 전후 문맥을 요약한 한 줄 설명 메타데이터(`exp`)를 부여",
    )
    add_card(
        s4, 0.5, 1.25, 2.75, 2.55,
        "정형 데이터 Queue",
        ["• 보고서 표 / 차트", "• 본문 내 정량 수치", "• 엑셀 시트 데이터", "• 기준시점·단위 혼재"],
        palette="slate",
    )
    add_arrow(s4, 3.35, 2.38, 0.42, 0.28)
    add_card(
        s4, 3.87, 1.25, 3.55, 2.55,
        "LLM 구조화 + exp 생성",
        [
            "1. key : value + numeric_value 정규화",
            "2. status(confirmed/provisional) 추론",
            "3. 주변 문맥을 읽어 타 데이터와 구분되는",
            "   고유 식별 설명문(`exp`) 한 줄 생성",
            "4. DIA_USE_LLM=0 시 결정론적 템플릿 보장",
        ],
        palette="blue",
    )
    add_arrow(s4, 7.52, 2.38, 0.42, 0.28)
    add_card(
        s4, 8.04, 1.25, 4.79, 2.55,
        "A 경로 JSON 산출물 (A-041 예시)",
        [
            '{  "node_id": "A-041",',
            '   "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",',
            '   "loc": "slide_1/table_1",  "key": "영업이익",',
            '   "value": "340억원", "as_of": "2026Q1", "status": "confirmed",',
            '   "exp": "네오볼트 2026Q1 확정 영업이익: 340억원',
            '           (비교 기준 2025Q4: 410억원) [slide_1/table_1]" }',
        ],
        palette="dark_code",
        title_size=11,
        body_size=8.8,
    )

    add_table(
        s4, 0.5, 4.10, 12.333, 2.40,
        ["비교 항목", "기존 단순 Key : Value JSON", "exp 메타데이터 결합 A 경로 JSON (ATON-RAG)"],
        [
            ["저장 형태", "{\"영업이익\": 340}  /  {\"매출\": 4120}", "key/value + 단위/시점/상태 + 한 줄 고유 설명문(`exp`)"],
            ["발생 문제 / 효과", "어느 분기·잠정치인지 확정치인지 구분 불가 → 오인용·수치 충돌", "엔티티·시점·확정성·비교맥락이 명시되어 고유성(Uniqueness) 확보"],
            ["온톨로지 확장성", "키워드 완전 일치 외에는 개념 간 연결 불가능", "`exp` 문장이 2차 가공에서 개념·인과·supersedes 엣지를 자동 생성하는 재료"],
        ],
        col_widths=[2.1, 4.6, 5.633],
        header_color=RGBColor(0x1E, 0x3A, 0x8A),
        font_size=9.5,
    )
    add_footer(s4, "Why exp Matters", "현업 데이터에 통일된 스키마가 없어도 `exp` 한 줄이 각 정형 팩트에 명확한 좌표와 의미를 부여하여 검색·온톨로지 연결의 주축이 됨")

    # ------------------------------------------------------------------
    # Slide 5: Batch Detail (2B) — B Path (RAG Chunks + A-B Linkage)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header(
        s5, 5, total,
        "배치 작업 상세 (2B) — 1차 가공: B 경로 (RAG 청크 + A-B 교차 연결)",
        "B 경로는 '왜(원인·배경·맥락)'를 찾고, 동일 `source_doc`로 연결된 A 경로는 수치 환각을 차단하는 팩트 앵커(Fact Anchor) 수행",
    )
    add_card(
        s5, 0.5, 1.25, 2.75, 2.55,
        "비정형 데이터 Queue",
        ["• 보고서 요약 서술", "• 원가/수율 이슈 분석", "• 경영진 코멘트 문단", "• 위치 메타(loc) 포함"],
        palette="slate",
    )
    add_arrow(s5, 3.35, 2.38, 0.42, 0.28)
    add_card(
        s5, 3.87, 1.25, 3.55, 2.55,
        "하이브리드 색인 & A-B 링크 바인딩",
        [
            "1. 슬라이드/문단 단위 청킹 + 위치 태깅",
            "2. SQLite BM25 + 128차원 LocalHash/API",
            "   벡터 임베딩 동시 색인 (search_hybrid)",
            "3. 동일 source_doc의 A 노드 ID 목록을",
            "   `linked_a_nodes` 필드로 직접 바인딩",
        ],
        palette="green",
    )
    add_arrow(s5, 7.52, 2.38, 0.42, 0.28)
    add_card(
        s5, 8.04, 1.25, 4.79, 2.55,
        "B 경로 RAG 청크 (B-112 예시)",
        [
            '{  "chunk_id": "B-112",',
            '   "source_doc": "202604_배터리원가_분석노트.docx",',
            '   "loc": "section_1",',
            '   "text": "둘째, 울산2공장 신규 라인의 초기 가동 수율이',
            '            84.5%로 저하되며 제조원가 부담이 확대되었다.",',
            '   "linked_a_nodes": ["A-095", "A-096"]  }',
        ],
        palette="dark_code",
        title_size=11,
        body_size=8.8,
    )

    add_card(
        s5, 0.5, 4.10, 6.00, 2.40,
        "🔗 A ↔ B 교차 검증 메커니즘 (Hallucination Gate)",
        [
            "• 문제: 일반 벡터 RAG만 쓰면 문장 속 구버전 수치나 추정치를 그대로 인용",
            "• 해결: B 경로 청크 검색 시 `linked_a_nodes` 및 `same_source_doc`로",
            "        연결된 A 경로 확정 팩트를 즉시 대조하여 최신성·정확성 검증",
        ],
        palette="blue",
    )
    add_card(
        s5, 6.83, 4.10, 6.00, 2.40,
        "🔍 한국어 조사 분해 + 하이브리드 검색",
        [
            "• BM25 키워드 점수(α=0.6) + 코사인 벡터 유사도(1-α=0.4) 결합",
            "• 한국어 조사/어미 분리 토크나이징 + 바이그램 해시 임베딩 지원",
            "• 오프라인(DIA_USE_LLM=0) 환경에서도 외부 API 없이 즉시 검색 가능",
        ],
        palette="purple",
    )
    add_footer(s5, "Synergy", "B 경로(원인·서술)와 A 경로(확정 수치)가 `source_doc`와 `linked_a_nodes`로 결속되어 근거 없는 수치 답변을 원천 차단")

    # ------------------------------------------------------------------
    # Slide 6: Batch Detail (3) — Lightweight Ontology & Tool Registry
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header(
        s6, 6, total,
        "배치 작업 상세 (3) — 2차 가공: 검색 중심 경량 온톨로지 & Tool Registry",
        "정식 OWL 대신 `exp` 중심으로 엣지(관계)를 자동 생성하고, 불완전 골든셋을 보조 보강하며, 런타임 도구를 Tool Registry에 등록",
    )
    # Left Graph Container
    graph_bg = s6.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.18), Inches(7.15), Inches(5.40)
    )
    graph_bg.adjustments[0] = 0.03
    graph_bg.fill.solid()
    graph_bg.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
    graph_bg.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    add_oval(s6, 2.75, 1.32, 2.65, 0.62, "Concept: 재무성과 / 수익성", palette="purple", font_size=10)
    add_arrow(s6, 1.65, 2.02, 0.25, 0.30, direction="down", label="derived_from")
    add_arrow(s6, 3.95, 2.02, 0.25, 0.30, direction="down", label="derived_from")
    add_arrow(s6, 6.00, 2.02, 0.25, 0.30, direction="down", label="caused_by")

    add_oval(s6, 0.85, 2.38, 1.85, 0.56, "Concept: 매출액", palette="purple", font_size=9.5)
    add_oval(s6, 3.15, 2.38, 1.85, 0.56, "Concept: 영업이익", palette="purple", font_size=9.5)
    add_oval(s6, 5.20, 2.38, 2.25, 0.56, "Concept: 리튬단가 / 수율", palette="purple", font_size=9.5)

    add_arrow(s6, 1.65, 3.00, 0.24, 0.28, direction="down", label="has_metric")
    add_arrow(s6, 3.95, 3.00, 0.24, 0.28, direction="down", label="has_metric")
    add_arrow(s6, 6.15, 3.00, 0.24, 0.28, direction="down", label="related_to")

    add_card(
        s6, 0.65, 3.35, 2.25, 1.25,
        "A-040: 매출 4,250억",
        ["2026Q1 확정 (pptx)", "exp 보유 ★ 채택"],
        palette="blue", title_size=10, body_size=8.5,
    )
    add_card(
        s6, 0.65, 5.08, 2.25, 1.22,
        "A-088: 매출 4,120억",
        ["2026Q1 잠정 (임시 xlsx)", "✕ supersedes로 배제"],
        palette="rose", title_size=10, body_size=8.5,
    )
    add_arrow(s6, 1.65, 4.65, 0.24, 0.38, direction="down", color=RGBColor(0xE1, 0x1D, 0x48), label="supersedes")

    add_card(
        s6, 3.05, 3.35, 2.05, 1.25,
        "A-041: 영업이익 340억",
        ["2026Q1 확정 (pptx)", "전기 410억 (-17.1%)"],
        palette="blue", title_size=10, body_size=8.5,
    )
    add_card(
        s6, 3.05, 5.08, 2.05, 1.22,
        "B-112: 원인 청크",
        ["수율 84.5% 저하 서술", "same_source_doc 연결"],
        palette="green", title_size=10, body_size=8.5,
    )
    add_card(
        s6, 5.25, 3.35, 2.22, 1.25,
        "A-TBL-01: 라인실적",
        ["120행 CSV / SQLite", "query_ref 메타 등록"],
        palette="amber", title_size=10, body_size=8.5,
    )
    add_card(
        s6, 5.25, 5.08, 2.22, 1.22,
        "골든셋 (부가 힌트)",
        ["질문만 있거나 경로 누락", "golden_hint 가중치만 보강"],
        palette="slate", title_size=9.8, body_size=8.3,
    )

    # Right Side: Batch Tool Registry Table
    add_table(
        s6, 7.82, 1.18, 5.01, 3.85,
        ["Tool ID (Batch Registered)", "배치 등록 트리거 & 역할"],
        [
            ["OntologyExpandTool", "온톨로지 빌드 완료 시 등록 · 파생어 전개 및 N-hop 탐색"],
            ["APathFactTool", "A 경로 적재 시 등록 · 확정 수치 및 supersedes 필터링"],
            ["BPathRagTool", "IndexDB 색인 시 등록 · BM25+벡터 하이브리드 검색"],
            ["TabularQueryTool", "대용량(>50행) 감지 시 등록 · Read-Only SQL/CSV 집계"],
            ["CrossCheckTool", "검증 룰 활성화 · A↔B 수치 대조 + derive.OPS 연산"],
        ],
        col_widths=[1.85, 3.16],
        header_color=RGBColor(0x92, 0x40, 0x0E),
        font_size=8.6,
    )
    add_card(
        s6, 7.82, 5.18, 5.01, 1.40,
        "왜 '정식 온톨로지'가 아닌 '검색 중심 경량 온톨로지'인가?",
        [
            "• 현업 골든셋은 질문만 있거나 경로/정답이 비어있는 경우가 빈번",
            "• `exp` 문장 기반 자동 엣지를 주축(Primary)으로 삼고 골든셋은 선택 보강",
            "• 모든 리프 노드가 A/B/Tool과 직결되어 빠른 후보 네트워크 호출 가능",
        ],
        palette="purple", title_size=10, body_size=8.5,
    )
    add_footer(s6, "2nd Stage Augmentation", "2차 가공을 통해 '무엇을 찾을지(온톨로지)'와 '어떤 도구로 조회할지(Batch Tool Registry)'가 하나로 결합됨")

    # ------------------------------------------------------------------
    # Slide 7: Runtime Query (1) — Keyword Expansion & Ontology Network
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header(
        s7, 7, total,
        "실시간 질의 처리 (1) — 파생어 전개 & 온톨로지 네트워크 탐색",
        "질의의 추상 키워드('재무성과', '수익성')를 하위 세목 파생어로 펼쳐 온톨로지 내 잠재 데이터를 전수 포착하고 최신성 선별",
    )
    add_card(
        s7, 0.5, 1.18, 12.333, 0.72,
        "💬 사용자 복합 질의 입력 (골든셋 미등록 질의)",
        ['"2026년 1분기 재무성과가 전분기 대비 어떻게 변했고, 특히 수익성 변화의 핵심 원인이 뭐야?"'],
        palette="navy", title_size=10, body_size=10.5,
    )
    add_arrow(s7, 6.50, 1.94, 0.30, 0.24, direction="down")

    add_card(
        s7, 0.5, 2.22, 3.15, 1.25,
        "① 핵심 키워드 추출",
        ["• 키워드 1:  재무성과", "• 키워드 2:  수익성", "(원문과 단어가 달라도 포착)"],
        palette="purple",
    )
    add_arrow(s7, 3.74, 2.70, 0.42, 0.28, label="전개")
    add_card(
        s7, 4.25, 2.22, 8.58, 1.25,
        "② 파생어(하위 세목) 전개 — Keyword & Concept Expansion",
        [
            "▶ [재무성과] 파생어:  매출액  ·  영업이익  ·  당기순이익  ·  영업이익률  ·  전분기",
            "▶ [수익성]   파생어:  영업이익률  ·  제조원가  ·  리튬 단가  ·  울산2공장 수율  ·  불량률",
        ],
        palette="purple",
    )
    add_arrow(s7, 6.50, 3.52, 0.30, 0.24, direction="down", label="③ N-hop 네트워크 동시 탐색")

    add_card(
        s7, 0.5, 3.84, 7.60, 2.70,
        "④ 채택된 온톨로지 네트워크 후보 Set (확정 A + 원인 B + 대용량 Table)",
        [
            "• [A-040] 매출액: 4,250억원 (2026Q1 확정 — 2026_1Q_경영실적_최종본_v3.pptx) ★",
            "• [A-041] 영업이익: 340억원 (2026Q1 확정 — 전기 410억원 대비 -17.1%) ★",
            "• [A-095] 리튬 단가: 14.75 USD/kg (+18.0% QoQ — 배터리원가_분석노트.docx)",
            "• [B-112] 울산2공장 초기 가동 수율 저하(84.5%) 및 원가 상승 서술 청크",
            "• [A-TBL-01] 2026_월별_생산라인_실적.csv (120행 생산/수율 테이블 메타 연결)",
        ],
        palette="blue", title_size=11, body_size=9.2,
    )
    add_card(
        s7, 8.35, 3.84, 4.48, 2.70,
        "✕ 자동 배제된 잠정 데이터 (supersedes)",
        [
            "• [A-088] 매출액: 4,120억원",
            "  출처: 2026_사업부별_매출집계_임시.xlsx",
            "  사유: confirmed_over_provisional",
            "",
            "• 온톨로지 그래프 상 `A-040 --[supersedes]--> A-088`",
            "  엣지에 의해 수치 채택에서 자동 배제 및 감사 로그 기록",
        ],
        palette="rose", title_size=11, body_size=9.0,
    )
    add_footer(s7, "Search Coverage", "파생어 전개를 통해 '재무성과'라는 포괄적 질문에서도 매출·영업이익·리튬단가·공장수율까지 한 번에 네트워크로 연결")

    # ------------------------------------------------------------------
    # Slide 8: Runtime Query (2) — Dynamic Multi-Hop & Synthesized Answer
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header(
        s8, 8, total,
        "실시간 질의 처리 (2) — Tool Registry 기반 동적 멀티홉 & 통합 답변",
        "DynamicWorkflowPlanner가 Tool Registry에서 도구를 선택·배치하고, 중간 결과에 따라 Re-Hop을 동적 추가 후 Python 결정론 연산 수행",
    )
    add_card(
        s8, 0.5, 1.18, 6.75, 0.90,
        "🧠 DynamicWorkflowPlanner (Tool Registry 검색 & 워크플로우 조립)",
        ["질의 의도(성과 비교 + 원인 분석) 분석 → 예산(MAX_HOPS=3) 내 도구 체인 동적 편성"],
        palette="amber", title_size=10.5, body_size=9.0,
    )
    add_arrow(s8, 3.72, 2.12, 0.25, 0.22, direction="down")
    add_card(
        s8, 0.5, 2.38, 6.75, 1.18,
        "[Hop 1] 지표 수집 & 최신성 필터링",
        [
            "• Tools: OntologyExpandTool + APathFactTool",
            "• 결과: 매출 4,250억(+5.2% ↑) vs 영업이익 340억(-17.1% ↓) 지표 괴리 포착!",
        ],
        palette="blue", title_size=10.5, body_size=9.0,
    )
    add_arrow(s8, 3.72, 3.60, 0.25, 0.22, direction="down", label="괴리 감지 → 동적 Re-Hop")
    add_card(
        s8, 0.5, 3.86, 6.75, 1.25,
        "[Hop 2] 원인 RAG 심층 탐색 + 대용량 테이블 드릴다운",
        [
            "• Tools: BPathRagTool + TabularQueryTool(plant='울산2공장' 자동 필터)",
            "• 결과: 리튬 단가 +18.0% & 울산2공장 26Q1 평균 수율 84.5% (전기 91.2%) 집계",
        ],
        palette="green", title_size=10.5, body_size=9.0,
    )
    add_arrow(s8, 3.72, 5.15, 0.25, 0.22, direction="down")
    add_card(
        s8, 0.5, 5.41, 6.75, 1.14,
        "[Cross-Check & Derive] 환각 대조 검증 + 무LLM Python 연산",
        [
            "• Tools: CrossCheckTool + derive.OPS (qoq_pct, ratio, diff)",
            "• B 경로 서술 ↔ A 경로 확정 수치 교차 확인 + 영업이익률 8.0%(-2.1%p) 계산",
        ],
        palette="purple", title_size=10.5, body_size=9.0,
    )

    # Right Side: Final Answer Card + Embedded Table
    ans_bg = s8.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.50), Inches(1.18), Inches(5.333), Inches(5.37)
    )
    ans_bg.adjustments[0] = 0.03
    ans_bg.fill.solid()
    ans_bg.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    ans_bg.line.color.rgb = PALETTES["navy"]["border"]
    ans_bg.line.width = Pt(1.8)

    add_card(
        s8, 7.68, 1.32, 4.97, 0.80,
        "📝 최종 통합 답변 예시 (Synthesize + Scorecard PASS)",
        ["※ `2026_사업부별_매출집계_임시.xlsx` 잠정치(4,120억) 배제"],
        palette="slate", title_size=10.5, body_size=8.8,
    )
    add_table(
        s8, 7.68, 2.22, 4.97, 1.75,
        ["항목 (확정)", "2025Q4", "2026Q1", "QoQ (Python)"],
        [
            ["매출액", "4,040억", "4,250억", "+5.2%"],
            ["영업이익", "410억", "340억", "-17.1%"],
            ["영업이익률", "10.1%", "8.0%", "-2.1%p"],
        ],
        col_widths=[1.45, 1.12, 1.12, 1.28],
        header_color=RGBColor(0x1E, 0x3A, 0x8A),
        font_size=8.8,
    )
    add_card(
        s8, 7.68, 4.10, 4.97, 2.30,
        "2. 수익성 하락 핵심 원인 & 원천 출처",
        [
            "• 원자재 상승: 1Q 리튬 매입 단가 전분기 대비 +18.0% 급등",
            "  (출처: 202604_배터리원가_분석노트.docx / pdf)",
            "• 초기 수율 저하: 울산2공장 26Q1 평균 수율 84.5% 기록",
            "  (전분기 91.2% 대비 -6.7%p, 120행 실적 CSV 동적 조회)",
            "• 품질 스코어카드: Quality PASS | Anchor Rate 100%",
        ],
        palette="green", title_size=10, body_size=8.6,
    )
    add_footer(s8, "Result Integrity", "모든 수치 연산은 Python `derive.OPS`가 수행하고 B 경로 원인 분석과 대용량 테이블 집계까지 단일 답변으로 통합")

    # ------------------------------------------------------------------
    # Slide 9: Appendix — Hybrid Table Architecture (Tier 1 vs Tier 2)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header(
        s9, 9, total,
        "부록 — 테이블 형식 데이터(xlsx · parquet · RDB) 2-Tier 하이브리드 전략",
        "Q. '수만 행짜리 Parquet이나 RDB 테이블도 전부 A 경로 JSON으로 바꾸나요?' → 행 수 임계값 기준 2-Tier 분리 + Tool Registry 연동",
    )
    add_card(
        s9, 3.60, 1.22, 6.13, 0.82,
        "배치 라우팅 판단 게이트 (table_row_threshold = 50행)",
        ["원천 테이블(xlsx, csv, parquet, sqlite RDB)의 행 규모를 검사하여 1차 가공 방식 분기"],
        palette="navy", title_size=11, body_size=9.5, center=True,
    )
    add_arrow(s9, 3.30, 2.08, 0.30, 0.28, direction="down", label="≤ 50행")
    add_arrow(s9, 9.70, 2.08, 0.30, 0.28, direction="down", label="> 50행")

    add_card(
        s9, 0.5, 2.42, 5.95, 2.35,
        "Tier 1: 소규모 요약 테이블 → APathFact 직접 변환",
        [
            "• 보고서 내부 표, 요약 시트(xlsx) 등 50행 이하 테이블",
            "• 각 셀/지표 단위를 직접 A 경로 JSON(`key:value` + `exp`) 노드로 변환",
            "• 온톨로지 그래프에 팩트 값이 즉시 적재되어 O(1) 조회 가능",
            "• 예: `2026_사업부별_매출집계_임시.xlsx` (3행)",
        ],
        palette="blue", title_size=11, body_size=9.3,
    )
    add_card(
        s9, 6.88, 2.42, 5.95, 2.35,
        "Tier 2: 대용량 원천 테이블 → APathTableMeta + Tool 등록",
        [
            "• 50행 초과 `csv`, `parquet`, `sqlite/RDB` 테이블 대상",
            "• 데이터 본문 대신 스키마·컬럼·기간 범위·요약 통계·`query_ref`와 `exp`만 등록",
            "• 동시에 Batch Tool Registry에 `TabularQueryTool` 타겟으로 자동 등록",
            "• 컨텍스트 및 온톨로지 그래프 비대화를 원천 방지",
        ],
        palette="amber", title_size=11, body_size=9.3,
    )

    add_card(
        s9, 0.5, 4.95, 6.45, 1.62,
        "A-TBL-01 메타 노드 (그래프 적재 형태)",
        [
            '{ "node_id": "A-TBL-01", "record_type": "table_meta",',
            '  "columns": ["month", "plant", "line_id", "yield_pct", "defect_rate_pct"],',
            '  "period_range": "2025-04 ~ 2026-03", "row_count": 120,',
            '  "query_ref": "csv://.../2026_월별_생산라인_실적.csv" }',
        ],
        palette="dark_code", title_size=10, body_size=8.6,
    )
    add_arrow(s9, 7.05, 5.60, 0.42, 0.28, label="런타임 호출")
    add_card(
        s9, 7.57, 4.95, 5.26, 1.62,
        "TabularQueryTool 실시간 Read-Only 조회 결과",
        [
            "• 온톨로지 탐색에서 A-TBL-01 포착 시 에이전트가 즉시 호출",
            "• 컨텍스트 내 '울산2공장' 자동 필터 → 120행 중 36행 추출",
            "• 분기 집계: 2025Q4 avg_yield=91.2% → 2026Q1 avg_yield=84.5%",
        ],
        palette="green", title_size=10, body_size=8.8,
    )
    add_footer(s9, "Unified Entry Point", "보고서 속 표든, 수만 행 Parquet/RDB든 모두 'A 경로 + exp + 온톨로지'라는 단일 진입점으로 일관되게 탐색")

    prs.save(str(out_path))
    print(f"Saved {len(prs.slides)} slides to {out_path}")


if __name__ == "__main__":
    target = Path(__file__).resolve().parent / "aton_rag_portfolio_slides.pptx"
    build_deck(target)
