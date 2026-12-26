"""Verification suite for ATON-RAG v3.1 GitHub Pages, Showcase bundle, Docs & FastAPI payload enrichment."""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from apps.siga_chat.backend import server

REPO_ROOT = Path(__file__).resolve().parents[1]

STALE_STRINGS = (
    "P0 완료",
    "P0 Integrity Hardened",
    "132개",
    "132 tests",
    'PARSER_VERSION="3"',
)

EXPECTED_UI_PNGS = (
    "ui_01_multihop_kg_workflow.png",
    "ui_02_subqueries_mapreduce.png",
    "ui_03_source_linejump_modal.png",
    "ui_04_policy_clause_kg.png",
    "ui_05_hitl_governance_pii.png",
)

EXPECTED_SCENARIO_IDS = (
    "exec_multihop_recon",
    "composite_mapreduce",
    "semantic_rrf_cluster",
    "tabular_auto_join",
    "policy_clause_coldstart",
    "footnote_linejump_gap",
    "conflict_caveat_fidelity",
    "adversarial_abstention",
    "security_acl_pii_source",
    "harness_l1_hitl_loop",
)


def _node_check_text(js_code: str, suffix: str = ".js") -> None:
    with tempfile.NamedTemporaryFile("w", suffix=suffix, encoding="utf-8", delete=False) as tf:
        tf.write(js_code)
        tmp_path = Path(tf.name)
    try:
        proc = subprocess.run(["node", "--check", str(tmp_path)], capture_output=True, text=True)
        assert proc.returncode == 0, f"node --check failed: {proc.stderr}"
    finally:
        tmp_path.unlink(missing_ok=True)


def test_runtime_bundle_contains_original_and_v31_showcase_keys() -> None:
    bundle_path = REPO_ROOT / "docs" / "data" / "neovolt_runtime_bundle.json"
    assert bundle_path.exists()
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))

    for key in (
        "agent_id",
        "entity",
        "playbook",
        "tool_registry",
        "a_facts",
        "a_tables",
        "b_chunks",
        "ontology",
        "tabular_rows",
        "golden_set",
        "raw_sources",
        "normalized_docs",
        "data_caveats",
        "superseded_source_docs",
        "batch_summary",
        "ingest_kg_audit",
        "eval_summary",
        "reconciliation_preview",
        "improvement_lessons",
        "harness_version",
        "v31_showcase",
    ):
        assert key in bundle, f"Missing bundle key: {key}"

    assert bundle["ingest_kg_audit"]["gate_pass"] is True
    assert bundle["eval_summary"]["gates_pass"] is True

    sc = bundle["v31_showcase"]
    for sk in (
        "universal_formats",
        "policy_cold_start",
        "tabular_join",
        "runtime_traces",
        "security_and_citation",
        "harness_hitl_demo",
        "graph_collapse_audit",
    ):
        assert sk in sc, f"Missing v31_showcase key: {sk}"

    assert len(sc["universal_formats"]) >= 8
    assert sc["policy_cold_start"]["workflow_result"]["checks"]["fallback_used"] is False
    assert sc["tabular_join"]["auto_join_scheduled"] is True
    assert sc["tabular_join"]["mirror_guard_skipped_join"] is True


def test_pages_html_js_and_screenshots_valid() -> None:
    js_path = REPO_ROOT / "docs" / "js" / "aton_pages_v31.js"
    assert js_path.exists()
    proc = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
    assert proc.returncode == 0, f"aton_pages_v31.js syntax error: {proc.stderr}"
    js_text = js_path.read_text(encoding="utf-8")

    for sid in EXPECTED_SCENARIO_IDS:
        assert sid in js_text, f"Missing scenario id in aton_pages_v31.js: {sid}"

    for png in EXPECTED_UI_PNGS:
        asset = REPO_ROOT / "docs" / "assets" / png
        assert asset.exists() and asset.stat().st_size > 10_000, f"Missing or tiny screenshot: {png}"
        assert png in js_text, f"Screenshot not referenced in aton_pages_v31.js: {png}"

    for rel in ("docs/index.html", "docs/en/index.html"):
        html = (REPO_ROOT / rel).read_text(encoding="utf-8")
        for stale in STALE_STRINGS:
            assert stale not in html, f"Stale string '{stale}' found in {rel}"
        for req in ('id="v31-dashboard"', "renderV31Dashboard", "neovolt_runtime_bundle.js", "aton_pages_v31.js"):
            assert req in html, f"Missing '{req}' in {rel}"
        inline_scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, flags=re.S)
        assert inline_scripts, f"No inline bootstrap script in {rel}"
        for scr in inline_scripts:
            _node_check_text(scr)


def test_readmes_reference_valid_images_and_v31() -> None:
    for name in ("README.md", "README.ko.md"):
        text = (REPO_ROOT / name).read_text(encoding="utf-8")
        assert "v3.1" in text
        assert "122 tests" not in text
        for img_rel in re.findall(r"!\[[^\]]*\]\(\./(docs/assets/[^)]+)\)", text):
            img_path = REPO_ROOT / img_rel
            assert img_path.exists() and img_path.stat().st_size > 10_000, f"Broken image in {name}: {img_rel}"


def test_fastapi_v31_showcase_tenant_and_enriched_payloads() -> None:
    client = TestClient(server.app)

    agents_res = client.get("/agents")
    assert agents_res.status_code == 200
    payload = agents_res.json()
    agents_list = payload if isinstance(payload, list) else payload.get("agents", [])
    agent_ids = [a["agent_id"] for a in agents_list]
    assert "v31_showcase" in agent_ids
    assert "neovolt" in agent_ids
    assert "demo_corp" in agent_ids

    chat_res = client.post(
        "/chat",
        json={"agent_id": "neovolt", "message": "2026Q1 확정 매출액 알려줘", "mask_pii": False},
    )
    assert chat_res.status_code == 200
    body = chat_res.json()
    for field in ("query_frame", "matched_clusters", "active_clauses", "sub_query_count"):
        assert field in body, f"Missing /chat field: {field}"

    with client.stream(
        "POST",
        "/chat/stream",
        json={"agent_id": "neovolt", "message": "2026Q1 확정 매출액 알려줘", "mask_pii": False},
    ) as stream_res:
        assert stream_res.status_code == 200
        done_payload = None
        current_event = None
        for line in stream_res.iter_lines():
            if line.startswith("event:"):
                current_event = line.split(":", 1)[1].strip()
            elif line.startswith("data:") and current_event == "done":
                done_payload = json.loads(line.split(":", 1)[1].strip())
        assert done_payload is not None
        for field in ("query_frame", "matched_clusters", "active_clauses", "sub_query_count"):
            assert field in done_payload, f"Missing /chat/stream done field: {field}"
