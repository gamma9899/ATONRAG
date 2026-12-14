# ATON-RAG (Agentic Tool-Orchestrated Ontology Network RAG)

> **형식 무관 Dual-Track 데이터 소화 + `exp` 기반 검색 중심 경량 온톨로지 + Batch Tool Registry 기반 동적 멀티홉 에이전틱 RAG 프레임워크**  
> *Zero-Core-Pollution 설계 원칙, A↔B 교차 환각 검증, 결정론적 Python 연산(`derive.OPS`) 기반 정밀 추론 엔진*

🌐 **Live Interactive Portfolio Demo**: [https://gamma9899.github.io/ATONRAG/](https://gamma9899.github.io/ATONRAG/)  
📦 **GitHub Repository**: [https://github.com/gamma9899/ATONRAG](https://github.com/gamma9899/ATONRAG)

---

## 📌 개요 (Overview)

**ATON-RAG**는 현업에서 발생하는 부서별 문서 파편화·양식 불일치·최신성 충돌(보고서 내 확정치 vs 미갱신 임시 엑셀 잠정치)·불완전한 골든셋 문제를 해결하기 위해 설계된 **오픈소스 엔터프라이즈급 Agentic RAG 프레임워크**입니다.

실무 아키텍처 핵심 개념을 **Clean-room** 방식으로 처음부터 재설계하고, 100% 가상 기업 데이터(**`네오볼트 / NeoVolt`** 및 **`DemoCorp`**)로 모든 파이프라인을 검증했습니다.

### 🔄 배치 소화 & Tool Registry 자동 등록 파이프라인

```mermaid
flowchart LR
    SRC["원천 데이터 Pool\n보고서(pptx, docx, pdf)\n테이블(xlsx, csv, RDB)"] --> ROUTE["(1) 형식 무관 추출 및 분류"]
    ROUTE -->|"정형 요소 (표, 수치, 스키마)"| A["(2A) A 경로: JSON + exp\n(대용량 >50행은 table_meta)"]
    ROUTE -->|"비정형 요소 (배경, 원인 서술)"| B["(2B) B 경로: Vector RAG\n(BM25 + 벡터 + source_doc 링크)"]
    A --> ONT["(3) 2차 가공: 경량 온톨로지\nexp 주도 관계 · supersedes · 불완전 골든셋 보강"]
    B --> ONT
    A --> TREG["Batch Tool Registry\n소스·테이블별 전용 Tool Card 자동 등록"]
    B --> TREG
```

### 🧠 실시간 질의 처리 (파생어 전개 + 동적 멀티홉 워크플로우)

```mermaid
flowchart LR
    Q["사용자 복합 질의"] --> EXP["키워드 추출 & 파생어 전개\n(OntologyExpandTool)"]
    EXP --> H1["Hop 1: 지표 수집\n(APathFactTool: 확정치 선별 · 잠정치 배제)"]
    H1 -->|"지표 괴리 & 원인 질의 감지 -> 동적 Re-Hop"| H2["Hop 2: 원인 & 테이블 드릴다운\n(BPathRagTool + TabularQueryTool)"]
    H2 --> CC["Cross-Check & Derive Node\n(A↔B 수치 대조 + derive.OPS 무LLM 연산)"]
    CC --> ANS["최종 통합 답변 반환\n(비교표 + 원인 요약 + 출처 + 배제 감사)"]
```

---

## 💡 핵심 기술 특징 (Key Features)

### 1. 🛡️ Zero-Core-Pollution (코어 무결성 아키텍처)
- `packages/` 하위의 모든 코어 엔진에는 특정 기업명·공장명·고유 수치가 단 한 줄도 하드코딩되지 않습니다.
- 도메인 용어집·파생어 계층·인과 힌트·골든셋은 오직 `playbooks/` 및 `eval/fixtures/`에서 주입됩니다. (`tests/test_v2_invariants.py`로 자동 검증)

### 2. 🔀 형식 무관 Dual-Track 1차 가공 & `exp` 메타데이터 (`doc_normalize_tool`)
- 확장자(`pptx` vs `xlsx`)로 구분하지 않고 모든 문서에서 정형 표/문장 내 수치는 **A 경로(JSON + `exp`)**, 서술 문단은 **B 경로(RAG 청크)**로 분리 추출하되 `source_doc`로 상호 연결합니다.
- 각 A 경로 항목마다 LLM 또는 결정론적 생성기가 **대상·시점·확정/잠정 여부·비교 맥락을 담은 1줄 설명(`exp`)**을 부여해 데이터 간 충돌을 방지합니다.
- 50행 초과 대용량 테이블(`csv`/`sqlite`/`parquet`)은 `APathTableMeta`(`table_meta`)로 요약 등록 후 런타임에 `TabularQueryTool`이 Read-Only로 안전 조회합니다.

### 3. 🕸️ 검색 중심 경량 온톨로지 & Batch Tool Registry (`doc_ontology_tool`)
- **2차 가공**: `exp` 문장을 주 축으로 `concept` ↔ `a_fact` ↔ `a_table` ↔ `b_chunk` 간 `has_metric`, `derived_from`, `caused_by`, `same_source_doc`, `supersedes` 엣지를 자동 구축합니다. 질문만 있거나 경로가 비어 있는 **불완전 골든셋**도 에러 없이 보조 힌트(`golden_hint`)로 수용합니다.
- **Tool Registry 연계**: 배치 소화 시 적재된 데이터 소스·테이블 유형에 맞춰 접근 도구(`OntologyExpandTool`, `APathFactTool`, `BPathRagTool`, `TabularQueryTool`, `CrossCheckTool`)를 자동 등록해 런타임 플래너가 검색·조립합니다.
- **파생어 전개**: 사용자가 상위 추상어(*"재무성과"*, *"수익성"*)로 질문해도 하위 세목 키워드(*"매출액"*, *"영업이익"*, *"리튬 단가"*, *"울산2공장 수율"*)로 펼쳐 온톨로지 네트워크 전체를 동시 탐색하고, `supersedes` 엣지로 잠정 데이터를 자동 배제합니다.

### 4. 🤖 동적 멀티홉 에이전틱 워크플로우 & 결정론적 연산 (`doc_insight_agent`)
- `DynamicWorkflowPlanner`가 질의 의도와 Hop 1 중간 결과에 따라 **Hop 2(원인 RAG 심층 탐색 + 대용량 테이블 드릴다운)**를 동적으로 추가합니다.
- 증감률(`qoq_pct`), 비율(`ratio`), 평균(`mean`) 등 모든 수치 계산은 LLM이 아닌 `derive.OPS` Python 레지스트리가 결정론적으로 수행합니다 (`T3` 불변식 보장).
- 기존 v1 6단계 고정 파이프라인(`demo_corp`)과 v2 온톨로지+에이전틱 파이프라인(`neovolt`)이 공존합니다.

---

## 🏗️ 디렉토리 구조 (Repository Layout)

```text
sigar/
├── apps/siga_chat/              # FastAPI 백엔드 + ATON-RAG 온톨로지/멀티홉 SSE 시각화 웹 UI
├── docs/
│   ├── aton_rag_portfolio_slides.pptx     # Google Slides 편집·발표용 네이티브 16:9 슬라이드 (9장)
│   ├── aton_rag_portfolio_slides.md       # Mermaid 벡터 다이어그램 기반 포트폴리오 슬라이드 명세
│   ├── siga_rag_v2_upgrade_plan.md        # 아키텍처 업그레이드 상세 설계 플랜
│   └── siga_rag_architecture_spec.md      # 코어 엔지니어링 상세 명세서
├── eval/
│   ├── batch_ingest.py                    # v1(--mode v1) & v2 Dual-Track+Ontology(--mode v2) CLI
│   └── fixtures/neovolt/                  # NeoVolt 가상 코퍼스 (pptx, xlsx, pdf, docx, csv, sqlite, 불완전 골든셋)
├── packages/                              # Zero-Core-Pollution 코어 패키지
│   ├── doc_insight_agent/                 # v1 6단계 엔진 + v2 `agentic/` 동적 멀티홉 오케스트레이터
│   ├── doc_ontology_tool/                 # 검색 중심 경량 온톨로지 그래프 저장소·빌더·파생어 전개기
│   ├── doc_normalize_tool/                # 형식 무관 파싱(pptx/docx/xlsx/pdf/sqlite) & `dual_track.py`
│   ├── doc_index_tool/                    # SQLite BM25 + LocalHash 벡터 하이브리드 검색 엔진
│   ├── doc_read_tool/                     # 바이트 오프셋 컨텍스트 뷰어 & 토큰 예산 관리기
│   ├── parse_harness/                     # 대용량 PDF 분할 파싱(Split Parser) 하네스
│   └── shared_doc_kit/                    # 공통 해시/경로 유틸리티
├── playbooks/
│   ├── neovolt.md & neovolt.pipeline.yaml # NeoVolt v2 도메인 플레이북 & 파생어/인과 시드
│   └── demo_corp.md & demo_corp.pipeline.yaml # DemoCorp v1 레퍼런스 테넌트
├── tests/                                 # 117개 전체 테스트 슈트 (v1 105개 + v2 12개)
├── pyproject.toml
└── uv.lock
```

---

## 🚀 빠른 시작 (Quick Start)

### 1. 환경 구축 및 의존성 설치

```bash
git clone https://github.com/gamma9899/ATONRAG.git
cd ATONRAG
uv sync
cp .env.example .env
```

### 2. 가상 코퍼스 생성 및 전체 테스트 실행 (117개 테스트 100% 통과)

```bash
# NeoVolt 가상 코퍼스(pptx, xlsx, pdf, docx, 120행 csv, sqlite RDB, 불완전 골든셋) 생성
uv run python eval/fixtures/neovolt/generate_neovolt_fixtures.py

# 전체 단위 · 통합 · 불변식 테스트 검증 (오프라인 결정론적 모드 포함)
uv run python -m pytest tests/ -v
```

```text
======================= 117 passed =======================
```

### 3. Dual-Track + 온톨로지 배치 소화 CLI 실행

```bash
uv run python eval/batch_ingest.py \
  --agent-id neovolt \
  --mode v2 \
  --manifest eval/fixtures/neovolt/neovolt_manifest.json \
  --golden-set eval/fixtures/neovolt/neovolt_golden_set.json \
  --pipeline playbooks/neovolt.pipeline.yaml
```

### 4. 대화형 웹 앱 실행 (온톨로지 네트워크 & 멀티홉 실시간 추적)

```bash
uv run uvicorn apps.siga_chat.backend.server:app --host 0.0.0.0 --port 8000 --reload
```

브라우저에서 `http://localhost:8000` 접속 후 **NeoVolt (v2)** 에이전트를 선택해 복합 질의를 입력하면 우측 패널에서 **파생어 전개 · 온톨로지 네트워크 · 배제된 잠정치 · 멀티홉 타임라인 · 스코어카드**를 실시간으로 확인할 수 있습니다.

---

## 📖 상세 문서 (Documentation)

- [Google Slides 업로드용 발표 자료 (docs/aton_rag_portfolio_slides.pptx)](docs/aton_rag_portfolio_slides.pptx)
- [Mermaid 포트폴리오 발표 슬라이드 명세 (docs/aton_rag_portfolio_slides.md)](docs/aton_rag_portfolio_slides.md)
- [ATON-RAG 업그레이드 개발 플랜 (docs/siga_rag_v2_upgrade_plan.md)](docs/siga_rag_v2_upgrade_plan.md)
- [코어 아키텍처 상세 명세 (docs/siga_rag_architecture_spec.md)](docs/siga_rag_architecture_spec.md)
