"""Phase C Gate Tests — PDF Split Parse, Batch Ingest, Ingest Quality.

Gate Requirements (§18.2 row C):
- Split merge unit test PASS.
- Ingest on 1 synthetic PDF produces status != 'pdf_fallback'.
- strict=1 mode exits 0 on valid ingestion; exits 1 on failure.
"""

from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from eval.batch_ingest import (
    classify_file_ingest,
    grid_has_period_headers,
    needs_structural_check,
    run_batch_ingest,
)
from parse_harness.chart_router import route_chart_blocks
from parse_harness.parse_client import parse_pdf_to_dir
from parse_harness.pdf_split_parse import (
    build_split_ranges,
    merge_split_chunks,
    pdf_stats,
    should_split_pdf,
    slice_pdf,
)
from pypdf import PdfReader, PdfWriter


def _create_synthetic_pdf(out_path: Path, pages_count: int = 1) -> Path:
    """Helper to generate a valid synthetic PDF with tabular text."""
    writer = PdfWriter()

    # Minimal single page PDF template
    base_pdf_text = """%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length 120 >>
stream
BT
/F1 12 Tf
100 700 Td
(2099Q9 Authoritative Earnings) Tj
0 -20 Td
(Item | 2099Q9 | 2099Q8) Tj
0 -20 Td
(Revenue | 1,234 | 1,100) Tj
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000244 00000 n 
0000000416 00000 n 
trailer
<< /Size 6 /Root 1 0 R >>
startxref
495
%%EOF
"""
    single_page = PdfReader(BytesIO(base_pdf_text.encode("latin-1"))).pages[0]

    for _ in range(pages_count):
        writer.add_page(single_page)

    with open(out_path, "wb") as f:
        writer.write(f)

    return out_path


# =====================================================================
# 1. Split & Merge Unit Tests (§18.2 Gate 1)
# =====================================================================


def test_build_split_ranges() -> None:
    # 120 pages, chunk 50, overlap 2 -> step 48
    ranges = build_split_ranges(120, chunk_pages=50, overlap_pages=2)
    assert ranges == [(0, 50), (48, 98), (96, 120)]

    # Edge cases
    assert build_split_ranges(0) == []
    assert build_split_ranges(30, chunk_pages=50) == [(0, 30)]


def test_merge_split_chunks_dedupe_and_page_offset() -> None:
    split_ranges = [(0, 2), (1, 3)]

    chunk_0 = [
        {"id": "b1", "type": "text", "text": "Page 1 intro", "page": 0},
        {"id": "b2", "type": "grid", "headers": ["A", "B"], "rows": [{"A": "1", "B": "2"}], "page": 1},
    ]

    chunk_1 = [
        # Duplicate of chunk_0's grid on page 1 (since chunk 1 starts at page 1)
        {"id": "b2_dup", "type": "grid", "headers": ["A", "B"], "rows": [{"A": "1", "B": "2"}], "page": 0},
        {"id": "b3", "type": "text", "text": "Page 3 outro", "page": 1},
    ]

    merged = merge_split_chunks([chunk_0, chunk_1], split_ranges)

    # Chunk 0: b1 page=0, b2 page=1
    # Chunk 1: b2_dup page 0+1=1 (deduped!), b3 page 1+1=2
    assert len(merged) == 3

    assert merged[0]["text"] == "Page 1 intro"
    assert merged[0]["page"] == 0

    assert merged[1]["type"] == "grid"
    assert merged[1]["page"] == 1

    assert merged[2]["text"] == "Page 3 outro"
    assert merged[2]["page"] == 2


def test_should_split_pdf() -> None:
    assert should_split_pdf(pages=100, size_bytes=1000, max_pages=80) is True
    assert should_split_pdf(pages=50, size_bytes=10 * 1024 * 1024, max_mb=8.0) is True
    assert should_split_pdf(pages=50, size_bytes=1000, max_pages=80, max_mb=8.0) is False


def test_slice_pdf(tmp_path: Path) -> None:
    src_pdf = tmp_path / "multi_page.pdf"
    _create_synthetic_pdf(src_pdf, pages_count=4)

    stats = pdf_stats(src_pdf)
    assert stats["pages"] == 4

    sliced = tmp_path / "sliced.pdf"
    slice_pdf(src_pdf, start_page=1, end_page=3, out_path=sliced)

    sliced_stats = pdf_stats(sliced)
    assert sliced_stats["pages"] == 2


