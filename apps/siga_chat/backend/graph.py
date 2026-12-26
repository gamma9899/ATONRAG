"""LangGraph execution graph for SIGA-RAG (§2.2, §2.4).

Topology:
START → prepare → plan → extract → derive → synthesize → check → END
         │ empty query ─────────────────────────────────────→ END

Stages:
1. prepare: agent resolution, manifest loading, pipeline gating, config scope.
2. plan: inventory collection, lexicon building, scenario matching, outline lock.
3. extract: lookup or loop path, grid extraction, datum evaluation, L2 prose.
4. derive: deterministic calculation via OPS registry (no LLM).
5. synthesize: code-rendered tables first, section prose prompts, markdown output.
6. check: slot scorecard, cell rate, stop reason, warning aggregation (no LLM).
"""

from __future__ import annotations

import asyncio
import json
import logging
import queue
import threading
from pathlib import Path
from typing import Any, AsyncGenerator, Generator

from doc_insight_agent.config import Budget, Config
from doc_insight_agent.derive import compute_derived
from doc_insight_agent.lookup import run_lookup
from doc_insight_agent.loop import run_loop
from doc_insight_agent.pipeline import (
    apply_pipeline_params,
    apply_question_gating,
    get_derive_steps,
    get_methods,
    load_pipeline,
)
from doc_insight_agent.plan import (
    build_insight_plan,
    scenario_match,
    seed_plan_from_pipeline,
)
from doc_insight_agent.recon import collect_inventory
from doc_insight_agent.render import (
    build_section_prompts,
    load_playbook,
    synthesize_by_sections,
)
from doc_insight_agent.retrieval import fill_narrative_slots
from doc_insight_agent.scorecard import slot_scorecard
from doc_normalize_tool.normalize import normalize_file
from parse_harness.parse_client import parse_pdf_to_dir

from apps.siga_chat.agents_registry import get_agent

logger = logging.getLogger(__name__)


class SIGAGraphState(dict):
    """Execution state container across the 6 graph nodes."""
    pass


def prepare_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 1: prepare (§2.4)."""
    query = state.get("query", "").strip()
    if not query:
        state["error"] = "empty_query"
        state["final_answer"] = ""
        state["stop_early"] = True
        return state

    agent_id = state.get("agent_id", "demo_corp")
    agent = get_agent(agent_id)
    if not agent:
        state["error"] = f"Unknown agent_id: {agent_id}"
        state["final_answer"] = ""
        state["stop_early"] = True
        return state

    state["agent_info"] = agent.to_dict()
    state["playbook_path"] = agent.playbook_path
    state["playbook_text"] = load_playbook(agent.playbook_path)

    # Load and gate pipeline
    params = state.get("params") or {}
    raw_pipeline = load_pipeline(agent.pipeline_path)
    pipeline = apply_pipeline_params(raw_pipeline, params)

    scenario_id = params.get("scenario_id") or scenario_match(pipeline, query, params)
    if scenario_id:
        params["scenario_id"] = scenario_id
    pipeline = apply_question_gating(pipeline, params)

    state["pipeline"] = pipeline
    state["scenario_id"] = scenario_id
    state["params"] = params

    # Config & budget
    cfg = state.get("config") or Config.from_env()
    state["config"] = cfg
    state["budget"] = Budget.from_config(cfg)

    # Load corpus manifest & files
    manifest_path = agent.manifest_path
    files: list[dict[str, Any]] = []
    blocks_by_file: dict[str, list[dict[str, Any]]] = {}

    if manifest_path and Path(manifest_path).exists():
        m_data = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        files = m_data.get("files", [])

        cache_dir = Path(".cache") / "normalize"
        parsed_base = Path(".cache") / "parsed"

        manifest_base = Path(manifest_path).resolve().parent
        for entry in files:
            loc = entry.get("local_path", "")
            rel = entry.get("rel_path", "")
            f_path: Path | None = None
            candidates: list[Path] = []
            if loc:
                lp = Path(loc)
                candidates.append(lp)
                if not lp.is_absolute():
                    candidates.append(manifest_base / lp)
                candidates.append(manifest_base / lp.name)
            if rel:
                rp = Path(rel)
                candidates.append(rp)
                if not rp.is_absolute():
                    candidates.append(manifest_base / rp)
                candidates.append(manifest_base / rp.name)
            for cand in candidates:
                if cand.exists() and cand.is_file():
                    f_path = cand
                    break
            if f_path is None:
                continue

            tags = entry.get("tags", [])
            p_dir = None
            if f_path.suffix.lower() == ".pdf":
                p_dir = parsed_base / f_path.stem
                if not p_dir.exists():
                    try:
                        parse_pdf_to_dir(f_path, p_dir)
                    except Exception as e:
                        logger.warning("Could not pre-parse %s: %s", f_path, e)
                        p_dir = None

            blocks = normalize_file(
                f_path,
                cache_dir=cache_dir,
                tags=tags,
                parsed_dir=str(p_dir) if p_dir else None,
            )
            blocks_by_file[str(f_path)] = blocks

    state["files"] = files
    state["blocks_by_file"] = blocks_by_file
    return state


def plan_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 2: plan (§2.4)."""
    if state.get("stop_early"):
        return state

    query = state["query"]
    files = state["files"]
    pipeline = state["pipeline"]
    config = state["config"]
    budget = state["budget"]
    blocks_by_file = state["blocks_by_file"]

    inventory = collect_inventory(files)
    state["inventory"] = inventory

    # Build or seed plan
    scenario_id = state.get("scenario_id")
    if config.use_llm:
        from doc_insight_agent.lexicon import build_lexicon
        from doc_insight_agent.llm_client import LLMClient

        grids = [b for b_list in blocks_by_file.values() for b in b_list if b.get("type") in ("grid", "table")]
        lexicon = build_lexicon(grids, pipeline)
        state["lexicon"] = lexicon

        llm_client = None
        try:
            llm_client = LLMClient(config, budget)
        except Exception:
            pass

        plan = build_insight_plan(query, inventory, lexicon, pipeline, config, budget, llm_client=llm_client)
    else:
        plan = seed_plan_from_pipeline(pipeline, query, state.get("params"))

    state["plan"] = plan
    return state


