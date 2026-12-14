"""Phase E Gate Tests — Chat Application, LangGraph 6-stage execution, and SSE Streaming.

Gate Requirements (§18.2 row E):
- curl health (GET /health returns 200 OK).
- 1 stream turn → 6 stages + done (POST /chat/stream emits all stages and concludes with done).
- lookup env profile §6.2 (DIA_LOOKUP=1, DIA_NOTES=1, DIA_NORMALIZE_LIVE=0).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from starlette.testclient import TestClient

from apps.siga_chat.backend.server import app
from eval.fixtures.generate_demo_fixtures import generate_fixtures

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def setup_demo_fixtures(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure fixtures exist and set test environment defaults."""
    generate_fixtures(REPO_ROOT / "eval" / "fixtures")
    monkeypatch.setenv("DIA_USE_LLM", "0")


# =====================================================================
# 1. Health & Agents Discovery Endpoints
# =====================================================================


def test_health_endpoint() -> None:
    """Gate 1: curl health check."""
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["app"] == "siga_chat"


def test_agents_endpoints() -> None:
    client = TestClient(app)

    # GET /agents
    res = client.get("/agents")
    assert res.status_code == 200
    agents = res.json()
    assert len(agents) >= 1
    assert any(a["agent_id"] == "demo_corp" for a in agents)

    # GET /agents/demo_corp
    res = client.get("/agents/demo_corp")
    assert res.status_code == 200
    agent = res.json()
    assert agent["agent_id"] == "demo_corp"
    assert "DemoCorp" in agent["label"]

    # GET /corpus/tree
    res = client.get("/corpus/tree?agent_id=demo_corp")
    assert res.status_code == 200
    tree = res.json()
    assert tree["agent_id"] == "demo_corp"
    assert len(tree["files"]) >= 3


# =====================================================================
# 2. Synchronous Chat Invocation
# =====================================================================


