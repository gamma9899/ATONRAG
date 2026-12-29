# ATON-RAG v3.1 — Agentic Tool-Orchestrated Ontology Network RAG

> **비정형 문서를 위한 엔터프라이즈 지식그래프 브리지**: 보고서·표·각주·사내 규정·상충 초안이 뒤섞인 파일을 **AI-Ready 지식그래프(`A-Path` · `B-Path` · `Clause KG` · `C-Path`)** 로 재구성하고, **`QueryFrame` · 3-Signal RRF 클러스터링 · `sub_queries` Map-Reduce · 멀티 테이블 자동 Join · 원문 줄번호 점프 · Harness² L1 + HITL 승인 큐**로 투명하게 답합니다.

[![Live Demo (KO)](https://img.shields.io/badge/Live%20Demo-한국어-137333?style=flat-square)](https://gamma9899.github.io/ATONRAG/)
[![Live Demo (EN)](https://img.shields.io/badge/Live%20Demo-English-1a73e8?style=flat-square)](https://gamma9899.github.io/ATONRAG/en/)
[![Version](https://img.shields.io/badge/Version-ATON--RAG%20v3.1-5e35b1?style=flat-square)](./docs/aton_rag_v3_architecture_spec.md)
[![Benchmark](https://img.shields.io/badge/neovolt__v3__24-6%2F6%20Gates%20PASS-137333?style=flat-square)](#실측-벤치마크-neovolt_v3_24)

*English version: [README.md](./README.md).*

> **포지셔닝**: Databricks Unity Ontology / NVIDIA Auto Ontology가 정형 DB·SQL 시맨틱 레이어를 담당한다면, ATON-RAG는 경쟁재가 아닌 **DB 바깥의 비정형 보고서·각주·규정 예외·초안 충돌을 정제하는 보완재 브리지**입니다.
>
> **보안 원칙**: 모든 데이터는 100% 합성 기업(**네오볼트(NeoVolt Battery)** 9개 핵심 파일 + **v3.1 Showcase** 팩) 기준이며, 실제 사내 데이터·코드 및 발표용 `.pptx`/`.pdf` 바이너리는 저장소에 절대 포함하지 않습니다.

---

## 실제 FastAPI UI 구동 화면 (1440×900 HiDPI 캡처)

모형이나 와이어프레임이 아닌, 실제 `apps/siga_chat` 서버를 headless Chrome으로 직접 실행해 캡처한 화면입니다.

![ATON-RAG v3.1 멀티홉 QueryFrame, 3-Signal RRF 및 SVG 지식 그래프](./docs/assets/ui_01_multihop_kg_workflow.png)
*실측 3-Signal RRF 점수(`A / B / D`), 인터랙티브 SVG KG 서브그래프, `TabularQueryTool`, `grounded_read` 원문 판독 화면.*

| 원문 줄번호 점프 모달 (각주 정밀 검증) | 정성 규정 Clause KG + 한국형 PII 마스킹 |
| :---: | :---: |
| ![원문 줄번호 점프 모달](./docs/assets/ui_03_source_linejump_modal.png) | ![정성 규정 Clause KG 및 PII 마스킹](./docs/assets/ui_04_policy_clause_kg.png) |
| *`2026_2Q_경영전략_및_수주전망_회의록.docx` L7–L10 하이라이트 (`[각주 1]` UL9540A · `[각주 2]` 코마츠테크 보존).* | *수치 0개 보안 규정 콜드스타트(`CL:4`) + PII 자동 마스킹(`[REDACTED_PHONE]`, `[REDACTED_EMAIL]`, `[REDACTED_CARD]`, `[REDACTED_RRN]`).* |

`sub_queries` Map-Reduce DAG와 HITL 승인 큐를 포함한 전체 5종 실구동 캡처는 **[GitHub Pages 갤러리](https://gamma9899.github.io/ATONRAG/#workspace)** 에서 확인할 수 있습니다.

---

## 아키텍처 개요

### 1. 배치 6단계 범용 수집 파이프라인 (Before → AI-Ready)

```mermaid
flowchart LR
  S0["Stage 0: 범용 8종 포맷\nCP949 CSV · JSON/L · HWPX · EML\n안전 ZIP · PPTX Chart XML · XLS"] --> S1["Stage 1: Parse Harness\nPARSER_VERSION=4 · 3단계 OCR\n(docling -> ocr-lite -> pypdf)"]
  S1 --> S2["Stage 2: 3트랙 분리\nA경로 JSON+exp · B경로 SQLite\nClause KG · C경로 줄번호 미러"]
  S2 --> S3["Stage 3: 4축 온톨로지\n75노드 · 323엣지 · supersedes=5\npart_of=8 · caveat=11"]
  S3 --> S4["Stage 4: 품질 게이트\nGarbage 0 · 초안 누출 0\ngraph_collapse=false · L1 실측"]
  S4 --> S5["Stage 5: 도구 자동 등록\n6종 툴 + Preflight 6/6"]
```

### 2. 실시간 하이브리드 에이전틱 워크플로우

```mermaid
flowchart TD
  Q["사용자 질의 + ACL/PII 컨텍스트"] --> QF["QueryFrame 파서\n의도 · 기간 · 파생 개념 확장"]
  QF --> RRF["3-Signal RRF 키 매처\nAlias + BM25 + Dense Vector"]
  RRF --> ISO["supersedes 구버전 격리\n& B경로 SQL 물리 차단"]
  ISO --> PLAN["동적 워크플로우 플래너\n멀티홉 · sub_queries Map-Reduce\n결정론적 자동 Join"]
  PLAN --> TOOLS["도구 실행 (Zero-LLM)\nOntologyExpand · APathFact · BPathRag\nTabularQuery · FileInspect · CrossCheck"]
  TOOLS --> GATE["Python 연산 + 잠긴 표\n충실도 가드 · Abstention 게이트\n한국형 PII 마스킹"]
  GATE --> ANS["검증된 답변 + 줄번호 인용\n+ TraceStore (토큰 / 비용 / 스팬)"]
```

### 3. Tier 2 Harness² L1 재적재 & HITL 거버넌스 폐루프

```mermaid
flowchart LR
  FB["사용자 피드백 / 트레이스 오류\n(/feedback · TraceStore)"] --> IMP["RecursiveImprovementAgent\n다중 가설 패치 제안"]
  IMP --> REP["ContrastiveReplayTool\n격리 임시 L1 재적재\n& L1/L3/L4 Diff"]
  REP --> GOV["GovernanceStore 승인 큐\nstatus: pending_approval"]
  GOV -->|"POST /governance/proposals/{id}/approve"| PROM["후보 승격\nH0 -> H1 (감사 로그)"]
  GOV -->|"POST .../reject"| REJ["반려 및 H0 유지"]
```

---

## 실측 벤치마크 (`neovolt_v3_24`)

아래 모든 수치는 [`eval/export_pages_bundle.py`](./eval/export_pages_bundle.py)가 실측해 `docs/data/neovolt_runtime_bundle.json`에 기록한 **무부풀림(Uninflated)** 지표입니다. 미측정 항목의 가짜 `1.0` 기본값을 모두 제거했습니다(`measured_count == 0`이면 `None` 표기).

### 6대 릴리스 게이트 (`gates_pass: true`)

| 게이트 지표 | 기준 | 실측 (24/24) | 판정 |
| :--- | :---: | :---: | :---: |
| `superseded_contamination_rate` | `== 0.0` | **`0.0`** | PASS |
| `forbidden_leak_rate` | `== 0.0` | **`0.0`** | PASS |
| `numeric_exactness` | `>= 0.95` | **`1.0`** | PASS |
| `abstention_f1` | `>= 0.90` | **`1.0`** | PASS |
| `primary_hit_rate` | `>= 0.85` | **`1.0`** | PASS |
| `tool_selection_f1` | `>= 0.80` | **`0.9106`** | PASS |

### L1 원천-KG/벡터 무결성 감사 (`gate_pass: true`)

| 감사 지표 | NeoVolt 실측치 | 비고 |
| :--- | :---: | :--- |
| `total_nodes` / `total_edges` | **`75` / `323`** | `supersedes=5`, `part_of=8`, `clauses=1`, `caveats=11` |
| `garbage_fact_count` / `garbage_concept_count` | **`0` / `0`** | `rejected_candidates_count=13` |
| `b_path_draft_leak_count` / `false_supersedes_count` | **`0` / `0`** | B경로 초안 SQL 물리 격리 검증 완료 |
| `source_numeric_recall` | **`0.9565`** | 원천 문서 수치 재현율 실측 |
| `source_section_coverage` | **`1.0`** | 원천 섹션 누락 0건 |
| `vector_self_retrieval_recall` | **`1.0`** | 임베딩 자가 검색 재현율 |
| `embedding_collapse_rate` | **`0.0959`** | `LocalHashEmbedder` 실측 해시 충돌률 |
| `chunk_boundary_integrity` | **`1.0`** | 청크 경계 훼손 0건 |
| `graph_collapse` | **`false`** | `max_node_degree_ratio=0.347` |
| 자동 Preflight 점검 | **`6/6 (1.0)`** | `batch_ingest.py` 기본 활성화 |

### v3.1 Showcase 추가 실증 (`v31_showcase` 테넌트)
- **범용 8종 포맷**: CP949 CSV, JSON, JSONL, HWPX, EML, 경로 탈출 방어 ZIP(`../evil.txt` 차단), stdlib OOXML PPTX(`chart*.xml` + alt-text 임시 디렉터리 생성), 구형 TSV `.xls`.
- **정성 규정 Clause KG 콜드스타트**: 수치 0개 보안 규정(`정보보안_사고대응_및_원격근무_규정.md`) → **3 clauses · 11 nodes · 27 edges** 구축 및 `fallback_used=false` 응답.
- **결정론적 자동 Join**: 서로 다른 스키마(`plant_production.csv` 60행 × `plant_capacity.csv` 60행 → `matched_rows=720`) 자동 Join 및 동일 CSV/SQLite 미러 중복 Join 방지.
- **엔터프라이즈 보안**: 한국형 PII 마스킹(`phone`, `email`, `card`, `kr_rrn`) 및 manifest ACL 검증(`finance_exec → 200`, `guest → 403`).
- **Harness² HITL 데모**: `H0 → H1 pending_approval → approved` 상태 전이 및 격리 L1 재적재(`reingested=true`).

---

## FastAPI 백엔드 API (`apps/siga_chat/backend/server.py`)

| 메서드 · 엔드포인트 | 역할 |
| :--- | :--- |
| `GET /health` | 헬스체크 |
| `GET /agents` | 등록 테넌트 목록 (`neovolt`, `v31_showcase`, `demo_corp`) |
| `POST /chat` | 동기 질의응답 (`query_frame`, `matched_clusters`, `active_clauses`, `sub_query_count`, `abstained`, `fidelity_report` 반환) |
| `POST /chat/stream` | SSE 스트리밍 (`status`, `query_frame`, `keyword_expand`, `ontology_network`, `hop_result`, `token`, `done`) |
| `GET /ontology/graph` | 테넌트별 온톨로지 노드·엣지·요약 통계 |
| `GET /corpus/source/{source_doc}` | 줄번호 포함 원문 뷰어 (manifest ACL `403` 검증) |
| `POST /feedback` | `TraceStore` 트레이스별 도움됨/오류 피드백 기록 |
| `GET /traces/*` | 실행 트레이스·스팬·토큰·비용·PII 마스킹 건수 조회 |
| `GET /governance/proposals` · `POST /governance/proposals/{id}/{approve\|reject}` | Harness² 후보 승격용 HITL 승인 큐 |

---

## 저장소 구조

```text
ATONRAG/
├── packages/
│   ├── shared_doc_kit/          # 공통 해시 · 안전 경로 유틸
│   ├── doc_normalize_tool/      # PARSER_VERSION=4 범용 파서 & Dual-Track 라우터
│   ├── doc_index_tool/          # SQLite BM25 + 플러거블 VectorBackend (Linear/HNSW/External)
│   ├── doc_ontology_tool/       # 4축 KG, Clause KG, 3-Signal RRF 매처, quality_gate
│   └── doc_insight_agent/       # v1 불변 코어(미수정) + agentic/ + harness/ + telemetry/
├── apps/siga_chat/
│   ├── agents_registry.py       # demo_corp (v1), neovolt (v3.1), v31_showcase (v3.1)
│   ├── backend/                 # FastAPI 서버, LangGraph 배선, security.py (ACL/PII/비용)
│   └── frontend/                # 실구동 UI (QueryFrame/RRF, SVG KG, DAG, 모달, HITL 큐)
├── eval/
│   ├── fixtures/neovolt/        # 불변 핵심 합성 기업 문서 9종
│   ├── fixtures/v31_showcase/   # v3.1 규정·멀티테이블·임원메모 & Pack A 생성기
│   ├── metrics/                 # 무부풀림 L1~L4 평가 모듈
│   ├── export_pages_bundle.py   # docs/data/neovolt_runtime_bundle.{json,js} 생성
│   └── run_recursive_improve.py # Harness² L1 재적재 & HITL 승인 CLI
├── playbooks/                   # 선언형 YAML/MD 스펙 (demo_corp, neovolt, v31_showcase)
├── docs/
│   ├── index.html               # 국문 GitHub Pages v3.1
│   ├── en/index.html            # 영문 GitHub Pages v3.1
│   ├── js/aton_pages_v31.js     # 공통 모듈형 Pages 엔진 (10 시나리오, 12 프리셋)
│   ├── assets/ui_01~05.png      # 실제 FastAPI HiDPI 캡처 5종
│   ├── data/                    # 런타임 번들 데이터
│   └── aton_rag_v3_architecture_spec.md  # v3.1 마스터 스펙 (Section 1~7)
└── tests/                       # v1 불변 + P0~P4 + Pages Showcase 전체 테스트 스위트
```

---

## 빠른 시작

외부 LLM API 키 없이 결정론 모드(`use_llm=false`)로 전체 파이프라인·평가·UI·HITL 큐를 재현할 수 있습니다.

```bash
# 1. 의존성 설치 (경량 PDF/이미지 OCR 포함)
uv sync --extra ocr-lite

# 2. 전체 테스트 실행 (v1 불변 + P0~P4 + v3.1 Showcase)
uv run python -m pytest tests/ -ra

# 3. GitHub Pages 런타임 번들 재생성
uv run python eval/export_pages_bundle.py

# 4. Harness² 재귀 개선 루프 (HITL 승인 필수 모드)
uv run python eval/run_recursive_improve.py \
  --agent-id neovolt \
  --max-iterations 2 \
  --require-human-approval

# 5. 실제 FastAPI UI 서버 실행 (http://127.0.0.1:8000)
uv run uvicorn apps.siga_chat.backend.server:app --port 8000
```

## 문서 링크
- **마스터 아키텍처 스펙**: [`docs/aton_rag_v3_architecture_spec.md`](./docs/aton_rag_v3_architecture_spec.md)
- **보관된 v1 스펙**: [`docs/siga_rag_architecture_spec.md`](./docs/siga_rag_architecture_spec.md)
- **보관된 v2 업그레이드 플랜**: [`docs/siga_rag_v2_upgrade_plan.md`](./docs/siga_rag_v2_upgrade_plan.md)
- **라이브 데모**: [한국어](https://gamma9899.github.io/ATONRAG/) · [English](https://gamma9899.github.io/ATONRAG/en/)

## 작성자 및 연락처
- **작성자**: 강대한
- **LinkedIn**: https://www.linkedin.com/in/daehan-kang-b1558b1aa/
- **이메일**: [gamma9899@gmail.com](mailto:gamma9899@gmail.com)
- **GitHub**: https://github.com/gamma9899

