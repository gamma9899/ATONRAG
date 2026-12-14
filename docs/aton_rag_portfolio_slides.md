# ATON-RAG 포트폴리오 발표 슬라이드 명세서 (Mermaid 벡터 다이어그램 버전)

> **ATON-RAG**: **A**gentic **T**ool-Orchestrated **O**ntology **N**etwork RAG  
> **목적**: 깨짐 없는 Mermaid 벡터 다이어그램과 가상 기업(`네오볼트 / NeoVolt`) 시나리오를 기반으로 Slide 1~9 전체 구성 및 배치 시점 **Tool Registry** 자동 등록 구조를 정리한 문서입니다.  
> **편집용 파일**: 동일 내용의 편집 가능한 PowerPoint 덱은 [aton_rag_portfolio_slides.pptx](aton_rag_portfolio_slides.pptx)에서 바로 확인 및 Google Slides 업로드가 가능합니다.

---

## 🎬 공통 가상 시나리오 (`네오볼트 / NeoVolt`)

부서별 문서 파편화·양식 불일치·최신성 충돌(보고서 확정치 vs 임시 엑셀 잠정치)·불완전 골든셋 상황을 그대로 재현한 가상 친환경 배터리 기업 `네오볼트(NeoVolt)` 코퍼스입니다.

| 구분 | 가상 원천 파일명 | 내부 구성 및 현업 문제 상황 |
|---|---|---|
| **보고서 1** | `2026_1Q_경영실적_최종본_v3.pptx` | 표/차트(1Q **확정** 매출 4,250억, 영업이익 340억 / 전기 매출 4,040억, 영업이익 410억) + 경영진 요약 서술 |
| **테이블 1** | `2026_사업부별_매출집계_임시.xlsx` | 1Q **잠정** 매출 4,120억만 기록(영업이익 누락), 비표준 컬럼명 사용 |
| **보고서 2** | `202604_배터리원가_분석노트.docx` / `.pdf` | 표(리튬 단가 +18.0%, 울산2공장 수율 84.5%) + 원인 분석 비정형 서술 |
| **대용량 테이블** | `2026_월별_생산라인_실적.csv` / `.sqlite` | 120행 규모 공장·라인별 월간 가동 및 수율 데이터 (`table_meta` + Tool Registry 대상) |

* **대표 복합(Multi-Hop) 질의**:
  > *"2026년 1분기 **재무성과**가 전분기 대비 어떻게 변했고, 특히 **수익성** 변화의 핵심 원인이 뭐야?"*

---

## 📑 Slide 1. ATON-RAG 개요 — 현황 및 문제 정의

```mermaid
flowchart LR
    P1["1. 암묵지 기반 파편화\n부서별 독자 양식 · 보고서 내 수치와 서술 혼재"] --> B["기존 RAG 병목\n무작위 전수 탐색 · 추론 지연 · 환각 검증 부담"]
    P2["2. AI-Ready DX 부재\n최신/확정치 구분 프로토콜 및 골든셋 불충분"] --> B
    B --> S1["해결축 1: Dual-Track\n형식 무관 A(JSON+exp) / B(RAG) 분리"]
    B --> S2["해결축 2: 경량 온톨로지\nexp 주도 그래프 + 파생어 전개"]
    B --> S3["해결축 3: Tool Registry & 멀티홉\n배치 도구 등록 + 동적 워크플로우 조립"]
```

---

## 📑 Slide 2. 배치 작업 개요 — AI-Ready 전처리 & Batch Tool Registry 등록

```mermaid
flowchart LR
    SRC["원천 데이터 Pool\n보고서(pptx, docx, pdf)\n테이블(xlsx, csv, RDB)"] --> ROUTE["(1) 형식 무관 추출 및 분류"]
    ROUTE -->|"정형 요소 (표, 수치, 스키마)"| A["(2A) A 경로: JSON (Semi-Ontology)\nkey:value + exp 맥락 문장"]
    ROUTE -->|"비정형 요소 (배경, 원인 서술)"| B["(2B) B 경로: Vector RAG\n청크 + 임베딩 + source_doc 링크"]
    A --> ONT["(3) 2차 가공: 온톨로지 증강\nexp 주도 관계 · supersedes · 불완전 골든셋 보강"]
    B --> ONT
    A --> TREG["Batch Tool Registry\n소스별 전용 Tool Card 자동 등록\n(Ontology, A-Fact, B-RAG, TabularQuery, CrossCheck)"]
    B --> TREG
```

---

## 📑 Slide 3. 배치 작업 상세 (1) — 형식 무관 원천데이터 추출 및 분류

> **핵심 원칙**: 파일 확장자(`pptx` vs `xlsx`)가 아니라 **내부 데이터 성격**으로 A/B 경로를 분기하며, 동일 파일에서 분리된 데이터는 `source_doc` + `loc` 키로 연결을 유지합니다.

