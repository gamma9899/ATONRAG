"""v2 Invariants & Zero-Core-Pollution Tests.

Verifies:
1. Zero-Core-Pollution: NO tenant-specific names/plants appear anywhere in `packages/`.
2. CrossCheckTool delegates calculations strictly to `derive.OPS` with zero LLM calls.
3. Ontology builder handles None, empty, and malformed/partial Golden Set entries gracefully.
"""

from __future__ import annotations

import inspect
from pathlib import Path

from doc_ontology_tool.builder import build_ontology_graph
from doc_ontology_tool.graph_store import OntologyStore

REPO_ROOT = Path(__file__).resolve().parents[1]
PACKAGES_DIR = REPO_ROOT / "packages"


def test_zero_core_pollution_across_all_packages() -> None:
    forbidden = ["neovolt", "네오볼트", "democorp", "울산2공장", "울산 2공장", "청주공장"]
    for py_file in PACKAGES_DIR.rglob("*.py"):
        content = py_file.read_text(encoding="utf-8", errors="replace").lower()
        for token in forbidden:
            assert token not in content, f"Forbidden tenant token '{token}' leaked into core file: {py_file}"


def test_agentic_tools_no_llm_and_uses_derive_ops() -> None:
    import doc_insight_agent.agentic.tools as mod

    src = inspect.getsource(mod)
    assert "LLMClient" not in src
    assert "openai" not in src.lower()
    assert "from doc_insight_agent.derive import OPS" in src


def test_golden_set_resilience() -> None:
    facts = [
        {
            "node_id": "A-1",
            "source_doc": "doc.pptx",
            "loc": "slide_1",
            "key": "총매출",
            "value": "100억원",
            "numeric_value": 100.0,
            "unit": "억원",
            "as_of": "2026Q1",
            "status": "confirmed",
            "exp": "샘플기업 2026Q1 확정 총매출 100억원",
        }
    ]
    for gs in [None, [], [{"question": "질문만 있음"}, {"unexpected_key": 123}, "not-a-dict"]]:
        store = OntologyStore(":memory:")
        res = build_ontology_graph(store, facts, [], [], golden_set=gs)  # type: ignore[arg-type]
        assert res["stats"]["total_nodes"] >= 2
        store.close()
