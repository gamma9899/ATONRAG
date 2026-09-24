"""Agent registry — tenant catalog and corpus bindings (§5.3).

Maps agent_id to playbooks, pipelines, and manifests.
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
    ) -> None:
        self.agent_id = agent_id
        self.label = label
        self.welcome = welcome
        self.playbook_path = str(Path(playbook_path).resolve())
        self.pipeline_path = str(Path(pipeline_path).resolve())
        self.manifest_path = str(Path(manifest_path).resolve()) if manifest_path else None
        self.has_corpus = has_corpus

    def to_dict(self) -> dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "label": self.label,
            "welcome": self.welcome,
            "has_corpus": self.has_corpus,
            "playbook_path": self.playbook_path,
            "pipeline_path": self.pipeline_path,
        }


# Static registry with reference tenant demo_corp
_REGISTRY: dict[str, AgentInfo] = {
    "demo_corp": AgentInfo(
        agent_id="demo_corp",
        label="DemoCorp Equity & Financial Analyst",
        welcome="안녕하세요! DemoCorp 실적 분석 및 재무 인텔리전스 에이전트입니다. 어떤 분석이 필요하신가요?",
        playbook_path=REPO_ROOT / "playbooks" / "demo_corp.md",
        pipeline_path=REPO_ROOT / "playbooks" / "demo_corp.pipeline.yaml",
        manifest_path=REPO_ROOT / "eval" / "fixtures" / "demo_manifest.json",
        has_corpus=True,
    )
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