```mermaid
flowchart LR
    F1["2026_1Q_경영실적_최종본_v3.pptx\n- slide_1 실적 표 (매출 4,250억 확정)\n- slide_2 실적 요약 코멘트"] --> EXT1["정형 요소 Queue\n표 · 차트 수치 · 문장 내 정량 지표"]
    F2["2026_사업부별_매출집계_임시.xlsx\n- sheet_1 부서별 매출 (4,120억 잠정)"] --> EXT1
    F3["202604_배터리원가_분석노트.docx / pdf\n- 리튬 단가 표 (+18.0%)\n- 울산2공장 수율 저하 서술"] --> EXT1
    F1 --> EXT2["비정형 요소 Queue\n원인 분석 · 경영진 코멘트 · 배경 서술"]
    F3 --> EXT2
    F4["2026_월별_생산라인_실적.csv / sqlite\n- 120행 라인별 월간 수율/불량률"] --> EXT3["대용량 테이블 Queue (>50행)\n전체 JSON화 대신 Schema + query_ref"]
    EXT1 --> AP["A 경로: APathFact JSON"]
    EXT2 --> BP["B 경로: BPathChunk RAG"]
    EXT3 --> AT["A 경로: APathTableMeta"]
```

---

## 📑 Slide 4. 배치 작업 상세 (2A) — 1차 가공: A 경로 (`JSON` + `exp`)

```mermaid
flowchart LR
    Q["정형 데이터 Queue\n보고서 표 · 문장 수치 · 엑셀 시트"] --> NORM["1. key:value + 단위 · 시점 · 상태 정규화\n(확정 vs 잠정 판별)"]
    NORM --> EXP["2. 주변 문맥 기반 고유 설명문(exp) 생성\n엔티티 · 기준분기 · 확정여부 · 출처를 1줄로 구조화"]
    EXP --> OUT["A 경로 JSON 산출물 (A-041)\nkey: 영업이익 / value: 340억원\nas_of: 2026Q1 / status: confirmed\nexp: 네오볼트 2026Q1 확정 영업이익 340억원 (전기 410억)"]
```

| 비교 항목 | 기존 단순 `Key : Value` JSON | `exp` 메타데이터 결합 A 경로 JSON |
|---|---|---|
| **데이터 형태** | `{"매출": 4120}` vs `{"영업이익": 340}` | `key`/`value` + **한 줄의 체계적 맥락 문장(`exp`)** |
| **문제 / 해결 효과** | 법인·기준 분기·확정/잠정 여부 소실로 수치 충돌 및 오인용 발생 | 타 데이터와 구별되는 **고유성 확보** 및 2차 **온톨로지 엣지 생성의 핵심 재료**로 활용 |

---

## 📑 Slide 5. 배치 작업 상세 (2B) — 1차 가공: B 경로 (`RAG` 청크 + A-B 교차 연결)

```mermaid
flowchart LR
    T["비정형 데이터 Queue\n원인 · 배경 · 전략 서술 문단"] --> CHUNK["1. 문단/슬라이드 단위 청킹 + Loc 태깅"]
    CHUNK --> EMB["2. 하이브리드 색인 (BM25 + 벡터 임베딩)"]
    EMB --> LINK["3. 동일 source_doc 기반 A-B 링크 바인딩\nlinked_a_nodes: [A-095, A-096]"]
    LINK --> STORE["B 경로 RAG Store (B-112)\nsource_doc: 202604_배터리원가_분석노트.docx\n왜(원인/맥락) 검색 ↔ A 경로 팩트로 수치 환각 검증"]
```

---

## 📑 Slide 6. 배치 작업 상세 (3) — 2차 가공: 경량 온톨로지 & Batch Tool Registry

```mermaid
flowchart TD
    IN1["A 경로 JSON + exp (주)"] --> KG["검색 중심 경량 온톨로지 (SQLite Graph)"]
    IN2["B 경로 청크 + 링크"] --> KG
    IN3["불완전 골든셋 (부)\n질문만 있거나 경로 누락 시에도 안전 보강"] --> KG

    KG --> C0["Concept: 재무성과 / 수익성"]
    C0 -->|derived_from| C1["Concept: 매출액"]
    C0 -->|derived_from| C2["Concept: 영업이익"]
    C0 -->|caused_by| C3["Concept: 리튬 단가 / 울산2공장 수율"]

    C1 -->|has_metric| A40["A-040: 매출 4,250억 (pptx 확정)"]
    C1 -->|has_metric| A88["A-088: 매출 4,120억 (xlsx 잠정)"]
    A40 -->|supersedes| A88
    C2 -->|has_metric| A41["A-041: 영업이익 340억 (pptx 확정)"]
    C3 -->|has_metric| AT1["A-TBL-01: 월별 생산라인 실적 (120행)"]
    C3 -->|related_to| B112["B-112: 울산2공장 수율 저하 원인 청크"]
    AT1 -.->|same_source_doc| B112
```

