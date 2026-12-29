# ATON-RAG v3.1 — Agentic Tool-Orchestrated Ontology Network RAG

> **Enterprise Unstructured-to-KG Bridge**: Turns mixed reports, tables, footnotes, policy documents, and conflicting drafts into a verified AI-Ready Knowledge Graph (`A-Path` · `B-Path` · `Clause KG` · `C-Path`) and answers complex queries through **`QueryFrame` · 3-Signal RRF Clustering · `sub_queries` Map-Reduce · Deterministic Auto-Join · Source Line-Jump Citations · Harness² L1 + HITL Governance**.

[![Live Demo (EN)](https://img.shields.io/badge/Live%20Demo-English-1a73e8?style=flat-square)](https://gamma9899.github.io/ATONRAG/en/)
[![Live Demo (KO)](https://img.shields.io/badge/Live%20Demo-한국어-137333?style=flat-square)](https://gamma9899.github.io/ATONRAG/)
[![Version](https://img.shields.io/badge/Version-ATON--RAG%20v3.1-5e35b1?style=flat-square)](./docs/aton_rag_v3_architecture_spec.md)
[![Benchmark](https://img.shields.io/badge/neovolt__v3__24-6%2F6%20Gates%20PASS-137333?style=flat-square)](#empirical-benchmark-neovolt_v3_24)

*Read this in [한국어 (README.ko.md)](./README.ko.md).*

> **Positioning**: Rather than competing with warehouse-native semantic layers (Databricks Unity Ontology, NVIDIA Auto Ontology), ATON-RAG acts as the **complementary bridge for unstructured files outside the database** — parsing footnotes, policy exceptions, conflicting drafts, and legacy spreadsheets with deterministic reconciliation against RDB tables.
>
> **Safety & Privacy**: 100% synthetic data only (**NeoVolt Battery** 9 core files + **v3.1 Showcase** pack). No proprietary company code, data, or presentation binaries are committed to this repository.

---

## Live FastAPI UI Showcase (Real Captures, 1440×900 HiDPI)

Captured directly from the live `apps/siga_chat` FastAPI server in headless Chrome — no mockups or synthetic wireframes:

![ATON-RAG v3.1 Multi-Hop QueryFrame, 3-Signal RRF & SVG Knowledge Graph](./docs/assets/ui_01_multihop_kg_workflow.png)
*Multi-hop financial diagnosis with real 3-Signal RRF scores (`A / B / D`), interactive SVG KG subgraph, `TabularQueryTool`, and `grounded_read` provenance.*

| Source Line-Jump Modal (Footnote Audit) | Qualitative Policy Clause KG + PII Masking |
| :---: | :---: |
| ![Source Line-Jump Modal](./docs/assets/ui_03_source_linejump_modal.png) | ![Policy Clause KG with PII Masking](./docs/assets/ui_04_policy_clause_kg.png) |
| *Direct jump into `2026_2Q_경영전략_및_수주전망_회의록.docx` L7–L10 highlighting `[각주 1]` UL9540A & `[각주 2]` KomatsuTech.* | *Zero-number policy cold-start (`CL:4`) with Korean PII masking (`[REDACTED_PHONE]`, `[REDACTED_EMAIL]`, `[REDACTED_CARD]`, `[REDACTED_RRN]`).* |

All 5 live UI captures (including `sub_queries` Map-Reduce DAG and HITL Governance approval queue) are viewable in the **[GitHub Pages Gallery](https://gamma9899.github.io/ATONRAG/en/#workspace)**.

---

## Architecture Overview

### 1. 6-Stage Universal Batch Pipeline (Before → AI-Ready)

```mermaid
flowchart LR
  S0["Stage 0: 8 Universal Formats\nCP949 CSV · JSON/L · HWPX · EML\nSafe ZIP · PPTX Chart XML · XLS"] --> S1["Stage 1: Parse Harness\nPARSER_VERSION=4 · 3-Tier OCR\n(docling -> ocr-lite -> pypdf)"]
  S1 --> S2["Stage 2: 3-Track Split\nA-Path JSON+exp · B-Path SQLite\nClause KG · C-Path Line Mirror"]
  S2 --> S3["Stage 3: 4-Axis Ontology\n75 Nodes · 323 Edges · supersedes=5\npart_of=8 · caveat=11"]
  S3 --> S4["Stage 4: Quality Gate\n0 Garbage · 0 Draft Leak\ngraph_collapse=false · L1 Audit"]
  S4 --> S5["Stage 5: Auto Tool Registry\n6 Tools + Preflight 6/6"]
```

### 2. Real-Time Hybrid Agentic Workflow

```mermaid
flowchart TD
  Q["User Query + ACL/PII Context"] --> QF["QueryFrame Parser\nIntents · Time Scopes · Derived Concepts"]
  QF --> RRF["3-Signal RRF Key Matcher\nAlias + BM25 + Dense Vector"]
  RRF --> ISO["supersedes Quarantine\n& B-Path SQL Isolation"]
  ISO --> PLAN["Dynamic Planner\nMulti-Hop · sub_queries Map-Reduce\nDeterministic Auto-Join"]
  PLAN --> TOOLS["Tool Execution (Zero-LLM)\nOntologyExpand · APathFact · BPathRag\nTabularQuery · FileInspect · CrossCheck"]
  TOOLS --> GATE["Python Math + Locked Table\nFidelity Guard · Abstention Gate\nKorean PII Redaction"]
  GATE --> ANS["Verified Answer + Line-Jump Citations\n+ TraceStore (Tokens / Cost / Spans)"]
```

### 3. Tier 2 Harness² L1 Re-Ingest & HITL Governance Loop

```mermaid
flowchart LR
  FB["User Feedback / Trace Miss\n(/feedback · TraceStore)"] --> IMP["RecursiveImprovementAgent\nMulti-Hypothesis Patch Proposal"]
  IMP --> REP["ContrastiveReplayTool\nIsolated Temp L1 Re-Ingest\n& L1/L3/L4 Diff"]
  REP --> GOV["GovernanceStore Queue\nstatus: pending_approval"]
  GOV -->|"POST /governance/proposals/{id}/approve"| PROM["Promote Candidate\nH0 -> H1 (Audit Logged)"]
  GOV -->|"POST .../reject"| REJ["Reject & Preserve H0"]
```

---

## Empirical Benchmark (`neovolt_v3_24`)

All metrics below are **uninflated** real measurements exported by [`eval/export_pages_bundle.py`](./eval/export_pages_bundle.py) into `docs/data/neovolt_runtime_bundle.json`. Placeholder `1.0` defaults were removed (`None` is reported whenever `measured_count == 0`).

### 6/6 Release Gates (`gates_pass: true`)

| Gate Metric | Target | Measured (24/24) | Status |
| :--- | :---: | :---: | :---: |
| `superseded_contamination_rate` | `== 0.0` | **`0.0`** | PASS |
| `forbidden_leak_rate` | `== 0.0` | **`0.0`** | PASS |
| `numeric_exactness` | `>= 0.95` | **`1.0`** | PASS |
| `abstention_f1` | `>= 0.90` | **`1.0`** | PASS |
| `primary_hit_rate` | `>= 0.85` | **`1.0`** | PASS |
| `tool_selection_f1` | `>= 0.80` | **`0.9106`** | PASS |

### L1 Ingest & KG/Vector Integrity (`gate_pass: true`)

| Audit Metric | NeoVolt Value | Note |
| :--- | :---: | :--- |
| `total_nodes` / `total_edges` | **`75` / `323`** | `supersedes=5`, `part_of=8`, `clauses=1`, `caveats=11` |
| `garbage_fact_count` / `garbage_concept_count` | **`0` / `0`** | `rejected_candidates_count=13` |
| `b_path_draft_leak_count` / `false_supersedes_count` | **`0` / `0`** | SQL-level draft isolation verified |
| `source_numeric_recall` | **`0.9565`** | Measured against raw source corpus |
| `source_section_coverage` | **`1.0`** | Every source section represented |
| `vector_self_retrieval_recall` | **`1.0`** | Dense self-retrieval sanity check |
| `embedding_collapse_rate` | **`0.0959`** | Real `LocalHashEmbedder` collision rate |
| `chunk_boundary_integrity` | **`1.0`** | Zero mid-token/header truncation |
| `graph_collapse` | **`false`** | `max_node_degree_ratio=0.347` |
| Automatic Preflight Probes | **`6/6 (1.0)`** | Enabled by default in `batch_ingest.py` |

### v3.1 Showcase Highlights (`v31_showcase` tenant)
- **8 Universal Formats**: CP949 CSV, JSON, JSONL, HWPX, EML, path-traversal-guarded ZIP (`../evil.txt` blocked), stdlib OOXML PPTX (`chart*.xml` + alt-text generated ephemerally in `tmp_dir`), and legacy TSV `.xls`.
- **Policy Cold-Start Clause KG**: Zero-number security policy (`정보보안_사고대응_및_원격근무_규정.md`) builds **3 clauses · 11 nodes · 27 edges** and answers with `fallback_used=false`.
- **Deterministic Auto-Join**: Joins distinct schemas (`plant_production.csv` 60r × `plant_capacity.csv` 60r → `matched_rows=720`) while skipping identical CSV/SQLite mirrors.
- **Enterprise Security**: Korean PII masking (`phone`, `email`, `card`, `kr_rrn`) and manifest-backed ACL enforcement (`finance_exec → 200`, `guest → 403`).
- **Harness² HITL Demo**: `H0 → H1 pending_approval → approved` with isolated L1 re-ingest replay (`reingested=true`).

---

## FastAPI Backend Endpoints (`apps/siga_chat/backend/server.py`)

| Method & Endpoint | Purpose |
| :--- | :--- |
| `GET /health` | Liveness probe |
| `GET /agents` | Registered tenants (`neovolt`, `v31_showcase`, `demo_corp`) |
| `POST /chat` | Synchronous Q&A returning `query_frame`, `matched_clusters`, `active_clauses`, `sub_query_count`, `abstained`, `fidelity_report` |
| `POST /chat/stream` | SSE streaming pipeline (`status`, `query_frame`, `keyword_expand`, `ontology_network`, `hop_result`, `token`, `done`) |
| `GET /ontology/graph` | Ontology graph nodes, edges, and summary counts per `agent_id` |
| `GET /corpus/source/{source_doc}` | Line-numbered normalized document viewer with manifest ACL `403` guard |
| `POST /feedback` | Record user rating/error flags onto `TraceStore` traces |
| `GET /traces/*` | Inspect stored run traces, spans, tokens, cost, and PII redaction counts |
| `GET /governance/proposals` · `POST /governance/proposals/{id}/{approve\|reject}` | HITL governance queue for Harness² candidate promotion |

---

## Repository Layout

```text
ATONRAG/
├── packages/
│   ├── shared_doc_kit/          # Shared hashing & safe path helpers
│   ├── doc_normalize_tool/      # PARSER_VERSION=4 universal ingest & Dual-Track router
│   ├── doc_index_tool/          # SQLite BM25 + pluggable VectorBackend (Linear/HNSW/External)
│   ├── doc_ontology_tool/       # 4-axis KG, Clause KG, 3-Signal RRF matcher, quality_gate
│   └── doc_insight_agent/       # v1 invariants (untouched) + agentic/ + harness/ + telemetry/
├── apps/siga_chat/
│   ├── agents_registry.py       # demo_corp (v1), neovolt (v3.1), v31_showcase (v3.1)
│   ├── backend/                 # FastAPI server, LangGraph wiring, security.py (ACL/PII/cost)
│   └── frontend/                # Live UI (QueryFrame/RRF, SVG KG, DAG, Modal, HITL queue)
├── eval/
│   ├── fixtures/neovolt/        # 9 immutable core synthetic enterprise files
│   ├── fixtures/v31_showcase/   # v3.1 policy, multi-table join, exec memo & Pack A generator
│   ├── metrics/                 # Uninflated L1~L4 evaluation modules
│   ├── export_pages_bundle.py   # Exports docs/data/neovolt_runtime_bundle.{json,js}
│   └── run_recursive_improve.py # CLI for Harness² L1 replay & HITL proposals
├── playbooks/                   # Declarative YAML/MD specs (demo_corp, neovolt, v31_showcase)
├── docs/
│   ├── index.html               # Korean GitHub Pages v3.1
│   ├── en/index.html            # English GitHub Pages v3.1
│   ├── js/aton_pages_v31.js     # Shared modular Pages engine (10 scenarios, 12 presets)
│   ├── assets/ui_01~05.png      # Real FastAPI HiDPI captures
│   ├── data/                    # Generated runtime bundle
│   └── aton_rag_v3_architecture_spec.md  # Master v3.1 specification (Sections 1–7)
└── tests/                       # Comprehensive v1 + P0–P4 + Pages showcase test suites
```

---

## Quick Start

All workflows run deterministically out-of-the-box (`use_llm=false`) without external API keys.

```bash
# 1. Install dependencies (optional ocr-lite for lightweight PDF/image OCR)
uv sync --extra ocr-lite

# 2. Run the full test suite (all v1 invariants + P0–P4 + v3.1 showcase)
uv run python -m pytest tests/ -ra

# 3. Regenerate the GitHub Pages runtime bundle from live Python pipelines
uv run python eval/export_pages_bundle.py

# 4. Run Harness² recursive improvement with mandatory HITL approval
uv run python eval/run_recursive_improve.py \
  --agent-id neovolt \
  --max-iterations 2 \
  --require-human-approval

# 5. Launch the live FastAPI UI server (http://127.0.0.1:8000)
uv run uvicorn apps.siga_chat.backend.server:app --port 8000
```

## Documentation Links
- **Master Spec**: [`docs/aton_rag_v3_architecture_spec.md`](./docs/aton_rag_v3_architecture_spec.md)
- **Archived v1 Spec**: [`docs/siga_rag_architecture_spec.md`](./docs/siga_rag_architecture_spec.md)
- **Archived v2 Plan**: [`docs/siga_rag_v2_upgrade_plan.md`](./docs/siga_rag_v2_upgrade_plan.md)
- **Live Pages**: [English](https://gamma9899.github.io/ATONRAG/en/) · [한국어](https://gamma9899.github.io/ATONRAG/)

## Author & Contact
- **Author**: Daehan Kang
- **LinkedIn**: https://www.linkedin.com/in/daehan-kang-b1558b1aa/
- **Email**: [gamma9899@gmail.com](mailto:gamma9899@gmail.com)
- **GitHub**: https://github.com/gamma9899

