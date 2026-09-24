"""Phase D Gate Tests — Reference Tenant (demo_corp).

Gate Requirements (§18.2 row D):
- smoke plan-only PASS.
- 1 scenario lookup PASS.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
from doc_insight_agent.pipeline import apply_question_gating, get_scenario, load_pipeline
from doc_insight_agent.plan import scenario_match, seed_plan_from_pipeline
from examples.reference_tenant.run_smoke import smoke_plan_only, scenario_lookup
from eval.fixtures.generate_demo_fixtures import generate_fixtures


REPO_ROOT = Path(__file__).resolve().parents[1]
PIPELINE_PATH = REPO_ROOT / "playbooks" / "demo_corp.pipeline.yaml"
PLAYBOOK_PATH = REPO_ROOT / "playbooks" / "demo_corp.md"


def test_demo_corp_pipeline_loading_and_scenario_matching() -> None:
    """Verify demo_corp.pipeline.yaml adheres to §16.7 scenarios #1–#3."""
    pipeline = load_pipeline(PIPELINE_PATH)
    assert pipeline["entity"] == "DemoCorp"
    assert len(pipeline["scenarios"]) >= 3

    # 1. Post-release summary matching
    q1 = "2099Q9 전체 실적을 요약해줘 (공식 자료 반영 후)"
    s1 = scenario_match(pipeline, q1)
    assert s1 == "scenario_post_summary"

    # 2. Post-release segment summary matching
    q2 = "2099Q9 부문별 실적 요약 (공식 반영 후)"
    s2 = scenario_match(pipeline, q2)
    assert s2 == "scenario_post_segment_summary"

    # 3. Pre-release estimate matching
    q3 = "2099Q9 예상 실적 (공식 발표 전)"
    s3 = scenario_match(pipeline, q3)
    assert s3 == "scenario_pre_release_estimate"


def test_demo_corp_smoke_plan_only() -> None:
    """Execute smoke plan-only test (§18.2 Row D Gate 1)."""
    assert smoke_plan_only(PIPELINE_PATH) is True


def test_demo_corp_scenario_lookup(tmp_path: Path) -> None:
    """Execute scenario lookup and structured extraction test (§18.2 Row D Gate 2)."""
    fixtures = generate_fixtures(tmp_path / "fixtures")
    assert scenario_lookup(PIPELINE_PATH, PLAYBOOK_PATH, fixtures, tmp_path) is True


def test_run_smoke_cli_exit_zero() -> None:
    """Execute run_smoke.py CLI and ensure exit code 0."""
    cmd = [sys.executable, str(REPO_ROOT / "examples" / "reference_tenant" / "run_smoke.py")]
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    assert proc.returncode == 0, f"run_smoke.py failed with:\n{proc.stderr}\n{proc.stdout}"