### 🧰 배치 시점 자동 등록 Tool Registry 카탈로그

| Tool ID | 등록 조건 (배치 트리거) | 런타임 역할 |
|---|---|---|
| `OntologyExpandTool` | 2차 온톨로지 빌드 완료 시 기본 등록 | 질의 핵심어 → 파생어 전개 및 N-hop 온톨로지 탐색 |
| `APathFactTool` | A 경로 JSON 적재 완료 시 자동 등록 | 확정 정형 수치 조회 및 `supersedes` 기반 잠정치 배제 |
| `BPathRagTool` | B 경로 IndexDB 색인 시 자동 등록 | BM25 + 벡터 하이브리드 검색으로 원인·맥락 청크 수집 |
| `TabularQueryTool` | `a_table` (>50행 CSV/SQLite/Parquet) 감지 시 자동 등록 | 스키마·필터 기반 Read-Only 실시간 SQL/CSV 집계 조회 |
| `CrossCheckTool` | 파이프라인 검증 룰 등록 시 자동 활성화 | B 경로 주장 ↔ A 경로 확정 수치 대조 및 `derive.OPS` 연산 |

---

## 📑 Slide 7. 실시간 질의 처리 (1) — 파생어 전개 & 온톨로지 네트워크 탐색

```mermaid
flowchart TD
    Q["사용자 질의\n2026년 1분기 재무성과가 전분기 대비 어떻게 변했고, 수익성 변화의 핵심 원인이 뭐야?"] --> KW["1. 핵심 키워드 추출\n재무성과 · 수익성"]
    KW --> EXP["2. 파생어(하위 세목) 전개\n매출액 · 영업이익 · 당기순이익 · 영업이익률 · 리튬 단가 · 울산2공장 수율"]
    EXP --> NET["3. 온톨로지 네트워크 N-hop 동시 탐색"]
    NET --> ACT["채택된 확정 후보 (A + B + Table)\n- A-040 매출 4,250억 (pptx 확정)\n- A-041 영업이익 340억 (pptx 확정)\n- B-112 울산2공장 수율 저하 서술\n- A-TBL-01 생산라인 실적 테이블"]
    NET --> SUP["supersedes 자동 배제 (Audit Log)\n- A-088 매출 4,120억 (임시 xlsx 잠정치 제외)"]
```

---

## 📑 Slide 8. 실시간 질의 처리 (2) — Tool Registry 기반 동적 멀티홉 & 통합 답변

```mermaid
flowchart LR
    P["Dynamic Agentic Planner\nTool Registry에서 필요 도구 검색/배치"] --> H1["Hop 1: 지표 수집\nOntologyExpandTool + APathFactTool\n(매출 +5.2% vs 영업이익 -17.1% 괴리 포착)"]
    H1 -->|"지표 괴리 & 원인 질의 감지 -> Re-Hop 추가"| H2["Hop 2: 원인 심층 드릴다운\nBPathRagTool + TabularQueryTool\n(리튬 +18% & 울산2공장 26Q1 수율 84.5% 집계)"]
    H2 --> CC["Cross-Check & Derive Node\nB 서술 ↔ A 확정 수치 대조\nPython derive.OPS 결정론적 증감/이익률 계산"]
    CC --> ANS["최종 통합 답변 생성\n1. 확정 재무 비교표 (4,250억 / 340억)\n2. 수익성 하락 2대 원인 + 원천 출처\n3. 배제된 잠정 데이터(4,120억) 감사 명시"]
```

---

## 📑 Slide 9 (부록). 대용량 정형 테이블(`xlsx`, `parquet`, `RDB`) 2-Tier 하이브리드 전략

```mermaid
flowchart TD
    TBL["원천 테이블 데이터\nxlsx · csv · parquet · sqlite RDB"] --> CHK{"행 수 > 50행?"}
    CHK -->|"아니오 (소규모 요약 표)"| T1["Tier 1: APathFact 직접 변환\n셀/행 단위를 key:value + exp 노드로 즉시 등록"]
    CHK -->|"예 (대용량 원천 테이블)"| T2["Tier 2: APathTableMeta 등록\n컬럼 스키마 + 기간 범위 + 요약 통계 + query_ref + exp만 등록"]
    T2 --> REG["Batch Tool Registry에 TabularQueryTool 타겟 등록"]
    REG --> RT["런타임 질의 시 온톨로지에 걸리면\nRead-Only 필터/집계 쿼리 동적 실행 (예: 울산2공장 26Q1 수율 84.5%)"]
```
