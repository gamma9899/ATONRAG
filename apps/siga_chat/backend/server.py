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

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from apps.siga_chat.agents_registry import get_agent, get_corpus_tree, list_agents
from apps.siga_chat.backend.graph import SIGAGraph, ensure_v2_agent_stores, open_agent_trace_store
from apps.siga_chat.backend.security import resolve_auth_context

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


V2_CACHE_ROOT = Path(".cache/v2")


def _open_governance_store(agent_id: str, cache_root: str | Path | None = None) -> Any:
    from doc_insight_agent.harness.governance import GovernanceStore

    root = Path(cache_root) if cache_root is not None else V2_CACHE_ROOT
    return GovernanceStore(root / agent_id / "governance.sqlite")


def _open_harness_registry(agent_id: str, cache_root: str | Path | None = None) -> Any:
    from doc_insight_agent.harness.registry import HarnessRegistry

    root = Path(cache_root) if cache_root is not None else V2_CACHE_ROOT
    return HarnessRegistry(root / agent_id / "harness.sqlite")


class ChatRequest(BaseModel):
    message: str = Field(..., description="User query / prompt")
    agent_id: str = Field("demo_corp", description="Agent or company tenant ID")
    params: dict[str, Any] = Field(default_factory=dict, description="Optional pipeline parameter overrides")
    session_id: str | None = Field(None, description="Optional multi-turn session ID")
    user_groups: list[str] | None = Field(None, description="Optional caller ACL groups for pre-filtering")
    mask_pii: bool = Field(False, description="Optional PII masking on output and persisted trace")


class FeedbackRequest(BaseModel):
    agent_id: str = Field("neovolt", description="Agent or company tenant ID")
    rating: int | None = Field(None, description="Optional numeric rating (-1, 0, 1)")
    thumbs_down: bool = Field(False, description="True if negative user feedback")
    comment: str = Field("", description="Optional free-text feedback comment")
    expected_answer: str | None = Field(None, description="Optional expected answer hint")


class GovernanceReviewRequest(BaseModel):
    agent_id: str = Field("neovolt", description="Agent or company tenant ID")
    reviewer: str = Field("admin", description="Reviewer identity")
    note: str = Field("", description="Optional review decision note")


class PinEdgeRequest(BaseModel):
    agent_id: str = Field("neovolt", description="Agent or company tenant ID")
    src: str = Field(..., description="Source node ID")
    dst: str = Field(..., description="Destination node ID")
    relation: str = Field("related_to", description="Ontology edge relation")
    weight: float = Field(0.9, description="Edge weight")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Optional edge metadata")
    pinned_by: str = Field("admin", description="Actor pinning this edge")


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


