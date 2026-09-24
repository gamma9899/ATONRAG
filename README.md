# SIGA-RAG (Schema-Guided Multi-Pass Agentic RAG)

> **도메인 복합 질의 대응 및 원천 데이터 하이브리드 소화를 위한 차세대 Agentic RAG 시스템**  
> *Zero-Core-Pollution 설계 원칙, 5단계 자율 에이전트 루프, 결정론적 연산(Derive) 기반 정밀 추론 엔진*

---

## 📌 개요 (Overview)

**SIGA-RAG**는 단발성 검색에 의존하는 기존 RAG(Naive RAG)의 구조적 한계(환각, 복합 테이블/수치 유실, 다중 문서 교차 검증 불가)를 해결하기 위해 설계된 **오픈소스 엔터프라이즈급 Agentic RAG 프레임워크**입니다.

사용자의 복합 질의를 처리하는 **5단계 자율 순환 에이전트(Query Workflow)**와 비정형 원천 문서를 정밀하게 정규화·색인하는 **원천 데이터 소화 파이프라인(Ingestion Pipeline)**으로 구성되어 있습니다.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        SIGA-RAG Architecture                           │
│                                                                        │
│  [사용자 질의]                                                         │
│       │                                                                │
│       ▼                                                                │
│  [1. Prepare] ──> [2. Plan] ──> [3. Extract] ──> [4. Derive]           │
│                         ▲             │           (결정론적 Python연산) │
│                         │             ▼                 │              │
│                         └── [동적 재계획(Replan)]       ▼              │
│                                                   [5. Synthesize]      │
│                                                         │              │
│                                                         ▼              │
│                                                   [최종 답변 반환]     │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 💡 핵심 차별점 및 기술적 특징 (Key Features)

### 1. 🛡️ Zero-Core-Pollution (코어 무결성 아키텍처)
- 코어 엔진(`packages/`)에는 특정 기업명, 규정, 고유 도메인 수치가 단 한 줄도 하드코딩되지 않습니다.
- 테넌트/도메인 지식은 오직 `playbooks/`와 외부 주입 스키마를 통해 격리·로드되므로, 어떠한 비즈니스 도메인(금융, 의료, 법률, 기술 표준)에도 즉시 확장 가능합니다.

### 2. 🔄 5-Stage Agentic Reasoning Loop (5단계 자율 순환 추론)
- **Prepare**: 질의 적격성 판정 및 필수 파라미터 누락 시 역질의(Missing Parameters) 생성
- **Plan**: 다중 패스 탐색 전략 수립 및 어휘 사전(Lexicon Tree) 기반 탐색 플랜 구축
- **Extract**: 바이트 오프셋 뷰어와 토큰 예산 관리기를 통한 정밀 팩트 수집
- **Derive**: LLM의 연산 환각을 원천 차단하기 위해 수치 계산 및 데이터 정렬을 **순수 Python 결정론적 연산**으로 실행
- **Synthesize**: 수집된 팩트와 계산 결과를 종합하여 신뢰할 수 있는 최종 답변 생성 (데이터 불충분 시 자동 Replan)

### 3. 📄 Advanced Document Ingestion (분할 파싱 & 그리드 정규화)
- **Docling Split Parse**: 대용량 PDF를 자동 분할(Split)하여 병렬 파싱 후 토큰 중첩(Overlap)을 유지하며 무결성 재조합
- **Grid Normalization**: 복잡하게 병합된 표와 셀 경계를 복원하여 텍스트 유실 없는 정형 그리드 데이터로 정규화
- **Inverted Lexicon Tree**: 도메인 용어집 가중치 기반 역색인 인덱싱 지원

### 4. 🧪 철저한 TDD 및 100% 테스트 검증
- **105/105 Unit & Integration Tests 통과**
- Pytest 기반 단위/통합/시나리오 테스트 슈트 완비

---

## 🏗️ 시스템 아키텍처 및 디렉토리 구조 (Repository Layout)

