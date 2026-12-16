**[🇺🇸 English](README.md)** | [🇰🇷 한국어 (Korean)](README.ko.md)

---

# ATON-RAG (Agentic Tool-Orchestrated Ontology Network RAG)

> **Format-Agnostic Dual-Track Ingestion + `exp` & OGDA Data-Caveat Lightweight Ontology + 6-Tool Batch Registry (with Hybrid `FileInspectTool` 2-Tier Escalation)**  
> *Built on Zero-Core-Pollution invariants, A↔B hallucination cross-verification, deterministic Python math (`derive.OPS`), and ontology-grounded file inspection (`grounded_read` / `fallback_grep`).*

🌐 **Live Interactive Portfolio Demo (Google Research Light Theme)**:  
- 🇺🇸 **English Demo**: [https://gamma9899.github.io/ATONRAG/en/](https://gamma9899.github.io/ATONRAG/en/)  
- 🇰🇷 **Korean Demo**: [https://gamma9899.github.io/ATONRAG/](https://gamma9899.github.io/ATONRAG/)  
📦 **GitHub Repository**: [https://github.com/gamma9899/ATONRAG](https://github.com/gamma9899/ATONRAG)

---

## 📌 Overview

Enterprise teams rarely store their latest ground-truth numbers in clean SQL warehouses. Authoritative metrics live inside PPTX/PDF/DOCX report tables, outdated provisional numbers linger in Excel drafts, contractual footnotes get stripped by fixed-size vector chunking, and evaluation golden sets are often incomplete or missing source paths.

**ATON-RAG** is a clean-room enterprise **Agentic RAG** framework designed to solve fragmented organizational data without the prohibitive maintenance cost of heavy OWL ontologies or the latency/token explosion of pure filesystem grep agents. Every pipeline is verified end-to-end using 100% synthetic virtual enterprise corpora (**`NeoVolt`** v2.1 and **`DemoCorp`** v1).

### 🔄 2-Stage Batch Ingestion & Auto-Registered Tool Registry

```mermaid
flowchart LR
    SRC["Raw Document Pool (9 Files)\nReports (pptx, docx, pdf)\nTables (xlsx, csv, SQLite RDB)"] --> ROUTE["(1) Format-Agnostic Router\n+ Read-Only normalized_docs/ Mirror"]
    ROUTE -->|"Structured (tables, inline metrics, schemas)"| A["(2A) Track A: JSON + exp\n(>50 rows -> APathTableMeta)"]
    ROUTE -->|"Unstructured (root causes, context)"| B["(2B) Track B: Hybrid RAG\n(BM25 + Vector + source_doc link)"]
    A --> ONT["(3) 2nd Augmentation: Lightweight Ontology\nexp-driven Edges · 3-Way supersedes · Data Caveats"]
    B --> ONT
    A --> TREG["Batch Tool Registry (6 Tools)\nTabularQuery · FileInspectTool · etc."]
    B --> TREG
```

### 🧠 Runtime Query Orchestration (2-Tier Hybrid Escalation)

```mermaid
flowchart LR
    Q["Complex Multi-Hop Query"] --> EXP["Keyword & Derivative Expansion\n(OntologyExpandTool)"]
    EXP --> H1["Hop 1 (Fast Path)\nAPathFactTool: Confirmed Metrics · Pitfall Filter"]
    H1 -->|"Metric divergence / cause / comparison"| H2["Hop 2 (Re-Hop)\nBPathRagTool + TabularQueryTool (Multi-Entity)"]
    H1 -->|"Footnotes / clauses / unmodeled long-tail"| FI["Deep Path (OGDA Constrained Access)\nFileInspectTool (grounded_read / fallback_grep)"]
    H2 --> FI
    FI --> CC["Cross-Check & Derive Node\n(A↔B Gate + derive.OPS Deterministic Math)"]
    CC --> ANS["Executive Report & Audit Trail\n(Metrics · Causes · Excerpts · Exclusions)"]
```

---

## 💡 Key Engineering Features

### 1. 🛡️ Zero-Core-Pollution Architecture
- Core packages under `packages/` contain **zero hardcoded company names, plant names, or domain figures**.
- Domain lexicons, concept hierarchies, causal hints, and golden sets are injected solely through `playbooks/` and `eval/fixtures/`, strictly enforced by `tests/test_v2_invariants.py`.

### 2. 🔀 Format-Agnostic Dual-Track Processing & `exp` Metadata (`doc_normalize_tool`)
- Routes by **element nature** rather than file extension: structured tables and inline metrics go to **Track A (`JSON + exp`)**, while narrative causes and risks go to **Track B (`BM25 + 128-dim Hash/API Vector RAG`)**, linked via shared `source_doc`.
- Every Track-A fact carries a single-line **`exp`** explanation encoding entity, period, confirmation status, and comparison context to prevent silent period/status collisions.
- Large tables exceeding 50 rows (`csv` / `sqlite` / `parquet`) are stored as schema metadata (`APathTableMeta`) and queried Read-Only at runtime by `TabularQueryTool`.

### 3. 🕸️ Search-Oriented Lightweight Ontology & OGDA Data Caveats (`doc_ontology_tool`)
- **2nd Augmentation**: Automatically generates `has_metric`, `derived_from`, `caused_by`, `same_source_doc`, and 3-way conflict `supersedes` edges driven primarily by `exp` (**77 nodes · 457 edges · 12 `supersedes`** on the NeoVolt benchmark). Incomplete Golden Sets (even question-only entries) are safely ingested as optional `golden_hint` weights.
- **OGDA Data Caveat / Pitfall Notes** *(inspired by [OGDA, arXiv:2611.12114](https://arxiv.org/abs/2611.12114))*: Automatically tags excluded loser nodes (`⚠️ [Pitfall]`) and authoritative winner nodes (`ℹ️ [Verified]`) in `payload["caveat"]` and compiles `superseded_source_docs` so downstream tools never re-read discredited drafts.
- **Batch Tool Registry (6 Tools)**: Registers `OntologyExpandTool`, `APathFactTool`, `BPathRagTool`, `TabularQueryTool`, `CrossCheckTool`, and `FileInspectTool` directly at ingest time.

### 4. 🤖 Dynamic Multi-Hop Workflow & Multi-Entity Deterministic Math (`doc_insight_agent`)
- `DynamicWorkflowPlanner` evaluates intermediate Hop 1 metrics (e.g., revenue rising +5.2% while operating profit drops -17.1%) and dynamically schedules Re-Hops across narrative chunks and large tables.
- `TabularQueryTool` supports both single-entity filtering and simultaneous **multi-entity comparison** (`breakdown_by_filter`) across 120 production rows.
- All arithmetic (`qoq_pct`, `ratio`, `mean`, `diff`) runs deterministically inside Python's `derive.OPS` registry — **zero LLM arithmetic** (`T3` invariant).

### 5. 🔍 Ontology-Grounded Hybrid File Inspection (`FileInspectTool`)
- During batch ingest, read-only normalized markdown mirrors (`<out_dir>/normalized_docs/<source_doc>.md`) preserve `[loc]` markers, line numbers, and contractual footnotes without dumping >50-row tables.
- **`grounded_read` (Tier 2 Primary)**: Reads **only** ontology-verified non-superseded documents to recover chunking-lost footnotes/clauses (e.g., `UL9540A` June 15 deferral & penalty-waiver clause).
- **`fallback_grep` (Tier 2 Long-Tail)**: When unmodeled proper nouns (e.g., `KomatsuTech` equipment delivery date or unindexed addendum specs) miss A/B indexes, scans remaining normalized mirrors while automatically excluding `Data Caveat` pitfall drafts — enforced by strict path-traversal and symlink-escape sandboxing (`_safe_resolve`).

---

## 🏗️ Repository Layout

```text
ATONRAG/
├── apps/siga_chat/              # FastAPI backend + SSE ontology/multi-hop trace UI
├── docs/
│   ├── en/index.html                      # English Interactive Demo (GitHub Pages /en/)
│   ├── index.html                         # Korean Interactive Demo (GitHub Pages /)
│   ├── data/neovolt_runtime_bundle.*      # Exported real NeoVolt batch artifacts
│   ├── siga_rag_v2_upgrade_plan.md        # Detailed Upgrade Plan (v2 -> v2.1, Korean)
│   └── siga_rag_architecture_spec.md      # Core Architecture Spec (v1 + v2.1, Korean)
├── eval/
│   ├── batch_ingest.py                    # v1 & v2 Dual-Track + Ontology + normalized_docs CLI
│   ├── export_pages_bundle.py             # Static GitHub Pages runtime bundle exporter
│   └── fixtures/neovolt/                  # 9 fragmented NeoVolt files (with footnotes, 120-row DB)
├── packages/                              # Zero-Core-Pollution core packages
│   ├── doc_insight_agent/                 # v1 6-stage engine + v2/v2.1 `agentic/` orchestrator
│   ├── doc_ontology_tool/                 # OntologyStore, Data-Caveat builder, keyword expander
│   ├── doc_normalize_tool/                # Format-agnostic parsers & `dual_track.py`
│   ├── doc_index_tool/                    # SQLite BM25 + LocalHash/API vector hybrid search
│   ├── doc_read_tool/                     # Byte-offset context viewer & token budget manager
│   ├── parse_harness/                     # Split-merge parser harness for large PDFs
│   └── shared_doc_kit/                    # Path safety & hashing utilities
├── playbooks/
│   ├── neovolt.md & neovolt.pipeline.yaml # NeoVolt v2/v2.1 domain config
│   └── demo_corp.md & demo_corp.pipeline.yaml # DemoCorp v1 reference tenant
├── tests/                                 # Full 122-test suite (v1 105 + v2/v2.1 17)
├── README.md                              # English README
├── README.ko.md                           # Korean README
├── pyproject.toml
└── uv.lock
```

---

## 🚀 Quick Start

### 🤖 Option A: Agentic Install (Antigravity · Claude Code · Cursor · Codex)

Paste the prompt below into your AI coding agent to clone, set up dependencies, generate the synthetic NeoVolt corpus, verify all 122 tests, run the batch ingest pipeline, and boot the local web UI automatically:

```text
Clone https://github.com/gamma9899/ATONRAG.git and set up ATON-RAG locally:
1. Run `uv sync` and `cp .env.example .env`
2. Generate the 9-file synthetic NeoVolt corpus via `uv run python eval/fixtures/neovolt/generate_neovolt_fixtures.py`
3. Verify the installation with `uv run python -m pytest tests/ -v` (confirm `122 passed`)
4. Run the Dual-Track + Ontology + Data Caveats v2 batch ingest:
   `uv run python eval/batch_ingest.py --agent-id neovolt --mode v2 --manifest eval/fixtures/neovolt/neovolt_manifest.json --golden-set eval/fixtures/neovolt/neovolt_golden_set.json --pipeline playbooks/neovolt.pipeline.yaml`
5. Start the FastAPI + SSE server (`uv run uvicorn apps.siga_chat.backend.server:app --host 0.0.0.0 --port 8000`) and report how to access `http://localhost:8000` (with optional `.env` LLM key setup).
```

### 💻 Option B: Manual CLI Install

#### 1. Install Dependencies

```bash
git clone https://github.com/gamma9899/ATONRAG.git
cd ATONRAG
uv sync
cp .env.example .env
```

> **Optional CPU-Fast OCR / Layout Parsers**: Default `uv sync` stays ultra-lightweight using stdlib Office XML + `pypdf` (`parse_harness`).
> - **Lightweight CPU Scanned-PDF OCR (~100MB ONNX, Apache 2.0/MIT)**: `uv sync --extra ocr-lite` (`pdfplumber` + `rapidocr-onnxruntime` + `pypdfium2`) — triggers RapidOCR only on scanned pages without text layers.
> - **Full Layout + OCR (PyTorch)**: `uv sync --extra docling` — `parse_harness/parse_client.py` auto-detects `docling` → `ocr-lite` → `pypdf`.

#### 2. Generate Synthetic Corpus & Run All 122 Tests

```bash
# Generate all 9 fragmented NeoVolt fixtures + incomplete golden set
uv run python eval/fixtures/neovolt/generate_neovolt_fixtures.py

# Run full deterministic test suite (including Zero-Core-Pollution & hybrid FileInspectTool tests)
uv run python -m pytest tests/ -v
```

```text
======================= 122 passed =======================
```

#### 3. Run Dual-Track + Ontology Batch Ingest CLI

```bash
uv run python eval/batch_ingest.py \
  --agent-id neovolt \
  --mode v2 \
  --manifest eval/fixtures/neovolt/neovolt_manifest.json \
  --golden-set eval/fixtures/neovolt/neovolt_golden_set.json \
  --pipeline playbooks/neovolt.pipeline.yaml
```

#### 4. Launch Local FastAPI + SSE Web App

```bash
uv run uvicorn apps.siga_chat.backend.server:app --host 0.0.0.0 --port 8000 --reload
```

Open `http://localhost:8000`, switch to **NeoVolt (v2)**, and inspect live keyword expansion, ontology subgraphs, `Data Caveat` exclusions, `FileInspectTool` excerpts, and quality scorecards.

---

## 📖 Documentation

- [ATON-RAG v2 → v2.1 Upgrade Plan (Korean)](docs/siga_rag_v2_upgrade_plan.md)
- [Core Architecture & Data Pipeline Specification (Korean)](docs/siga_rag_architecture_spec.md)
