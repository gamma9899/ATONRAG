"""Agent registry — tenant catalog and corpus bindings (§5.3 + v2 NeoVolt).

Maps agent_id to playbooks, pipelines, manifests, and optional golden sets.
Provides discovery endpoints for chat and evaluation.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]


class AgentInfo:
    """Descriptor for an onboarded agent tenant."""

    def __init__(
        self,
        agent_id: str,
        label: str,
        welcome: str,
        playbook_path: str | Path,
        pipeline_path: str | Path,
        manifest_path: str | Path | None = None,
        has_corpus: bool = True,
        golden_set_path: str | Path | None = None,
        engine_version: str = "v1",
    ) -> None:
        self.agent_id = agent_id
        self.label = label
        self.welcome = welcome
        self.playbook_path = str(Path(playbook_path).resolve())
        self.pipeline_path = str(Path(pipeline_path).resolve())
        self.manifest_path = str(Path(manifest_path).resolve()) if manifest_path else None
        self.has_corpus = has_corpus
        self.golden_set_path = str(Path(golden_set_path).resolve()) if golden_set_path else None
        self.engine_version = engine_version

    def to_dict(self) -> dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "label": self.label,
            "welcome": self.welcome,
            "has_corpus": self.has_corpus,
            "playbook_path": self.playbook_path,
            "pipeline_path": self.pipeline_path,
            "golden_set_path": self.golden_set_path,
            "engine_version": self.engine_version,
        }


# Static registry with reference tenants (v1 demo_corp + v2 neovolt)
_REGISTRY: dict[str, AgentInfo] = {
    "demo_corp": AgentInfo(
        agent_id="demo_corp",
        label="DemoCorp Equity & Financial Analyst",
        welcome="안녕하세요! DemoCorp 실적 분석 및 재무 인텔리전스 에이전트입니다. 어떤 분석이 필요하신가요?",
        playbook_path=REPO_ROOT / "playbooks" / "demo_corp.md",
        pipeline_path=REPO_ROOT / "playbooks" / "demo_corp.pipeline.yaml",
        manifest_path=REPO_ROOT / "eval" / "fixtures" / "demo_manifest.json",
        has_corpus=True,
        engine_version="v1",
    ),
    "neovolt": AgentInfo(
        agent_id="neovolt",
        label="NeoVolt Ontology + Agentic Analyst (v2)",
        welcome=(
            "안녕하세요! 네오볼트(NeoVolt) v2 온톨로지 + 동적 멀티홉 에이전트입니다. "
            "실적·원가·생산수율 복합 질의를 입력해 보세요."
        ),
        playbook_path=REPO_ROOT / "playbooks" / "neovolt.md",
        pipeline_path=REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml",
        manifest_path=REPO_ROOT / "eval" / "fixtures" / "neovolt" / "neovolt_manifest.json",
        golden_set_path=REPO_ROOT / "eval" / "fixtures" / "neovolt" / "neovolt_golden_set.json",
        has_corpus=True,
        engine_version="v2",
    ),
    "v31_showcase": AgentInfo(
        agent_id="v31_showcase",
        label="v3.1 Showcase (Policy Clause KG · Multi-Table Join · ACL/PII)",
        welcome=(
            "안녕하세요! ATON-RAG v3.1 쇼케이스 에이전트입니다. "
            "비수치 보안규정(clause KG), 다중 테이블 자동 조인(plant_production ⋈ plant_capacity), "
            "ACL/PII 마스킹을 실시간으로 테스트할 수 있습니다."
        ),
        playbook_path=REPO_ROOT / "playbooks" / "v31_showcase.md",
        pipeline_path=REPO_ROOT / "playbooks" / "v31_showcase.pipeline.yaml",
        manifest_path=REPO_ROOT / "eval" / "fixtures" / "v31_showcase" / "v31_showcase_manifest.json",
        has_corpus=True,
        engine_version="v2",
    ),
}


def get_agent(agent_id_or_company: str) -> AgentInfo | None:
    """Look up an agent by agent_id or legacy alias company."""
    if not agent_id_or_company:
        return None
    aid = agent_id_or_company.strip().lower()
    return _REGISTRY.get(aid)


def list_agents() -> list[dict[str, Any]]:
    """Return list of all registered agents."""
    return [agent.to_dict() for agent in _REGISTRY.values()]


def get_corpus_tree(agent_id: str) -> dict[str, Any]:
    """Return corpus file hierarchy for an agent."""
    agent = get_agent(agent_id)
    if not agent or not agent.manifest_path:
        return {"agent_id": agent_id, "files": [], "error": "Agent not found or no manifest"}

    m_path = Path(agent.manifest_path)
    if not m_path.exists():
        return {"agent_id": agent_id, "files": [], "error": "Manifest file missing"}

    try:
        data = json.loads(m_path.read_text(encoding="utf-8"))
        return {
            "agent_id": agent_id,
            "files": data.get("files", []),
            "total_files": len(data.get("files", [])),
        }
    except Exception as e:
        return {"agent_id": agent_id, "files": [], "error": str(e)}