@app.get("/corpus/source/{source_doc}")
async def get_corpus_source_lines(
    source_doc: str,
    agent_id: str = "neovolt",
    line_start: int = 1,
    line_end: int = 50,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """Return numbered lines from a normalized source mirror with manifest ACL enforcement."""
    from doc_index_tool.index_db import is_acl_allowed

    safe_name = Path(source_doc).name
    if safe_name != source_doc or ".." in source_doc or "/" in source_doc or "\\" in source_doc:
        raise HTTPException(status_code=400, detail="Invalid source_doc name")

    norm_dir = V2_CACHE_ROOT / agent_id / "normalized_docs"
    if not norm_dir.is_dir():
        agent = get_agent(agent_id)
        if not agent:
            raise HTTPException(status_code=404, detail=f"Agent '{agent_id}' not found")
        store, index_db, _cfg, _pb = ensure_v2_agent_stores(agent)
        norm_dir = Path(store.db_path).parent / "normalized_docs"
        store.close()
        index_db.close()

    auth_ctx = resolve_auth_context(authorization)
    manifest_path = norm_dir / "manifest.json"
    doc_acl: list[str] = []
    if manifest_path.exists():
        try:
            m_data = json.loads(manifest_path.read_text(encoding="utf-8"))
            docs_meta = m_data.get("documents") or m_data.get("docs") or m_data.get("files") or {}
            if isinstance(docs_meta, dict):
                entry = docs_meta.get(safe_name) or {}
                if not entry:
                    for key, val in docs_meta.items():
                        if isinstance(val, dict) and safe_name in (
                            Path(str(key)).name,
                            Path(str(val.get("source_doc") or "")).name,
                            Path(str(val.get("filename") or "")).name,
                            Path(str(val.get("md_file") or "")).name,
                        ):
                            entry = val
                            break
                doc_acl = list(entry.get("acl_groups") or [])
            elif isinstance(docs_meta, list):
                for entry in docs_meta:
                    if not isinstance(entry, dict):
                        continue
                    names = {
                        Path(str(entry.get("source_doc") or "")).name,
                        Path(str(entry.get("filename") or "")).name,
                        Path(str(entry.get("md_file") or "")).name,
                    }
                    names.discard("")
                    if safe_name in names or (f"{safe_name}.md" in names):
                        doc_acl = list(entry.get("acl_groups") or [])
                        break
        except Exception:
            doc_acl = []

    if auth_ctx["user_groups"] is not None and not is_acl_allowed(doc_acl, auth_ctx["user_groups"]):
        raise HTTPException(status_code=403, detail=f"Access denied for source '{safe_name}'")

    md_path = norm_dir / f"{safe_name}.md"
    if not md_path.exists():
        md_path = norm_dir / safe_name
    if not md_path.exists() or not md_path.is_file():
        raise HTTPException(status_code=404, detail=f"Normalized source '{safe_name}' not found")

    all_lines = md_path.read_text(encoding="utf-8", errors="replace").splitlines()
    start = max(1, int(line_start))
    end = max(start, min(len(all_lines), int(line_end))) if all_lines else 0
    sliced = [
        {"line_no": idx, "text": all_lines[idx - 1]}
        for idx in range(start, end + 1)
    ] if all_lines and start <= len(all_lines) else []
    return {
        "agent_id": agent_id,
        "source_doc": safe_name,
        "total_lines": len(all_lines),
        "line_start": start,
        "line_end": end,
        "lines": sliced,
    }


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


@app.get("/governance/proposals")
async def list_governance_proposals(
    agent_id: str = "neovolt",
    status: str | None = None,
    limit: int = 100,
) -> dict[str, Any]:
    """List HITL governance proposals (harness patches and induced ontology edges)."""
    gov = _open_governance_store(agent_id)
    try:
        proposals = gov.list_proposals(agent_id=agent_id, status=status, limit=limit)
    finally:
        gov.close()
    return {"agent_id": agent_id, "proposals": proposals}


@app.post("/governance/proposals/{proposal_id}/approve")
async def approve_governance_proposal(proposal_id: str, req: GovernanceReviewRequest) -> dict[str, Any]:
    """Approve a pending governance proposal and apply promotion/edge pinning."""
    gov = _open_governance_store(req.agent_id)
    reg = _open_harness_registry(req.agent_id)
    agent = get_agent(req.agent_id)
    store = None
    index_db = None
    if agent:
        store, index_db, _cfg, _pb = ensure_v2_agent_stores(agent)
    try:
        updated = gov.approve_proposal(
            proposal_id,
            reviewer=req.reviewer,
            note=req.note,
            registry=reg,
            store=store,
        )
    finally:
        gov.close()
        reg.close()
        if store is not None:
            store.close()
        if index_db is not None:
            index_db.close()
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Proposal '{proposal_id}' not found")
    return updated


@app.post("/governance/proposals/{proposal_id}/reject")
async def reject_governance_proposal(proposal_id: str, req: GovernanceReviewRequest) -> dict[str, Any]:
    """Reject a pending governance proposal."""
    gov = _open_governance_store(req.agent_id)
    reg = _open_harness_registry(req.agent_id)
    try:
        updated = gov.reject_proposal(
            proposal_id,
            reviewer=req.reviewer,
            note=req.note,
            registry=reg,
        )
    finally:
        gov.close()
        reg.close()
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Proposal '{proposal_id}' not found")
    return updated


@app.post("/governance/edges/pin")
async def pin_governance_edge(req: PinEdgeRequest) -> dict[str, Any]:
    """Pin an ontology edge in both GovernanceStore and OntologyStore."""
    gov = _open_governance_store(req.agent_id)
    agent = get_agent(req.agent_id)
    store = None
    index_db = None
    if agent:
        store, index_db, _cfg, _pb = ensure_v2_agent_stores(agent)
    try:
        if store is not None:
            meta = dict(req.metadata or {})
            meta["pinned_by"] = req.pinned_by
            store.upsert_edge(
                {
                    "src": req.src,
                    "dst": req.dst,
                    "relation": req.relation,
                    "weight": float(req.weight),
                    "origin": "human_pinned",
                    "metadata": meta,
                }
            )
        pinned = gov.pin_edge(
            agent_id=req.agent_id,
            src=req.src,
            dst=req.dst,
            relation=req.relation,
            metadata=req.metadata,
            pinned_by=req.pinned_by,
        )
    finally:
        gov.close()
        if store is not None:
            store.close()
        if index_db is not None:
            index_db.close()
    return pinned


@app.get("/traces")
async def list_agent_traces(
    agent_id: str = "neovolt",
    limit: int = 50,
    only_failures: bool = False,
) -> dict[str, Any]:
    """List persisted query traces for an agent."""
    trace_store = open_agent_trace_store(agent_id)
    try:
        traces = trace_store.list_traces(agent_id=agent_id, limit=limit, only_failures=only_failures)
    finally:
        trace_store.close()
    return {"agent_id": agent_id, "traces": traces}


@app.get("/traces/{trace_id}")
async def get_agent_trace(trace_id: str, agent_id: str = "neovolt") -> dict[str, Any]:
    """Retrieve a single hydrated trace with spans, candidates, and failure signals."""
    trace_store = open_agent_trace_store(agent_id)
    try:
        trace = trace_store.get_trace(trace_id)
    finally:
        trace_store.close()
    if trace is None:
        raise HTTPException(status_code=404, detail=f"Trace '{trace_id}' not found")
    return trace


@app.post("/traces/{trace_id}/feedback")
async def post_trace_feedback(trace_id: str, req: FeedbackRequest) -> dict[str, Any]:
    """Attach user feedback to a trace (negative feedback auto-logs user_thumbs_down signal)."""
    trace_store = open_agent_trace_store(req.agent_id)
    try:
        updated = trace_store.record_feedback(
            trace_id,
            rating=req.rating,
            thumbs_down=req.thumbs_down,
            comment=req.comment,
            expected_answer=req.expected_answer,
        )
    finally:
        trace_store.close()
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Trace '{trace_id}' not found")
    return updated


@app.post("/chat")
async def chat_sync(
    req: ChatRequest,
    authorization: str | None = Header(default=None),
) -> dict[str, Any]:
    """Synchronous chat endpoint (§6.1)."""
    auth_ctx = resolve_auth_context(authorization, fallback_groups=req.user_groups)
    graph = SIGAGraph()
    initial_state = {
        "query": req.message,
        "agent_id": req.agent_id,
        "params": req.params,
        "session_id": req.session_id or "",
        "user_groups": auth_ctx["user_groups"],
        "mask_pii": req.mask_pii,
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
        "query_frame": result_state.get("query_frame", {}),
        "query_keywords": result_state.get("query_keywords", []),
        "derived_keywords": result_state.get("derived_keywords", []),
        "matched_clusters": result_state.get("matched_clusters", []),
        "active_clauses": result_state.get("active_clauses", []),
        "sub_query_count": result_state.get("sub_query_count", 0),
        "abstained": bool(result_state.get("abstained", False)),
        "fidelity_report": result_state.get("fidelity_report", {}),
        "network_trace": result_state.get("network_trace", {}),
        "superseded_facts": result_state.get("superseded_facts", []),
        "file_inspect_results": result_state.get("file_inspect_results", []),
        "data_caveats": result_state.get("data_caveats", []),
        "trace_id": result_state.get("trace_id", ""),
        "session_id": result_state.get("session_id", ""),
        "total_latency_ms": result_state.get("total_latency_ms", 0.0),
        "prompt_tokens": result_state.get("prompt_tokens", 0),
        "completion_tokens": result_state.get("completion_tokens", 0),
        "cost_usd": result_state.get("cost_usd", 0.0),
        "pii_masked_count": result_state.get("pii_masked_count", 0),
    }


@app.post("/chat/stream")
async def chat_stream(
    req: ChatRequest,
    authorization: str | None = Header(default=None),
) -> StreamingResponse:
    """True Async SSE streaming chat endpoint adhering to §6.4 micro-sequence."""
    auth_ctx = resolve_auth_context(authorization, fallback_groups=req.user_groups)

    async def event_generator() -> AsyncGenerator[str, None]:
        # 1. Immediate accepted event (§6.4 Step 2)
        yield f"event: status\ndata: {json.dumps({'stage': 'accepted'}, ensure_ascii=False)}\n\n"
        await asyncio.sleep(0)

        graph = SIGAGraph()
        initial_state = {
            "query": req.message,
            "agent_id": req.agent_id,
            "params": req.params,
            "session_id": req.session_id or "",
            "user_groups": auth_ctx["user_groups"],
            "mask_pii": req.mask_pii,
        }

        try:
            # 2. Stream graph stages + live v2/v3 agentic events without blocking event loop
            final_state = {}
            async for next_stage, state in graph.astream(initial_state):
                if next_stage == "v2_event":
                    ev_name = state.get("event", "v2_event")
                    ev_data = state.get("data", {})
                    yield f"event: {ev_name}\ndata: {json.dumps(ev_data, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0)
                    continue
                final_state = state
                if next_stage != "accepted":
                    yield f"event: status\ndata: {json.dumps({'stage': next_stage}, ensure_ascii=False)}\n\n"
                    await asyncio.sleep(0)

            final_answer = final_state.get("final_answer", "")

            # 3. Stream tokens in 80-char chunks (§6.4 Step 7)
            chunk_size = 80
            for i in range(0, len(final_answer), chunk_size):
                token_chunk = final_answer[i : i + chunk_size]
                yield f"event: token\ndata: {json.dumps({'token': token_chunk}, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0)

            # 4. Final done payload (§6.4 Step 8)
            done_payload = {
                "final_answer": final_answer,
                "scorecard": final_state.get("scorecard", {}),
                "checks": final_state.get("checks", {}),
                "warnings": final_state.get("warnings", []),
                "error": final_state.get("error"),
                "engine_version": final_state.get("engine_version", "v1"),
                "hops": final_state.get("hops", []),
                "query_frame": final_state.get("query_frame", {}),
                "query_keywords": final_state.get("query_keywords", []),
                "derived_keywords": final_state.get("derived_keywords", []),
                "matched_clusters": final_state.get("matched_clusters", []),
                "active_clauses": final_state.get("active_clauses", []),
                "sub_query_count": final_state.get("sub_query_count", 0),
                "abstained": bool(final_state.get("abstained", False)),
                "fidelity_report": final_state.get("fidelity_report", {}),
                "network_trace": final_state.get("network_trace", {}),
                "superseded_facts": final_state.get("superseded_facts", []),
                "file_inspect_results": final_state.get("file_inspect_results", []),
                "data_caveats": final_state.get("data_caveats", []),
                "trace_id": final_state.get("trace_id", ""),
                "session_id": final_state.get("session_id", ""),
                "total_latency_ms": final_state.get("total_latency_ms", 0.0),
                "prompt_tokens": final_state.get("prompt_tokens", 0),
                "completion_tokens": final_state.get("completion_tokens", 0),
                "cost_usd": final_state.get("cost_usd", 0.0),
                "pii_masked_count": final_state.get("pii_masked_count", 0),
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
