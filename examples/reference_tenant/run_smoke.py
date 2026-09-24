"""Reference tenant smoke test runner — Phase D Gate.

Verifies:
1. Smoke Plan-Only: Pipeline loading, scenario gating, and outline construction with DIA_USE_LLM=0.
2. Scenario Lookup: Corpus ingestion, structured extraction, deterministic derivation, and scorecard pass.

Exit 0 on full pass, Exit 1 on failure.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

os.environ["DIA_USE_LLM"] = "0"

# Ensure project packages are on path
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from doc_insight_agent.api import run_insight_agent
from doc_insight_agent.config import Config
from doc_insight_agent.pipeline import apply_question_gating, get_scenario, load_pipeline
from doc_insight_agent.plan import scenario_match, seed_plan_from_pipeline
from doc_normalize_tool.normalize import normalize_file
from eval.batch_ingest import run_batch_ingest
from eval.fixtures.generate_demo_fixtures import generate_fixtures
from parse_harness.parse_client import parse_pdf_to_dir

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("reference_tenant_smoke")


def smoke_plan_only(pipeline_path: Path) -> bool:
    """Validate plan-only generation and scenario gating with DIA_USE_LLM=0 (§18.2 Row D Gate 1)."""
    logger.info("=== 1. Smoke Plan-Only Test ===")

    pipeline = load_pipeline(pipeline_path)
    assert pipeline["entity"] == "DemoCorp"

    # Test Scenario 1: Post-release summary
    q1 = "2099Q9 전체 실적을 요약해줘 (공식 자료 반영 후)"
    sid1 = scenario_match(pipeline, q1)
    assert sid1 == "scenario_post_summary", f"Expected scenario_post_summary, got {sid1}"
    sc1 = get_scenario(pipeline, sid1)
    assert sc1 is not None

    gated_p1 = apply_question_gating(copy.deepcopy(pipeline), {"scenario_id": sid1})
    plan1 = seed_plan_from_pipeline(gated_p1, q1, {"scenario_id": sid1})
    outline_ids_1 = [sec["id"] for sec in plan1["outline"]]
    assert "sec_authoritative" in outline_ids_1
    assert "sec_conclusion" in outline_ids_1

    # Test Scenario 3: Pre-release estimate (authoritative should be gated out)
    q3 = "2099Q9 예상 실적 (공식 발표 전)"
    sid3 = scenario_match(pipeline, q3)
    assert sid3 == "scenario_pre_release_estimate", f"Expected scenario_pre_release_estimate, got {sid3}"
    sc3 = get_scenario(pipeline, sid3)
    assert sc3 is not None

    # Apply gating to test authoritative removal in preview mode
    gated_p3 = apply_question_gating(copy.deepcopy(pipeline), {"scenario_id": sid3, "materialization_phase": "preview"})
    plan3 = seed_plan_from_pipeline(gated_p3, q3, {"scenario_id": sid3, "materialization_phase": "preview"})
    outline_ids_3 = [sec["id"] for sec in plan3["outline"]]
    assert "sec_third_party_agg" in outline_ids_3
    assert "sec_authoritative" not in outline_ids_3, "sec_authoritative must be gated out in preview scenario!"

    logger.info("[PASS] Smoke Plan-Only (Scenario matching & gating validated)")
    return True


def scenario_lookup(
    pipeline_path: Path,
    playbook_path: Path,
    fixtures: dict[str, Path],
    tmp_dir: Path,
) -> bool:
    """Validate full scenario lookup and structured extraction (§18.2 Row D Gate 2)."""
    logger.info("=== 2. Scenario Lookup Test ===")

    manifest_path = fixtures["manifest"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = manifest.get("files", [])

    cache_dir = tmp_dir / "cache"
    parsed_dir = tmp_dir / "parsed"

    # Pre-parse PDF with harness
    pdf_out = parsed_dir / "authoritative"
    parse_pdf_to_dir(fixtures["pdf"], pdf_out)

    # Build blocks_by_file map
    blocks_by_file: dict[str, list[dict[str, Any]]] = {}
    for entry in files:
        f_path = Path(entry["local_path"])
        tags = entry.get("tags", [])
        p_dir = str(pdf_out) if f_path.suffix.lower() == ".pdf" else None

        blocks = normalize_file(
            f_path,
            cache_dir=cache_dir,
            tags=tags,
            parsed_dir=p_dir,
        )
        blocks_by_file[str(f_path)] = blocks

    total_blocks = sum(len(b) for b in blocks_by_file.values())
    logger.info("Normalized total %d blocks from %d files", total_blocks, len(files))

    query = "2099Q9 전체 실적을 요약해줘 (공식 자료 반영 후)"

    # Execute full insight agent run
    os.environ["DIA_USE_LLM"] = "0"  # Deterministic smoke mode

    result = run_insight_agent(
        files=files,
        playbook_path=str(playbook_path),
        pipeline_path=str(pipeline_path),
        query=query,
        blocks_by_file=blocks_by_file,
    )

    scorecard = result.get("scorecard", {})
    final_answer = result.get("final_answer", "")
    accepted_count = result.get("accepted_count", 0)

    logger.info("Scorecard result: pass=%s, accepted_count=%d", scorecard.get("pass"), accepted_count)

    # Assertions
    # 1. Authoritative slots must be extracted
    assert accepted_count >= 2, f"Expected at least 2 accepted slots, got {accepted_count}"

    # 2. Scorecard pass verification
    quality_pass = scorecard.get("summary", {}).get("quality_pass", False)
    assert quality_pass is True, f"Scorecard did not pass: {scorecard}"

    # 3. Synthesized Markdown verification
    assert len(final_answer) > 50, "Final answer too short"
    assert "1234" in final_answer, "Extracted revenue not present in markdown output"
    assert "456" in final_answer, "Extracted profit not present in markdown output"

    logger.info("[PASS] Scenario Lookup (Confirmed cells extracted, Scorecard passed, Markdown rendered)")
    return True


def main() -> int:
    pipeline_path = REPO_ROOT / "playbooks" / "demo_corp.pipeline.yaml"
    playbook_path = REPO_ROOT / "playbooks" / "demo_corp.md"
    tmp_dir = REPO_ROOT / ".cache" / "smoke_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Step 0: Ensure fixtures exist
        fixtures = generate_fixtures(REPO_ROOT / "eval" / "fixtures")

        # Step 1: Smoke Plan-Only
        plan_pass = smoke_plan_only(pipeline_path)

        # Step 2: Scenario Lookup
        lookup_pass = scenario_lookup(pipeline_path, playbook_path, fixtures, tmp_dir)

        if plan_pass and lookup_pass:
            logger.info("=== ALL REFERENCE TENANT SMOKE TESTS PASSED (Phase D Gate Green) ===")
            return 0
        return 1
    except Exception as e:
        logger.exception("Reference tenant smoke test failed: %s", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