# =====================================================================
# 2. Ingest on 1 Synthetic PDF != pdf_fallback (§18.2 Gate 2)
# =====================================================================


def test_ingest_synthetic_pdf_not_fallback(tmp_path: Path) -> None:
    pdf_path = tmp_path / "authoritative_earnings.pdf"
    _create_synthetic_pdf(pdf_path, pages_count=1)

    parsed_dir = tmp_path / "parsed" / "authoritative_earnings"
    parse_pdf_to_dir(pdf_path, parsed_dir)

    # Verify parsed artifacts exist
    assert (parsed_dir / "chunks.jsonl").exists()
    assert (parsed_dir / "document.md").exists()
    assert (parsed_dir / "job.json").exists()

    manifest = {
        "agent_id": "test_tenant",
        "files": [
            {
                "rel_path": "authoritative/authoritative_earnings.pdf",
                "local_path": str(pdf_path),
                "tags": ["authoritative_structured"],
            }
        ],
    }

    report = run_batch_ingest(
        agent_id="test_tenant",
        manifest_data=manifest,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "eval",
        strict=False,
    )

    assert report["total_files"] == 1
    file_record = report["files"][0]

    # Gate assertion: Must NOT be pdf_fallback!
    assert file_record["status"] != "pdf_fallback"
    assert file_record["status"] in ("pdf_normalized_grid", "pdf_normalized_text")
    assert file_record["structural_pass"] is True
    assert report["incomplete_total"] == 0
    assert report["tenants_failed"] == 0

    # Verify report JSON was created
    report_file = tmp_path / "eval" / "ingest_quality_test_tenant.json"
    assert report_file.exists()


# =====================================================================
# 3. Strict Mode Validation (§18.2 Gate 3)
# =====================================================================


def test_batch_ingest_strict_mode_success(tmp_path: Path) -> None:
    pdf_path = tmp_path / "clean.pdf"
    _create_synthetic_pdf(pdf_path, pages_count=1)

    manifest = {
        "agent_id": "demo_corp",
        "files": [
            {
                "rel_path": "clean.pdf",
                "local_path": str(pdf_path),
                "tags": ["authoritative_structured"],
            }
        ],
    }

    # Should exit 0 without exception
    report = run_batch_ingest(
        agent_id="demo_corp",
        manifest_data=manifest,
        cache_dir=tmp_path / "cache",
        output_dir=tmp_path / "eval",
        strict=True,
    )
    assert report["tenants_failed"] == 0


def test_batch_ingest_strict_mode_failure_on_fallback(tmp_path: Path) -> None:
    # A non-existent file will result in empty blocks and error/pdf_fallback
    manifest = {
        "agent_id": "failing_tenant",
        "files": [
            {
                "rel_path": "missing.pdf",
                "local_path": str(tmp_path / "non_existent.pdf"),
                "tags": ["authoritative_structured"],
            }
        ],
    }

    # Strict mode must exit with code 1
    with pytest.raises(SystemExit) as exc_info:
        run_batch_ingest(
            agent_id="failing_tenant",
            manifest_data=manifest,
            cache_dir=tmp_path / "cache",
            output_dir=tmp_path / "eval",
            strict=True,
        )
    assert exc_info.value.code == 1


# =====================================================================
# 4. Structural QA and Chart Router Tests
# =====================================================================


def test_structural_period_header_qa() -> None:
    valid_grid = {"headers": ["항목", "2099Q9", "2099Q8"]}
    assert grid_has_period_headers(valid_grid) is True

    valid_qoq = {"headers": ["항목", "금액", "QoQ"]}
    assert grid_has_period_headers(valid_qoq) is True

    invalid_grid = {"headers": ["이름", "소속", "비고"]}
    assert grid_has_period_headers(invalid_grid) is False

    assert needs_structural_check(["authoritative_structured"], ".pdf", n_grid=1) is True
    assert needs_structural_check(["narrative_only"], ".pdf", n_grid=1) is False
    assert needs_structural_check(["authoritative_structured"], ".pdf", n_grid=0) is False


def test_chart_router() -> None:
    blocks = [
        {
            "id": "g1",
            "type": "grid",
            "headers": ["X", "Y"],
            "rows": [{"X": "-", "Y": ""}],  # Mostly empty -> incomplete series
        },
        {
            "id": "t1",
            "type": "text",
            "text": "[그림 1] 주요 실적 추이",
        },
    ]

    routed = route_chart_blocks(blocks)
    assert routed[0]["chart_route"] == "route_b_structurer"
    assert routed[1]["chart_cue"] is True