```
sigar/
├── apps/
│   └── siga_chat/               # 데모 챗 애플리케이션 (FastAPI 백엔드 + 반응형 웹 UI)
├── docs/
│   ├── siga_rag_architecture_spec.md    # 아키텍처 엔지니어링 상세 명세서
│   └── siga_rag_presentation_slides.md  # 포트폴리오/발표용 슬라이드 명세
├── eval/
│   ├── batch_ingest.py          # 원천 데이터 일괄 소화(Batch Ingestion) CLI
│   ├── corpus/                  # 도메인 문서 저장소 (PDF, TXT, CSV 등)
│   └── fixtures/                # 테스트 및 데모용 합성 픽스처
├── packages/                    # 핵심 코어 패키지 (Zero-Core-Pollution 격리)
│   ├── doc_insight_agent/       # 5단계 에이전틱 루프 오케스트레이터 (DIA)
│   ├── shared_doc_kit/          # 공통 Pydantic 데이터 모델 및 파이프라인 인터페이스
│   ├── doc_normalize_tool/      # PDF 그리드 테이블 정규화 및 PyPDF Fallback 도구
│   ├── doc_read_tool/           # 바이트 오프셋 기반 컨텍스트 뷰어 & 토큰 예산 관리기
│   ├── doc_index_tool/          # 어휘 사전 역색인(Lexicon Inverted Index) 엔진
│   └── parse_harness/           # 대용량 분할 파싱(Split Parser) 하네스
├── playbooks/                   # 테넌트/도메인 지식 플레이북 (YAML/Markdown)
│   ├── demo_corp.pipeline.yaml  # 파이프라인 설정
│   └── demo_corp.md             # 도메인 가이드
├── tests/                       # 105개 전체 테스트 슈트
├── pyproject.toml               # 통합 프로젝트 및 의존성 설정
└── uv.lock                      # 고정 의존성 락파일
```

---

## ⚙️ 기술 스택 (Tech Stack)

| 분류 | 기술 및 라이브러리 |
|------|-------------------|
| **Language** | Python 3.14+ |
| **Package Manager** | `uv` (빠르고 재현 가능한 의존성 관리) |
| **Core Framework** | Pydantic v2, PyYAML |
| **Backend & API** | FastAPI, Uvicorn, AnyIO, Starlette |
| **Document Processing** | PyPDF, Docling Harness, Custom Grid Normalizer |
| **LLM & Inference** | OpenAI-compatible SDK (Local Ollama / vLLM / Cloud APIs) |
| **Testing** | Pytest, Pytest-Asyncio, Pytest-Cov |

---

## 🚀 빠른 시작 (Quick Start)

### 1. 환경 설정 및 의존성 설치

본 프로젝트는 고속 패키지 관리자인 [`uv`](https://docs.astral.sh/uv/)를 사용합니다.

```bash
# 1. 저장소 클론
git clone https://github.com/<YOUR_USERNAME>/sigar.git
cd sigar

# 2. uv를 통한 가상환경 구축 및 의존성 설치
uv sync
```

### 2. 환경 변수 설정

`.env.example`을 복사하여 `.env`를 생성하고 LLM 백엔드를 설정합니다. (기본 로컬 Ollama 또는 OpenAI 호환 엔드포인트)

```bash
cp .env.example .env
```

### 3. 전체 테스트 검증 (105개 테스트)

```bash
uv run python -m pytest tests/ -v
```

```text
======================= 105 passed in 2.27s =======================
```

### 4. 데모 픽스처 생성 및 배치 소화(Ingestion) 실행

```bash
# 합성 테스트/데모 픽스처 생성
uv run python eval/fixtures/generate_demo_fixtures.py

# 배치 소화 파이프라인 실행
uv run python eval/batch_ingest.py --manifest eval/fixtures/demo_manifest.json
```

### 5. 대화형 챗 애플리케이션 실행

```bash
# FastAPI 백엔드 실행
uv run uvicorn apps.siga_chat.backend.main:app --host 0.0.0.0 --port 8000 --reload
```

브라우저에서 `http://localhost:8000`에 접속하여 실시간 5단계 추론 추적과 질의응답을 테스트할 수 있습니다.

---

## 📖 상세 문서 (Documentation)

- [엔지니어링 아키텍처 상세 명세 (docs/siga_rag_architecture_spec.md)](docs/siga_rag_architecture_spec.md): 각 컴포넌트별 입출력 스키마, 수렴 보장 로직, 에러 복구 매커니즘 수록
- [포트폴리오 및 발표용 슬라이드 가이드 (docs/siga_rag_presentation_slides.md)](docs/siga_rag_presentation_slides.md): 핵심 워크플로우 도식화 및 단계별 데이터 관점 예시

---

## 📄 라이선스 (License)

본 프로젝트는 MIT 라이선스 하에 배포됩니다.