def test_sync_chat_endpoint() -> None:
    client = TestClient(app)
    payload = {
        "message": "2099Q9 전체 실적을 요약해줘 (공식 자료 반영 후)",
        "agent_id": "demo_corp",
    }
    res = client.post("/chat", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert "final_answer" in data
    assert "1234" in data["final_answer"]
    assert "456" in data["final_answer"]

    scorecard = data.get("scorecard", {})
    assert scorecard.get("summary", {}).get("quality_pass") is True


# =====================================================================
# 3. SSE Streaming — 6 Stages + Done (§18.2 Row E Gate 2 & §6.4)
# =====================================================================


@pytest.mark.asyncio
async def test_stream_chat_endpoint_6_stages_and_done() -> None:
    """Verify 10-step SSE micro-sequence, 6 stages transition, and token streaming."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        payload = {
            "message": "2099Q9 전체 실적을 요약해줘 (공식 자료 반영 후)",
            "agent_id": "demo_corp",
        }
        res = await ac.post("/chat/stream", json=payload, timeout=30.0)
        assert res.status_code == 200
        assert "text/event-stream" in res.headers.get("content-type", "")

        raw_events: list[tuple[str, dict[str, Any]]] = []
        tokens_received: list[str] = []
        done_payload: dict[str, Any] | None = None

        current_event = "message"
        async for line in res.aiter_lines():
            line = line.strip()
            if not line:
                continue
            if line.startswith("event:"):
                current_event = line.replace("event:", "").strip()
            elif line.startswith("data:"):
                data_str = line.replace("data:", "").strip()
                data = json.loads(data_str)
                raw_events.append((current_event, data))

                if current_event == "token":
                    tokens_received.append(data.get("token", ""))
                elif current_event == "done":
                    done_payload = data

        # 1. First event must be accepted (§6.4 Step 2)
        assert raw_events[0] == ("status", {"stage": "accepted"})

        # 2. Must observe all 6 LangGraph stages in progression
        status_stages = [data["stage"] for ev, data in raw_events if ev == "status"]
        for expected_stage in ["accepted", "prepare", "plan", "extract", "derive", "synthesize", "check", "done"]:
            assert expected_stage in status_stages, f"Stage '{expected_stage}' missing from stream: {status_stages}"

        # 3. Token chunks must be emitted (§6.4 Step 7)
        assert len(tokens_received) > 0
        full_token_text = "".join(tokens_received)
        assert "1234" in full_token_text

        # 4. Conclude with done payload (§6.4 Step 8)
        assert done_payload is not None
        assert "final_answer" in done_payload
        assert done_payload["scorecard"]["summary"]["quality_pass"] is True


# =====================================================================
# 4. Production Lookup Profile Verification (§6.2, Gate 3)
# =====================================================================


def test_prod_lookup_profile(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify execution under production profile: DIA_LOOKUP=1 DIA_NOTES=1 DIA_NORMALIZE_LIVE=0."""
    monkeypatch.setenv("DIA_LOOKUP", "1")
    monkeypatch.setenv("DIA_NOTES", "1")
    monkeypatch.setenv("DIA_NORMALIZE_LIVE", "0")
    monkeypatch.setenv("DIA_USE_LLM", "0")

    client = TestClient(app)
    payload = {
        "message": "2099Q9 전체 실적을 요약해줘 (공식 자료 반영 후)",
        "agent_id": "demo_corp",
    }
    res = client.post("/chat", json=payload)
    assert res.status_code == 200
    data = res.json()

    assert data["scorecard"]["summary"]["quality_pass"] is True
    assert "1234" in data["final_answer"]


# =====================================================================
# 5. NeoVolt v2 Ontology + Dynamic Multi-Hop API & SSE Verification
# =====================================================================


def test_neovolt_v2_ontology_and_sync_chat() -> None:
    from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures

    generate_neovolt_fixtures(REPO_ROOT / "eval" / "fixtures" / "neovolt")
    client = TestClient(app)

    # 1. NeoVolt present in /agents
    agents = client.get("/agents").json()
    neovolt = next((a for a in agents if a["agent_id"] == "neovolt"), None)
    assert neovolt is not None
    assert neovolt["engine_version"] == "v2"

    # 2. /ontology/graph returns nodes & edges
    ont_res = client.get("/ontology/graph?agent_id=neovolt")
    assert ont_res.status_code == 200
    ont_data = ont_res.json()
    assert ont_data["agent_id"] == "neovolt"
    assert ont_data["stats"]["total_nodes"] > 0
    assert ont_data["stats"]["by_relation"].get("supersedes", 0) >= 1

    # 3. /chat runs v2 multi-hop workflow
    chat_res = client.post(
        "/chat",
        json={
            "message": "2026년 1분기 재무성과가 전분기 대비 어떻게 변했고, 특히 수익성 변화의 핵심 원인이 뭐야?",
            "agent_id": "neovolt",
        },
    )
    assert chat_res.status_code == 200
    cdata = chat_res.json()
    assert cdata["engine_version"] == "v2"
    assert cdata["scorecard"]["summary"]["quality_pass"] is True
    assert len(cdata["hops"]) >= 2
    assert "매출액" in cdata["derived_keywords"]
    assert "4250" in cdata["final_answer"].replace(",", "")


@pytest.mark.asyncio
async def test_neovolt_v2_stream_chat_events() -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        res = await ac.post(
            "/chat/stream",
            json={
                "message": "2026년 1분기 재무성과가 전분기 대비 어떻게 변했고, 특히 수익성 변화의 핵심 원인이 뭐야?",
                "agent_id": "neovolt",
            },
            timeout=30.0,
        )
        assert res.status_code == 200
        events: list[tuple[str, dict[str, Any]]] = []
        current_event = "message"
        async for line in res.aiter_lines():
            line = line.strip()
            if not line:
                continue
            if line.startswith("event:"):
                current_event = line.replace("event:", "").strip()
            elif line.startswith("data:"):
                events.append((current_event, json.loads(line.replace("data:", "").strip())))

        ev_names = [e for e, _ in events]
        assert "keyword_expand" in ev_names
        assert "ontology_network" in ev_names
        assert "hop_result" in ev_names
        assert "cross_check" in ev_names
        assert "done" in ev_names

        done_data = next(d for e, d in events if e == "done")
        assert done_data["engine_version"] == "v2"
        assert done_data["scorecard"]["summary"]["quality_pass"] is True

