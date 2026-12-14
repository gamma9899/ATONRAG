"""FastAPI Server for SIGA-RAG Chat Application (§6.1, §6.4).

Endpoints:
- GET  /health: readiness probe
- GET  /agents: list available tenants
- GET  /agents/{agent_id}: get tenant metadata
- GET  /corpus/tree: corpus file tree
- POST /chat: synchronous chat invocation
- POST /chat/stream: 10-step SSE streaming chat invocation (§6.4)
"""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any, AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from apps.siga_chat.agents_registry import get_agent, get_corpus_tree, list_agents
from apps.siga_chat.backend.graph import SIGAGraph, ensure_v2_agent_stores

logger = logging.getLogger("siga_chat_server")
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

app = FastAPI(title="SIGA-RAG Chat API", version="0.1.0")

# Enable CORS for frontend flexibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(..., description="User query / prompt")
    agent_id: str = Field("demo_corp", description="Agent or company tenant ID")
    params: dict[str, Any] = Field(default_factory=dict, description="Optional pipeline parameter overrides")


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Readiness probe (§6.1)."""
    return {"status": "ok", "app": "siga_chat"}


@app.get("/agents")
async def get_agents() -> list[dict[str, Any]]:
    """List all registered agent tenants."""
    return list_agents()


@app.get("/agents/{agent_id}")
async def get_agent_detail(agent_id: str) -> dict[str, Any]:
    """Get metadata for a specific agent tenant."""
    agent = get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found")
    return agent.to_dict()


@app.get("/corpus/tree")
async def get_corpus_hierarchy(agent_id: str = "demo_corp") -> dict[str, Any]:
    """Retrieve corpus file tree for an agent."""
    return get_corpus_tree(agent_id)


@app.get("/ontology/graph")
async def get_ontology_graph(agent_id: str = "neovolt") -> dict[str, Any]:
    """Retrieve 2nd-stage search-oriented ontology graph for a v2 agent."""
    agent = get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found")
    store, index_db, _cfg, _pb = ensure_v2_agent_stores(agent)
    try:
        graph_data = store.to_graph_dict()
    finally:
        store.close()
        index_db.close()
    return {"agent_id": agent_id, **graph_data}


@app.post("/chat")
async def chat_sync(req: ChatRequest) -> dict[str, Any]:
    """Synchronous chat endpoint (§6.1)."""
    graph = SIGAGraph()
    initial_state = {
        "query": req.message,
        "agent_id": req.agent_id,
        "params": req.params,
    }
    result_state = graph.invoke(initial_state)

    if result_state.get("error"):
        return {
            "final_answer": "",
            "error": result_state.get("error"),
            "scorecard": {},
            "checks": {},
            "warnings": [result_state.get("error")],
        }

    return {
        "final_answer": result_state.get("final_answer", ""),
        "scorecard": result_state.get("scorecard", {}),
        "checks": result_state.get("checks", {}),
        "warnings": result_state.get("warnings", []),
        "stop_reason": result_state.get("stop_reason", ""),
        "engine_version": result_state.get("engine_version", "v1"),
        "hops": result_state.get("hops", []),
        "query_keywords": result_state.get("query_keywords", []),
        "derived_keywords": result_state.get("derived_keywords", []),
        "network_trace": result_state.get("network_trace", {}),
        "superseded_facts": result_state.get("superseded_facts", []),
        "file_inspect_results": result_state.get("file_inspect_results", []),
        "data_caveats": result_state.get("data_caveats", []),
    }


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest) -> StreamingResponse:
    """SSE streaming chat endpoint adhering to §6.4 micro-sequence.

    Sequence:
    1. Immediate status: stage='accepted'
    2. Stage progression events: prepare -> plan -> extract -> derive -> synthesize -> check -> done
    3. Token stream in ~80 char chunks
    4. Done payload with final_answer, checks, scorecard, and warnings
    """
    async def event_generator() -> AsyncGenerator[str, None]:
        # 1. Immediate accepted event (§6.4 Step 2)
        yield f"event: status\ndata: {json.dumps({'stage': 'accepted'}, ensure_ascii=False)}\n\n"
        await asyncio.sleep(0.01)

        graph = SIGAGraph()
        initial_state = {
            "query": req.message,
            "agent_id": req.agent_id,
            "params": req.params,
        }

        try:
            # 2. Iterate through graph stages (§6.4 Step 3–4) + v2 agentic events
            final_state = {}
            for next_stage, state in graph.stream(initial_state):
                if next_stage == "v2_event":
                    ev_name = state.get("event", "v2_event")
                    ev_data = state.get("data", {})
                    yield f"event: {ev_name}\ndata: {json.dumps(ev_data, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0.01)
                    continue
                final_state = state
                if next_stage != "accepted":
                    yield f"event: status\ndata: {json.dumps({'stage': next_stage}, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0.01)

            final_answer = final_state.get("final_answer", "")

            # 3. Stream tokens in 80-char chunks (§6.4 Step 7)
            chunk_size = 80
            for i in range(0, len(final_answer), chunk_size):
                token_chunk = final_answer[i : i + chunk_size]
                yield f"event: token\ndata: {json.dumps({'token': token_chunk}, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.01)

            # 4. Final done payload (§6.4 Step 8)
            done_payload = {
                "final_answer": final_answer,
                "scorecard": final_state.get("scorecard", {}),
                "checks": final_state.get("checks", {}),
                "warnings": final_state.get("warnings", []),
                "error": final_state.get("error"),
                "engine_version": final_state.get("engine_version", "v1"),
                "hops": final_state.get("hops", []),
                "query_keywords": final_state.get("query_keywords", []),
                "derived_keywords": final_state.get("derived_keywords", []),
                "network_trace": final_state.get("network_trace", {}),
                "superseded_facts": final_state.get("superseded_facts", []),
                "file_inspect_results": final_state.get("file_inspect_results", []),
                "data_caveats": final_state.get("data_caveats", []),
            }
            yield f"event: done\ndata: {json.dumps(done_payload, ensure_ascii=False)}\n\n"

        except Exception as e:
            logger.exception("Stream processing error: %s", e)
            err_payload = {"error": str(e)}
            yield f"event: error\ndata: {json.dumps(err_payload, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# Mount frontend static directory if exists
FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