def extract_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 3: extract (§2.4)."""
    if state.get("stop_early"):
        return state

    plan = state["plan"]
    files = state["files"]
    blocks_by_file = state["blocks_by_file"]
    config = state["config"]
    budget = state["budget"]
    inventory = state["inventory"]

    llm_client = None
    if config.use_llm:
        try:
            from doc_insight_agent.llm_client import LLMClient
            llm_client = LLMClient(config, budget)
        except Exception:
            pass

    if config.lookup:
        extract_result = run_lookup(plan, inventory, blocks_by_file, config, budget)
    else:
        extract_result = run_loop(plan, inventory, blocks_by_file, config, budget, llm_client=llm_client)

    accepted = extract_result["accepted"]
    rejected = extract_result.get("rejected", [])
    warnings = extract_result.get("warnings", [])
    stop_reason = extract_result.get("stop_reason", "")

    # Optional L2 narrative fill (if index_db available)
    index_db = state.get("index_db")
    if index_db:
        narrative_datums = fill_narrative_slots(
            plan.get("slots", []),
            accepted,
            query=state["query"],
            index_db=index_db,
        )
        for sid, d_list in narrative_datums.items():
            accepted.setdefault(sid, []).extend(d_list)

    state["accepted"] = accepted
    state["rejected"] = rejected
    state["extract_warnings"] = warnings
    state["stop_reason"] = stop_reason
    return state


def derive_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 4: derive (§2.4)."""
    if state.get("stop_early"):
        return state

    pipeline = state["pipeline"]
    accepted = state["accepted"]
    slots = state["plan"].get("slots", [])

    derived, derive_warnings = compute_derived(
        get_derive_steps(pipeline),
        get_methods(pipeline),
        accepted,
        slots,
    )

    state["derived"] = derived
    state["derive_warnings"] = derive_warnings
    return state


