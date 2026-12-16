"""Unit tests for lightweight ocr-lite 3-tier pluggable PDF parser backend."""

from __future__ import annotations

import json
import sys
import types
from pathlib import Path

from parse_harness import parse_client
from tests.test_parse_harness import _create_synthetic_pdf


def test_default_pypdf_fallback_records_backend(tmp_path: Path) -> None:
    pdf_path = _create_synthetic_pdf(tmp_path / "sample.pdf", pages_count=1)
    out_dir = tmp_path / "parsed_default"
    parse_client.parse_pdf_to_dir(pdf_path, out_dir, split_if_large=False)

    job = json.loads((out_dir / "job.json").read_text(encoding="utf-8"))
    assert job["parser_backend"] == "pypdf_fallback"
    assert job["n_blocks"] >= 1


def test_ocr_lite_extracts_tables_and_runs_ocr_only_on_scanned_pages(tmp_path: Path, monkeypatch) -> None:
    pdf_path = _create_synthetic_pdf(tmp_path / "mixed.pdf", pages_count=2)
    out_dir = tmp_path / "parsed_lite"

    class FakePage:
        def __init__(self, idx: int) -> None:
            self.idx = idx

        def extract_tables(self):
            if self.idx == 0:
                return [[["항목", "2026Q1"], ["매출액", "4,250억원"]]]
            return []

        def extract_text(self) -> str:
            # Page 0 is digital text (>= 20 chars); Page 1 simulates a scanned image page (< 20 chars).
            return "Digital earnings summary with sufficient native text." if self.idx == 0 else "   "

    class FakePDF:
        def __init__(self) -> None:
            self.pages = [FakePage(0), FakePage(1)]

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    fake_pdfplumber = types.SimpleNamespace(open=lambda _path: FakePDF())
    monkeypatch.setitem(sys.modules, "pdfplumber", fake_pdfplumber)

    ocr_pages_called: list[int] = []

    def fake_rapidocr(_pdf: Path, page_idx: int) -> list[str]:
        ocr_pages_called.append(page_idx)
        return ["[OCR] 스캔 페이지 각주: 코마츠테크 5월 10일 납품"]

    monkeypatch.setattr(parse_client, "_run_rapidocr_on_page", fake_rapidocr)

    parse_client.parse_pdf_to_dir(pdf_path, out_dir, split_if_large=False)

    job = json.loads((out_dir / "job.json").read_text(encoding="utf-8"))
    assert job["parser_backend"] == "ocr_lite"
    assert job["n_grid"] == 1
    assert ocr_pages_called == [1]

    md_text = (out_dir / "document.md").read_text(encoding="utf-8")
    assert "4,250억원" in md_text
    assert "코마츠테크 5월 10일 납품" in md_text
