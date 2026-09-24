"""Shared test fixtures for Phase A tests."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def tmp_dir(tmp_path: Path) -> Path:
    """Provide a temporary directory."""
    return tmp_path


@pytest.fixture
def synthetic_grid_blocks() -> list[dict[str, Any]]:
    """Synthetic grid blocks for testing extraction — fictional data only."""
    return [
        {
            "id": "grid_001",
            "type": "grid",
            "headers": ["항목", "2099Q9", "2099Q8", "QoQ"],
            "rows": [
                {"항목": "총매출", "2099Q9": "1,234", "2099Q8": "1,100", "QoQ": "12.2%"},
                {"항목": "영업이익", "2099Q9": "456", "2099Q8": "400", "QoQ": "14.0%"},
                {"항목": "순이익", "2099Q9": "321", "2099Q8": "290", "QoQ": "10.7%"},
            ],
            "page": 3,
            "source_path": "/test/authoritative_report.pdf",
        },
        {
            "id": "text_001",
            "type": "text",
            "text": "이번 분기 총매출은 전분기 대비 증가하였으며, 주요 성장 동력은 신규 사업 부문에서 비롯되었습니다.",
            "page": 5,
            "source_path": "/test/authoritative_report.pdf",
        },
    ]


@pytest.fixture
def minimal_pipeline_yaml(tmp_dir: Path) -> Path:
    """Create a minimal pipeline YAML for testing."""
    pipeline = {
        "params_hint": {"time_scope": "2099Q9", "entity": "DemoCorp"},
        "scenarios": [
            {
                "id": "scenario_post_summary",
                "question": "2099Q9 전체 실적을 요약해줘",
                "params": {"time_scope": "2099Q9", "materialization_phase": "post"},
                "outline_ids": ["sec_conclusion", "sec_authoritative", "sec_authoritative_bridge"],
            },
            {
                "id": "scenario_pre_release_estimate",
                "question": "2099Q9 예상 실적",
                "params": {"time_scope": "2099Q9", "materialization_phase": "preview"},
                "outline_ids": ["sec_conclusion", "sec_third_party"],
            },
        ],
        "objective": "{time_scope} {entity} 실적 분석",
        "entity": "DemoCorp",
        "foreign_entities": ["PeerA", "PeerB"],
        "phases": [
            {"id": "authoritative", "required": True},
            {"id": "third_party_collect", "required": True},
            {"id": "aggregate", "required": True},
        ],
        "quality": {"min_cell_rate": 1.0},
        "outline": [
            {"id": "sec_conclusion", "title": "결론", "form": "text", "why": "핵심 한 문장"},
            {
                "id": "sec_authoritative",
                "title": "확정 실적",
                "form": "table",
                "columns": ["항목", "값", "QoQ", "근거"],
                "column_roles": ["label", "value", "qoq_pct", "footnote"],
            },
            {"id": "sec_authoritative_bridge", "title": "해석", "form": "text", "bridge": True, "bridge_after": "sec_authoritative"},
            {"id": "sec_third_party", "title": "제3자 추정", "form": "table", "columns": ["항목", "값"]},
        ],
        "slots": [
            {
                "id": "slot_authoritative_total",
                "kind": "structured",
                "name": "총매출",
                "synonyms": ["매출액", "revenue"],
                "unit": "억원",
                "section_id": "sec_authoritative",
                "phase_id": "authoritative",
                "collect_tags": ["authoritative_structured"],
                "in_table": True,
                "fixed": True,
                "required": True,
            },
            {
                "id": "slot_authoritative_profit",
                "kind": "structured",
                "name": "영업이익",
                "synonyms": ["operating profit"],
                "unit": "억원",
                "section_id": "sec_authoritative",
                "phase_id": "authoritative",
                "collect_tags": ["authoritative_structured"],
                "in_table": True,
                "fixed": True,
                "required": True,
            },
            {
                "id": "slot_third_party_estimate",
                "kind": "structured",
                "name": "예상매출",
                "synonyms": ["consensus"],
                "unit": "억원",
                "section_id": "sec_third_party",
                "phase_id": "third_party_collect",
                "collect_tags": ["third_party_preview"],
                "in_table": True,
                "required": True,
            },
            {
                "id": "slot_narrative_highlight",
                "kind": "unstructured",
                "name": "주요 하이라이트",
                "section_id": "sec_conclusion",
                "required": False,
            },
        ],
        "methods": [
            {"id": "m_qoq", "kind": "compute", "op": "qoq_pct", "args": {}},
        ],
        "derive": [],
        "golden_cells": {},
    }

    path = tmp_dir / "test_pipeline.yaml"
    import yaml
    path.write_text(yaml.dump(pipeline, allow_unicode=True, default_flow_style=False), encoding="utf-8")
    return path


@pytest.fixture
def minimal_playbook(tmp_dir: Path) -> Path:
    """Create a minimal playbook for testing."""
    content = """# Test Playbook

## Role
You are a data analyst.

## Principles
- Use confirmed data only
- If data is insufficient, state "정보 부족"
- No speculation or fabrication

## Steps
1. Review confirmed structured data
2. Compute derived metrics
3. Write concise analysis

## Source Labels
- [공시]: authoritative_structured
- [추정]: third_party_preview
"""
    path = tmp_dir / "test_playbook.md"
    path.write_text(content, encoding="utf-8")
    return path


@pytest.fixture
def env_no_llm(monkeypatch: pytest.MonkeyPatch) -> None:
    """Set DIA_USE_LLM=0 for smoke tests."""
    monkeypatch.setenv("DIA_USE_LLM", "0")


@pytest.fixture
def env_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    """Clear all DIA env vars to use code defaults."""
    for key in list(os.environ.keys()):
        if key.startswith("DIA_") or key.startswith("MAX_") or key.startswith("LLM_"):
            monkeypatch.delenv(key, raising=False)