def synthesize_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 5: synthesize (§2.4)."""
    if state.get("stop_early"):
        return state

    plan = state["plan"]
    accepted = state["accepted"]
    derived = state["derived"]
    playbook_text = state["playbook_text"]
    config = state["config"]
    budget = state["budget"]

    llm_client = None
    if config.use_llm:
        try:
            from doc_insight_agent.llm_client import LLMClient
            llm_client = LLMClient(config, budget)
        except Exception:
            pass

    prompts = build_section_prompts(plan, accepted, derived, playbook_text)
    final_answer = synthesize_by_sections(
        prompts,
        config,
        budget,
        llm_client=llm_client,
        playbook_text=playbook_text,
    )

    state["prompts"] = prompts
    state["final_answer"] = final_answer
    return state


def check_node(state: SIGAGraphState) -> SIGAGraphState:
    """Node 6: check (§2.4)."""
    if state.get("stop_early"):
        return state

    plan = state["plan"]
    accepted = state["accepted"]
    derived = state["derived"]
    pipeline = state["pipeline"]

    sc = slot_scorecard(plan, accepted, derived, pipeline)
    state["scorecard"] = sc
    state["checks"] = sc.get("summary", {})

    all_warnings = (
        state.get("extract_warnings", [])
        + [w.get("reason", str(w)) for w in state.get("derive_warnings", [])]
    )
    state["warnings"] = all_warnings
    return state


def _is_v2_request(state: dict[str, Any]) -> bool:
    agent_id = state.get("agent_id", "demo_corp")
    agent = get_agent(agent_id)
    if agent and getattr(agent, "engine_version", "v1") == "v2":
        return True
    cfg = state.get("config")
    if cfg and getattr(cfg, "engine_mode", "v1") == "v2" and agent_id != "demo_corp":
        return True
    return False


def ensure_v2_agent_stores(
    agent: Any,
    cache_root: str | Path = ".cache/v2",
) -> tuple[Any, Any, dict[str, Any], str]:
    """Ensure Dual-Track IndexDB and OntologyStore exist for a v2 agent."""
    import yaml
    from doc_index_tool.index_db import IndexDB
    from doc_ontology_tool.graph_store import OntologyStore

    from eval.batch_ingest import run_dual_track_ingest

    base_dir = Path(cache_root) / agent.agent_id
    ont_path = base_dir / "ontology.sqlite"
    idx_path = base_dir / "index.sqlite"
    norm_dir = base_dir / "normalized_docs"

    playbook_cfg: dict[str, Any] = {}
    if agent.pipeline_path and Path(agent.pipeline_path).exists():
        playbook_cfg = yaml.safe_load(Path(agent.pipeline_path).read_text(encoding="utf-8")) or {}
    playbook_text = load_playbook(agent.playbook_path) if agent.playbook_path else ""

    if not ont_path.exists() or not idx_path.exists() or not norm_dir.exists():
        run_dual_track_ingest(
            agent_id=agent.agent_id,
            manifest_path=agent.manifest_path,
            golden_set_path=getattr(agent, "golden_set_path", None),
            pipeline_path=agent.pipeline_path,
            cache_dir=Path(".cache") / "normalize",
            output_dir=cache_root,
            entity_hint=str(playbook_cfg.get("entity", "")),
        )

    store = OntologyStore(ont_path)
    index_db = IndexDB(idx_path)
    return store, index_db, playbook_cfg, playbook_text


def open_agent_trace_store(
    agent_id: str,
    cache_root: str | Path = ".cache/v2",
) -> Any:
    """Open the persistent TraceStore SQLite DB for a v2 agent."""
    from doc_insight_agent.telemetry.trace_store import TraceStore

    db_path = Path(cache_root) / agent_id / "traces.sqlite"
    return TraceStore(db_path)


def _run_v2_into_state(
    state: SIGAGraphState,
    *,
    on_event: Any = None,
) -> SIGAGraphState:
    from doc_insight_agent.agentic.executor import run_agentic_workflow
    from doc_insight_agent.harness.registry import HarnessRegistry
    from doc_insight_agent.telemetry.trace_store import TraceStore

    from apps.siga_chat.backend.session_store import SessionStore

    query = str(state.get("query", "")).strip()
    if not query:
        state["error"] = "empty_query"
        state["final_answer"] = ""
        state["stop_early"] = True
        return state

    agent_id = state.get("agent_id", "neovolt")
    agent = get_agent(agent_id)
    if not agent:
        state["error"] = f"Unknown agent_id: {agent_id}"
        state["final_answer"] = ""
        state["stop_early"] = True
        return state

    cfg = state.get("config") or Config.from_env()
    budget = state.get("budget") or Budget.from_config(cfg)
    llm_client = None
    if cfg.use_llm:
        try:
            from doc_insight_agent.llm_client import LLMClient
            llm_client = LLMClient(cfg, budget)
        except Exception:
            pass

    store, index_db, playbook_cfg, playbook_text = ensure_v2_agent_stores(agent)
    base_dir = Path(store.db_path).parent
    norm_docs_dir = base_dir / "normalized_docs"
    session_id = str(state.get("session_id") or "")
    user_groups = state.get("user_groups")

    trace_store = TraceStore(base_dir / "traces.sqlite")
    session_store = SessionStore(base_dir / "sessions.sqlite")
    registry = HarnessRegistry(base_dir / "harness.sqlite")
    try:
        latest_ingest = trace_store.get_latest_ingest_run(agent_id)
        session_context = session_store.get_session_context(session_id) if session_id else None
        active_harness = registry.get_active()
        res = run_agentic_workflow(
            query,
            store,
            index_db,
            config=cfg,
            budget=budget,
            playbook_config=playbook_cfg,
            playbook_text=playbook_text,
            llm_client=llm_client,
            on_event=on_event,
            normalized_docs_dir=norm_docs_dir,
            trace_store=trace_store,
            agent_id=agent_id,
            session_id=session_id,
            ingest_run_id=(latest_ingest or {}).get("ingest_run_id", ""),
            harness_version=active_harness["version"],
            harness_spec=active_harness["spec"],
            user_groups=user_groups,
            session_context=session_context,
            mask_pii_output=bool(state.get("mask_pii", False)),
        )
        if session_id:
            excluded_docs = sorted(
                {str(sf.get("source_doc", "")) for sf in (res.get("superseded_facts") or []) if sf.get("source_doc")}
            )
            session_store.append_turn(
                session_id,
                agent_id=agent_id,
                query=query,
                query_frame=res.get("query_frame"),
                trace_id=str(res.get("trace_id") or ""),
                excluded_drafts=excluded_docs,
                answer_summary=str(res.get("final_answer") or "")[:300],
            )
    finally:
        registry.close()
        session_store.close()
        trace_store.close()
        store.close()
        index_db.close()

    state["engine_version"] = "v2"
    state["final_answer"] = res["final_answer"]
    state["scorecard"] = res["scorecard"]
    state["checks"] = res["checks"]
    state["warnings"] = res["warnings"]
    state["stop_reason"] = res["stop_reason"]
    state["abstained"] = bool(res.get("abstained", False))
    state["hops"] = res["hops"]
    state["query_frame"] = res.get("query_frame", {})
    state["query_keywords"] = res["query_keywords"]
    state["derived_keywords"] = res["derived_keywords"]
    state["matched_clusters"] = res.get("matched_clusters", [])
    state["active_clauses"] = res.get("active_clauses", [])
    state["sub_query_count"] = int(res.get("sub_query_count", 0) or 0)
    state["candidate_decisions"] = res.get("candidate_decisions", [])
    state["fidelity_report"] = res.get("fidelity_report", {})
    state["network_trace"] = res["network_trace"]
    state["superseded_facts"] = res["superseded_facts"]
    state["derived_metrics"] = res["derived_metrics"]
    state["tabular_results"] = res["tabular_results"]
    state["file_inspect_results"] = res.get("file_inspect_results", [])
    state["data_caveats"] = res.get("data_caveats", [])
    state["trace_id"] = res.get("trace_id", "")
    state["total_latency_ms"] = res.get("total_latency_ms", 0.0)
    state["prompt_tokens"] = int(res.get("prompt_tokens", 0) or 0)
    state["completion_tokens"] = int(res.get("completion_tokens", 0) or 0)
    state["cost_usd"] = float(res.get("cost_usd", 0.0) or 0.0)
    state["pii_masked_count"] = int(res.get("pii_masked_count", 0) or 0)
    state["session_id"] = session_id
    return state


class SIGAGraph:
    """Deterministic LangGraph runner for the 6-stage core loop (v1) + v2/v3 Agentic router."""

    STAGES = ["prepare", "plan", "extract", "derive", "synthesize", "check"]

    def __init__(self) -> None:
        self.nodes = {
            "prepare": prepare_node,
            "plan": plan_node,
            "extract": extract_node,
            "derive": derive_node,
            "synthesize": synthesize_node,
            "check": check_node,
        }

    def invoke(self, initial_state: dict[str, Any]) -> dict[str, Any]:
        """Execute all nodes synchronously to completion."""
        state = SIGAGraphState(initial_state)
        if _is_v2_request(state):
            return _run_v2_into_state(state)

        for stage_name in self.STAGES:
            fn = self.nodes[stage_name]
            state = fn(state)
            if state.get("stop_early"):
                break
        return state

    def stream(
        self, initial_state: dict[str, Any]
    ) -> Generator[tuple[str, dict[str, Any]], None, None]:
        """True real-time threaded SSE stream generator (§6.4 + v2/v3 events)."""
        state = SIGAGraphState(initial_state)

        if _is_v2_request(state):
            yield ("accepted", state)
            yield ("prepare", state)
            yield ("plan", state)

            ev_q: queue.Queue[tuple[str, Any]] = queue.Queue()
            sentinel = object()

            def _worker() -> None:
                try:
                    res_state = _run_v2_into_state(
                        state,
                        on_event=lambda ev, data: ev_q.put(("v2_event", {"event": ev, "data": data})),
                    )
                    ev_q.put(("result", res_state))
                except Exception as exc:
                    ev_q.put(("error", exc))
                finally:
                    ev_q.put(("sentinel", sentinel))

            thread = threading.Thread(target=_worker, daemon=True)
            thread.start()
            final_state = state
            try:
                while True:
                    kind, payload = ev_q.get()
                    if kind == "sentinel":
                        break
                    if kind == "error":
                        raise payload
                    if kind == "v2_event":
                        yield ("v2_event", payload)
                    elif kind == "result":
                        final_state = payload
            finally:
                thread.join(timeout=5.0)

            if final_state.get("stop_early"):
                yield ("done", final_state)
                return
            yield ("extract", final_state)
            yield ("derive", final_state)
            yield ("synthesize", final_state)
            yield ("check", final_state)
            yield ("done", final_state)
            return

        # Stage 0: accepted
        yield ("accepted", state)

        # Transitioning to first node: prepare
        yield ("prepare", state)

        for i, stage_name in enumerate(self.STAGES):
            fn = self.nodes[stage_name]
            state = fn(state)

            if state.get("stop_early"):
                yield ("done", state)
                return

            # Emit next stage label as required by §6.4 Rule 4
            next_stage = self.STAGES[i + 1] if i + 1 < len(self.STAGES) else "done"
            yield (next_stage, state)

    async def astream(
        self, initial_state: dict[str, Any]
    ) -> AsyncGenerator[tuple[str, dict[str, Any]], None]:
        """True asynchronous SSE stream using asyncio.Queue + worker thread (zero event-loop blocking)."""
        state = SIGAGraphState(initial_state)

        if _is_v2_request(state):
            yield ("accepted", state)
            yield ("prepare", state)
            yield ("plan", state)

            loop = asyncio.get_running_loop()
            aq: asyncio.Queue[tuple[str, Any]] = asyncio.Queue()

            def _put(item: tuple[str, Any]) -> None:
                loop.call_soon_threadsafe(aq.put_nowait, item)

            def _worker() -> None:
                try:
                    res_state = _run_v2_into_state(
                        state,
                        on_event=lambda ev, data: _put(("v2_event", {"event": ev, "data": data})),
                    )
                    _put(("result", res_state))
                except Exception as exc:
                    _put(("error", exc))
                finally:
                    _put(("sentinel", None))

            thread = threading.Thread(target=_worker, daemon=True)
            thread.start()
            final_state = state
            try:
                while True:
                    kind, payload = await aq.get()
                    if kind == "sentinel":
                        break
                    if kind == "error":
                        raise payload
                    if kind == "v2_event":
                        yield ("v2_event", payload)
                    elif kind == "result":
                        final_state = payload
            finally:
                thread.join(timeout=5.0)

            if final_state.get("stop_early"):
                yield ("done", final_state)
                return
            yield ("extract", final_state)
            yield ("derive", final_state)
            yield ("synthesize", final_state)
            yield ("check", final_state)
            yield ("done", final_state)
            return

        for item in self.stream(initial_state):
            yield item
            await asyncio.sleep(0)
