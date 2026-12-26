# ATON-RAG 코어 아키텍처 및 데이터 파이프라인 상세 명세서
> [!IMPORTANT]
> **Archive Notice**: 본 문서는 v1/v2.1 시점 기록으로 보존됩니다. 최신 **ATON-RAG v3.1** 통합 설계·실측 벤치마크·UI 스펙은 [`docs/aton_rag_v3_architecture_spec.md`](./aton_rag_v3_architecture_spec.md)를 참조하세요.

> **부제: v1 SIGA-RAG (Structured Insight Gated Augmentation) 코어 + v2.1 OGDA 경량 온톨로지 · 에이전틱 하이브리드 확장**  
> *대형/소형 LLM의 수치 환각(Hallucination)을 원천 차단하고, 청킹 손실·파편화된 기업 문서까지 정밀 탐색하는 엔터프라이즈 문서 인텔리전스 에이전트 시스템*

> [!NOTE]
> 본 문서의 **Section 0~2**는 v1 SIGA-RAG 코어(`demo_corp`, 6노드 결정론적 루프 및 불변식 T1/T3/T4)를, **Section 4**는 이를 그대로 계승·확장한 **ATON-RAG v2.1(`neovolt`, Dual-Track `exp` · 경량 온톨로지 · OGDA Data Caveats · `FileInspectTool` 하이브리드)** 구조를 설명합니다.

---

## 0. 시스템 개요 및 배경 (Executive Summary)

### 0.1 기존 Vector-based RAG의 구조적 결함
전통적인 RAG(Embedding-first Vanilla RAG)는 문서를 수백 글자 단위의 텍스트 덩어리(Chunk)로 잘라 벡터 데이터베이스에 저장한 뒤, 코사인 유사도(Cosine Similarity)로 검색합니다. 이러한 방식은 다음과 같은 치명적 문제를 발생시킵니다:
1. **표(Grid/Table) 데이터의 파괴**: 행과 열의 위계 구조가 무너져 특정 시점의 수치가 다른 항목과 뒤섞입니다.
2. **산술 연산 환각(Calculation Hallucination)**: LLM에게 증감률(QoQ, YoY), 비중 계산, 합산 등을 맡길 경우 그럴듯한 거짓 숫자(False Numbers)를 생성합니다.
3. **다출처 데이터 상충(Source Conflict)**: 공시된 확정치(Authoritative)와 시장 추정치(Preview/Estimate)의 출처 속성이 뒤섞여 사실 검증이 불가능해집니다.

### 0.2 SIGA-RAG의 핵심 차별화 설계 (3-Tier Layering)
SIGA-RAG는 검색과 생성을 단일 벡터 공간에 위임하지 않고, 정보의 성격에 따라 엄밀히 계층화된 3단계 파이프라인으로 처리합니다.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        SIGA-RAG 3-Tier Layering                        │
├──────────────┬──────────────────────────────────────────┬──────────────┤
│ 계층 (Tier)  │ 데이터 성격 및 처리 방식                 │ 사용 기술    │
├──────────────┼──────────────────────────────────────────┼──────────────┤
│ L1 (Core)    │ 수치 표, 지표 등 100% 팩트가 필요한 정형 │ Deterministic│
│              │ 데이터. 임베딩 미사용, 결정론적 추출     │ Table Parser │
├──────────────┼──────────────────────────────────────────┼──────────────┤
│ L2 (Aux)     │ 정형 추출 완료 후 빈 공간을 채우는       │ SQLite BM25  │
│              │ 경영진 발언, 질의응답 등 서술형 비정형    │ Keyword Index│
├──────────────┼──────────────────────────────────────────┼──────────────┤
│ L3 (Open)    │ 파이프라인에 정의되지 않은 개방형/복합   │ Rule-based & │
│              │ 질문을 세부 질문 슬롯으로 안전 분해      │ Decompose    │
└──────────────┴──────────────────────────────────────────┴──────────────┘
```

### 0.3 시스템 4대 절대 불변식 (Strict Invariants)
- **T1 (`no_embedding_l1_structured`)**: L1 구조적 슬롯(매출, 이익 등)을 채울 때 임베딩 벡터 검색을 일절 사용하지 않음.
- **T2 (`deterministic_schema_parity`)**: 모든 노드 간 데이터 입출력은 타입 명세를 100% 준수하며 유효하지 않은 키는 즉시 격리/탈락(Drop).
- **T3 (`derive_no_llm`)**: 증감률(QoQ), 비율 등 모든 수치 계산 단계에서 LLM 호출을 전면 금지하고 순수 파이썬 산술 연산(OPS Registry)만 수행.
- **T4 (`scorecard_no_llm`)**: 최종 분석 답변의 품질 판정(Pass/Fail) 및 감사 로그는 하드웨어 수준의 규칙 기반 스코어카드로만 평가.

---

## 1. 사용자 프롬프트 입력 시 구동되는 워크플로우 구조 (Runtime Query Workflow)

사용자가 프롬프트(자연어 질문)를 전송했을 때, 시스템이 응답을 반환하기까지 구동되는 LangGraph 기반의 6단계(Stage) 순차 루프 구조입니다.

```
[ 사용자 질의 입력 ]
       │
       ▼
┌──────────────┐     질의 누락 시
│  1. Prepare  │ ─────────────────────┐
└──────┬───────┘                      │
       ▼                              │
┌──────────────┐                      │
│   2. Plan    │                      │
└──────┬───────┘                      │
       ▼                              │
┌──────────────┐                      │
│  3. Extract  │                      │
└──────┬───────┘                      │
       ▼                              │
┌──────────────┐                      │
│  4. Derive   │ (순수 Python 연산)   │
└──────┬───────┘                      │
       ▼                              │
┌──────────────┐                      │
│ 5. Synthesize│ (사전 렌더링 표 주입)│
└──────┬───────┘                      │
       ▼                              │
┌──────────────┐                      ▼
│   6. Check   │ ──────────────→ [ END ] (응답 반환)
└──────────────┘ (품질 스코어카드)
```

---

### Step 1: Prepare (준비 단계)

#### [엔지니어 기술 명세]
- **담당 모듈**: `apps/siga_chat/backend/graph.py` (`prepare_node`), `doc_insight_agent/pipeline.py`
- **입력**: `user_prompt` (str), `agent_id` (str), `params` (dict, optional)
- **처리 절차**:
  1. **Query Sanity Guard**: `user_prompt`의 공백 제거 후 빈 문자열인 경우 즉시 그래프 실행을 종료(`stop_early = True`, `error = "empty_query"`). LLM/파서 호출을 차단하여 불필요한 컴퓨팅 자원 낭비 방지.
  2. **Tenant Resolution**: `agents_registry`에서 `agent_id`(예: `demo_corp`)를 조회하여 테넌트 플레이북(`demo_corp.md`) 및 파이프라인 스펙(`demo_corp.pipeline.yaml`) 경로 획득.
  3. **Pipeline Parameter Gating**: `load_pipeline`으로 로드된 YAML 객체에 사용자 파라미터(`time_scope` 등)를 주입하고, 질의 유형에 따라 비활성화되어야 할 섹션을 가지치기(`apply_question_gating`).
  4. **Corpus Scope Binding**: 테넌트 전용 매니페스트(`manifest.json`)를 읽어 대상 문서 풀(`files`)을 고정하고, 블록 캐시 디렉토리를 테넌트 단위로 격리.
- **출력 (State)**: `pipeline`, `playbook_text`, `files`, `blocks_by_file`, `params`

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 사용자가 `"2099Q9 전체 실적을 요약해줘 (공식 자료 반영 후)"`라고 질문을 입력합니다.
- **데이터 변환**:
  - 시스템은 이 질문이 비어있지 않음을 확인하고, 분석 대상이 `demo_corp` 기업임을 식별합니다.
  - 시스템 서랍에서 `demo_corp` 전용 분석 규칙 파일(플레이북)과 분석 항목 설계도(파이프라인)를 꺼내옵니다.
  - 설계도에 `"질문 시점: 2099년 9분기"`, `"자료 종류: 공식 발표 후(post)"`라는 필터를 적용하여, 공식 발표 전 추정치만 다루는 불필요한 목차는 화면에 나오지 않도록 설계도를 맞춤형으로 손질합니다.

---

### Step 2: Plan (계획 수립 단계)

#### [엔지니어 기술 명세]
- **담당 모듈**: `doc_insight_agent/plan.py` (`scenario_match`, `seed_plan_from_pipeline`), `doc_insight_agent/lexicon.py`
- **입력**: `query`, `pipeline`, `files`, `blocks_by_file`
- **처리 절차**:
  1. **Reconnaissance (정찰)**: 문서를 직접 읽지 않고, 파일 확장자, 바이트 크기, 속성 태그(`authoritative_structured`, `third_party_preview` 등)만 수집(`collect_inventory`).
  2. **Lexicon Surface Binding**: 사전 파싱된 그리드 헤더와 메타데이터로부터 어휘사전(`lexicon`)을 구축하여 질의 토큰과 매핑.
  3. **Scenario Matching Algorithm**: 질의 문자열과 파이프라인 내 `scenarios[]`의 키워드 중복도(Jaccard/Token Overlap) 및 어휘 큐(`실적/공식` vs `예상/전망`)를 계산하여 가장 적합한 `scenario_id` 선택 (예: `scenario_post_summary`).
  4. **Outline & Slot Lock**: 매칭된 시나리오에 선언된 `outline_ids` 순서대로 출력 목차를 강제 고정(Lock)하고, 채워야 할 타깃 데이터 바구니인 `slots[]` 목록을 생성.
  5. **L3 Decompose Trigger (조건부)**: `DIA_OPEN_DECOMPOSE=1` 상태에서 시나리오 매칭 점수가 임계값 미만인 복합 질문(예: "~하고, ~는 어떤가?")일 경우, 규칙 기반 분해기(`_rule_based_decompose`)가 하위 질문별 슬롯을 동적으로 생성.
- **출력 (State)**: `plan` (InsightPlan TypedDict: `outline`, `slots`, `scenario_id`, `confidence`)

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 1단계에서 맞춤 손질된 설계도에 맞춰, 어떤 빈칸(슬롯)들을 채워야 할지 구체적인 장부(Plan)를 만듭니다.
- **데이터 변환**:
  - 질문 속 단어 `"실적"`, `"요약"`, `"공식"`을 감지하여 시나리오를 `[확정 실적 요약 시나리오]`로 확정합니다.
  - 보고서 목차를 `[1. 핵심 결론, 2. 공식 확정 실적 표, 3. 실적 해석, 4. 경영진 하이라이트]`의 순서로 단단히 고정합니다.
  - 목차를 완성하기 위해 찾아와야 할 빈 데이터 칸(슬롯)을 정의합니다:
    - 빈칸 A: `총매출` (필수, 공식 표에서 추출)
    - 빈칸 B: `영업이익` (필수, 공식 표에서 추출)
    - 빈칸 C: `주요 하이라이트` (선택, 녹취록 텍스트에서 추출)

---

### Step 3: Extract (데이터 추출 단계)

#### [엔지니어 기술 명세]
- **담당 모듈**: `doc_insight_agent/lookup.py` (또는 `loop.py`), `doc_insight_agent/extract.py`, `doc_insight_agent/evaluate.py`, `doc_insight_agent/retrieval.py`
- **입력**: `plan`, `blocks_by_file`, `inventory`
- **처리 절차**:
  1. **Grid Parsing (L1)**: `kind == "structured"` 슬롯을 채우기 위해 정규화된 문서 블록 중 `type == "grid"` 블록만 탐색.
  2. **Coordinate Matching**: 표의 컬럼 헤더에서 목표 기간(`2099Q9`)을 찾고, 행 레이블에서 슬롯 동의어(`["총매출", "매출액", "revenue"]`)와 일치하는 셀 좌표의 원시 수치를 추출.
  3. **Datum Gate Evaluation**: 추출된 값에 대해 단위 유효성(`units.py`), 기간 일치 여부, 수집 태그 일치 여부를 검증하고 확정(`confidence="confirmed"`) 또는 기각(`rejected`) 판정. 기각 시 8대 안정 사유 코드(`reason="period_mismatch"` 등)를 기록.
  4. **Prose Retrieval (L2 보조)**: L1 추출이 끝난 후, 여전히 비어 있는 `kind == "unstructured"` 슬롯에 한하여 SQLite `IndexDB`의 BM25 키워드 검색을 실행하여 관련 텍스트 청크를 획득 (`confidence="unclear"` 부여, L1 수치 덮어쓰기 원천 금지).
- **출력 (State)**: `accepted` (dict[slot_id, list[Datum]]), `rejected` (list), `extract_warnings` (list)

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 확정 실적 PDF 문서와 통화 녹취록 텍스트 파일 속에서 필요한 숫자를 찾아 바구니에 담습니다.
- **데이터 변환**:
  - PDF 문서에서 파싱된 표 데이터 `[항목: Revenue | 2099Q9: 1,234 | 2099Q8: 1,100]`를 발견합니다.
  - "총매출"의 영어 동의어가 "Revenue"이므로, 2099Q9 열에 있는 숫자 `1,234`를 읽어냅니다.
  - 단위와 기간이 일치하므로 빈칸 A에 `값: 1,234 (상태: 확정)`을 입력합니다.
  - 마찬가지로 "Operating Profit" 행에서 숫자 `456`을 읽어 빈칸 B에 `값: 456 (상태: 확정)`을 입력합니다.
  - 녹취록 파일에서 키워드 검색을 통해 `"주요 하이라이트는 플랫폼 사업 성공"`이라는 텍스트를 찾아 빈칸 C에 보조 데이터로 담습니다.

---

### Step 4: Derive (결정론적 산술 계산 단계)

#### [엔지니어 기술 명세]
- **담당 모듈**: `doc_insight_agent/derive.py`
- **입력**: `pipeline["derive"]`, `pipeline["methods"]`, `accepted`
- **처리 절차**:
  1. **Strict Invariant (T3)**: 본 모듈 내부에서는 일체의 LLM API 호출 코드가 존재하지 않음(Pure Python Arithmetic).
  2. **OPS Registry Execution**: 파이프라인에 선언된 수식(연산자 `qoq_pct`, `yoy`, `diff`, `ratio` 등)을 로드.
  3. **Calculation & Precision**: 이전 단계에서 `confirmed`된 `slot_authoritative_total`의 당분기 수치(1,234)와 전기 수치(1,100)를 입력값으로 취하여 백분율 변동 계산:
     $$\text{QoQ} = \frac{1234 - 1100}{1100} \times 100 = 12.1818... \rightarrow 12.2\%$$
  4. **Derived Datum Creation**: 계산된 파생 지표를 `source_tag="derive"`, `derivation="qoq_pct"` 메타데이터와 함께 `derived` 리스트에 적재.
- **출력 (State)**: `derived` (list[Datum]), `derive_warnings` (list)

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 인공지능(LLM)에게 계산을 시키면 엉뚱한 숫자를 말할 수 있으므로, 컴퓨터 계산기(파이썬 수학 코드)를 돌려 증감률을 직접 계산합니다.
- **데이터 변환**:
  - 당분기 매출 `1,234`와 전분기 매출 `1,100`을 사칙연산 공식에 넣습니다.
  - `(1,234 - 1,100) ÷ 1,100 = +12.2%` 라는 정확한 계산 결과를 도출합니다.
  - 이 결과는 "인공지능의 추측"이 아니라 "컴퓨터 산술 계산 완료"라는 도장을 찍어 결과 바구니에 추가합니다.

---

### Step 5: Synthesize (보고서 섹션별 합성 단계)

#### [엔지니어 기술 명세]
- **담당 모듈**: `doc_insight_agent/render.py` (`build_section_prompts`, `_render_table_section`, `synthesize_by_sections`)
- **입력**: `plan`, `accepted`, `derived`, `playbook_text`
- **처리 절차**:
  1. **Code-Rendered Tables First**: `form == "table"`인 섹션은 LLM을 거치지 않고, 파이썬 코드가 확정 데이터(`accepted`, `derived`)를 직접 마크다운 표 문자열로 렌더링. 수치 누락 및 글자 변조를 원천 봉쇄.
  2. **Section-by-Section Prompts**: 아웃라인 순서대로 각 섹션 프롬프트를 구성하되, 이미 완성된 마크다운 표와 확정된 데이터 컨텍스트를 주입.
  3. **Bridge & Text Generation**: 표 바로 뒤에 위치하는 `bridge` 섹션(해석)과 요약 섹션에 한하여 LLM을 호출하되, 플레이북 지침(확정된 사실만 서술, 없는 데이터는 "정보 부족" 명시)을 시스템 프롬프트로 강제 주입.
  4. **Token Streaming Preparation**: 합성된 전체 텍스트를 하나의 완성본(`final_answer`)으로 조합.
- **출력 (State)**: `final_answer` (str), `prompts` (list)

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 이제 사람에게 보여줄 최종 분석 보고서 형태로 글과 표를 배치합니다.
- **데이터 변환**:
  - **표 만들기 (인공지능 사용 안 함)**: 시스템이 확정된 숫자를 틀에 부어 마크다운 표를 직접 만듭니다:
    ```markdown
    | 항목 | 2099Q9 | 2099Q8 | QoQ 증감률 |
    | --- | --- | --- | --- |
    | 총매출 | 1,234 억원 | 1,100 억원 | +12.2% |
    | 영업이익 | 456 억원 | 400 억원 | +14.0% |
    ```
  - **해석 글 작성 (인공지능 사용)**: 인공지능에게 방금 완성된 표를 보여주며, "새로운 숫자를 지어내지 말고, 이 표에 있는 사실에 대해서만 2줄로 요약하라"고 지시하여 본문 텍스트를 완성합니다.

---

### Step 6: Check (품질 판정 스코어카드 단계)

#### [엔지니어 기술 명세]
- **담당 모듈**: `doc_insight_agent/scorecard.py` (`slot_scorecard`)
- **입력**: `plan`, `accepted`, `derived`, `pipeline`
- **처리 절차**:
  1. **Strict Invariant (T4)**: 품질 판정 모듈 내 LLM 호출 0건.
  2. **Fulfillment Metric Calculation**:
     - 필수 슬롯 충족률: $\text{required\_rate} = \frac{\text{required\_confirmed}}{\text{required\_total}}$
     - 셀 단위 유효성: $\text{cell\_rate} \ge \text{min\_cell\_rate}$ (파이프라인 기준값 0.8 또는 1.0)
     - 출처 앵커율: $\text{anchor\_rate} = \frac{\text{출처가 명시된 슬롯 수}}{\text{전체 슬롯 수}}$
  3. **Quality Pass/Fail Evaluation**:
     $$\text{quality\_pass} = \text{phase\_pass} \land \text{consistency\_pass} \land (\text{cell\_rate} \ge \text{min\_cell\_rate})$$
  4. **Stop Reason Assignment**: 판정 결과에 따라 `stop_reason = "quality_pass"` 또는 `"quality_fail"`을 부여하고, 감사용 요약 JSON(`checks`, `warnings`)을 확정.
- **출력 (State)**: `scorecard` (Scorecard TypedDict), `checks` (dict), `warnings` (list), `stop_reason` (str)

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 작성된 최종 보고서를 사용자에게 보여주기 직전, 엄격한 감사관(자동 채점기)이 검사를 진행합니다.
- **데이터 변환**:
  - 검사 항목 1: 설계도에서 "필수"라고 지정했던 슬롯(총매출, 영업이익)이 모두 채워졌는가? $\rightarrow$ **100% 충족 (2개 중 2개 통과)**
  - 검사 항목 2: 인용한 수치마다 출처 문서가 확실히 적혀 있는가? $\rightarrow$ **100% 충족**
  - 검사 항목 3: 계산 공식에 오류가 없는가? $\rightarrow$ **오류 0건**
  - 최종 검사 결과: **"PASS (품질 인증 통과)"** 도장을 찍고 최종 보고서와 함께 사용자 브라우저 화면으로 전송합니다.

---

## 2. 원천 데이터 배치 및 소화 구조 (Corpus Ingestion & Digest Pipeline)

새로운 원천 문서(PDF, CSV 등)가 유입되었을 때, 이를 쪼개고(Split), 파싱(Parse)하여 정규화된 블록 캐시와 키워드 검색 인덱스로 변환하는 오프라인/배치 소화 과정입니다.

```
[ 원천 문서 유입 (PDF, CSV 등) ]
                │
                ▼
      ┌──────────────────┐
      │  PDF Split Gate  │ (용량/페이지 수 기준)
      └─────────┬────────┘
        Yes     │     No
  ┌─────────────┴─────────────┐
  ▼                           ▼
[ N개 청크 분할 슬라이스 ]    [ 단일 파싱 ]
  │                           │
  ▼                           ▼
[ Docling / 로컬 파서 실행 ]  [ Docling / 로컬 파서 실행 ]
  │                           │
  ▼                           │
[ 오버랩 중복 제거 및 병합 ]  │
  └─────────────┬─────────────┘
                ▼
      ┌──────────────────┐
      │ doc_normalize    │ ──→ BlockStore (.cache/)
      └─────────┬────────┘
                ▼
      ┌──────────────────┐
      │  Structural QA   │ ──→ 기간 헤더 검증 (QoQ, 분기 등)
      └─────────┬────────┘
                ▼
      ┌──────────────────┐
      │ SQLite IndexDB   │ ──→ L2 키워드/조사 분리 인덱싱
      └─────────┬────────┘
                ▼
  [ ingest_quality_{agent_id}.json 생성 및 Strict 모드 판정 ]
```

---

### Step 1: PDF Split Gate & Slicing (대용량 PDF 분할 단계)

#### [엔지니어 기술 명세]
- **담당 모듈**: `packages/parse_harness/parse_harness/pdf_split_parse.py`
- **입력**: 원천 PDF 파일 경로, 분할 임계 환경변수 (`DOCLING_SPLIT_MAX_PAGES=80`, `DOCLING_SPLIT_MAX_MB=8.0`)
- **처리 절차**:
  1. `pdf_stats`: `pypdf.PdfReader`를 통해 PDF의 실제 페이지 수, 파일 용량(MB), 암호화 여부를 추출.
  2. `should_split_pdf`: 페이지 수가 80페이지를 초과하거나 용량이 8MB를 초과하면 분할 파싱 트리거.
  3. `build_split_ranges`: 청크 크기(50페이지)와 오버랩(2페이지)을 기반으로 분할 구간을 산출.
     - 예 (120페이지 문서): `[(0, 50), (48, 98), (96, 120)]` (0-indexed [start, end))
  4. `slice_pdf`: 원본 PDF에서 각 구간의 페이지만 추출하여 임시 서브 PDF(`chunk_XX.pdf`) 파일들로 분할 저장.

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 회사의 120페이지 분량의 두꺼운 연간 사업보고서 PDF 파일이 들어옵니다.
- **데이터 변환**:
  - 시스템이 책의 두께를 측정합니다: `총 120페이지, 용량 15MB`.
  - 한 번에 읽기에는 너무 무겁고 오류 위험이 있으므로, 가위로 자르듯 문서를 나눕니다.
  - 다만 페이지 경계선에 걸친 내용이 누락되지 않도록 앞뒤 2페이지씩 겹치게(Overlap) 자릅니다:
    - 1번 조각: 1페이지 ~ 50페이지
    - 2번 조각: 49페이지 ~ 98페이지
    - 3번 조각: 97페이지 ~ 120페이지

---

### Step 2: Parse & Deduplicated Merge (파싱 및 중복 제거 병합 단계)

#### [엔지니어 기술 명세]
- **담당 모듈**: `packages/parse_harness/parse_harness/parse_client.py`, `packages/parse_harness/parse_harness/pdf_split_parse.py`
- **입력**: 분할된 PDF 슬라이스 파일들
- **처리 절차**:
  1. **Dual Engine Parsing**: Docling 라이브러리가 존재하면 Docling Document Converter로 파싱하고, 미설치 환경에서는 내장 정밀 구조화 파서(`_fallback_pdf_to_blocks`)가 작동.
  2. **Block Classification**:
     - 테이블 행(구분자 `|`, 탭 `\t`, 다중 공백 정렬 및 숫자 포함 라인) 감지 시 $\rightarrow$ `type: "grid"` (헤더 목록 `headers`, 행 딕셔너리 `rows`).
     - 일반 문맥 단락 $\rightarrow$ `type: "text"`.
  3. **Offset Adjust & Overlap Deduplication (`merge_split_chunks`)**:
     - 각 청크의 블록에 슬라이스 시작 페이지를 더해 원본 기준 절대 페이지로 보정:
       $$\text{block.page} = \text{chunk\_relative\_page} + \text{start\_page}$$
     - 겹치는 2페이지 구간에서 중복 생성된 블록은 지문(Fingerprint: `type:page:MD5(content)`)을 생성하여 중복 항목을 완벽 제거.
  4. **Artifact Generation**: 최종 단일 결과 디렉토리(`parsed/`)에 `chunks.jsonl` (정형 그리드/텍스트 블록)과 `document.md` (재구성된 전문 마크다운), `job.json`을 단일 파일 세트로 저장.

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 쪼개진 3개의 조각 문서들을 각각 읽어서 표와 글을 추출한 뒤, 다시 원래 하나의 책 순서대로 합칩니다.
- **데이터 변환**:
  - 각 조각에서 찾아낸 표와 글에 고유 번호표를 붙입니다.
  - 2번 조각의 1페이지에 있던 표는 실제 책에서는 49페이지에 있던 표이므로, 페이지 번호를 49로 바로잡아 줍니다.
  - 1번 조각의 끝부분(49~50페이지)과 2번 조각의 앞부분(49~50페이지)에서 똑같은 표가 2번 읽혔음을 지문 대조를 통해 감지하고, 중복된 표 1개를 깔끔하게 지웁니다.
  - 정리된 모든 표와 글을 줄 단위 JSON 문서(`chunks.jsonl`)로 깔끔하게 정리해 서랍에 넣습니다.

---

### Step 3: Normalization & BlockStore Caching (정규화 및 블록 저장)

#### [엔지니어 기술 명세]
- **담당 모듈**: `packages/doc_normalize_tool/doc_normalize_tool/normalize.py`, `block_store.py`
- **입력**: 파싱된 디렉토리(`parsed/`) 또는 원천 파일(CSV, XLSX, TXT)
- **처리 절차**:
  1. **Content Hash Keying**: 원천 파일의 SHA1 16자리 해시와 파서 버전을 조합하여 고유 캐시 키 생성:
     $$\text{cache\_key} = \text{sha1\_16}(path) + \text{"\_"} + \text{PARSER\_VERSION}$$
  2. **Cache-First Read**: `.cache/normalize/{cache_key}.json`이 이미 존재하면 파싱 과정을 생략하고 즉시 캐시된 블록 리스트 반환 (Repeat Query 레이턴시 최소화).
  3. **Block Metadata Tagging**: 각 블록에 고유 ID 부여 및 매니페스트에 선언된 속성 태그(`authoritative_structured` 등)를 주입하여 블록 스토어에 보관.

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 한 번 읽어둔 문서를 다음번에 다시 처음부터 읽지 않도록 디지털 도서관 장부(캐시)에 보관합니다.
- **데이터 변환**:
  - 문서의 디지털 지문(해시값)을 생성합니다. (예: `a1b2c3d4_v1.json`)
  - 모든 블록마다 "이 표는 공식 발표자료에서 가져옴"이라는 꼬리표(태그)를 붙여 캐시 폴더에 저장합니다.
  - 다음번에 같은 문서에 대한 질문이 들어오면, 문서를 다시 읽지 않고 0.001초 만에 캐시 폴더에서 즉시 꺼내 씁니다.

---

### Step 4: Structural QA & Ingest Classification (구조 검증 및 상태 분류)

#### [엔지니어 기술 명세]
- **담당 모듈**: `eval/batch_ingest.py` (`classify_file_ingest`, `grid_has_period_headers`, `needs_structural_check`)
- **입력**: 정규화된 블록 리스트, 매니페스트 속성 태그
- **처리 절차**:
  1. **Per-file Ingest Classification (§3.3)**:
     - `pdf_normalized_grid`: PDF 문서이며 파싱 디렉토리가 존재하고 1개 이상의 유효 그리드가 추출됨.
     - `pdf_normalized_text`: PDF 문서이며 파싱 완료되었으나 텍스트만 존재함.
     - `pdf_fallback`: 파싱 실패 또는 빈 블록 상태 (경고 대상).
     - `native_grid`: CSV/XLSX 원천 파일의 정형 표.
  2. **Structural Period Header Gate**:
     - `authoritative_structured` 태그를 가진 문서의 그리드 블록을 순회.
     - 컬럼 헤더에 기간 패턴(정규식: `\d{4}[qQ]\d+`, `\d{4}년`, `qoq`, `yoy`, `전년`, `당기` 등)이 포함되어 있는지 검증.
     - 일치하는 기간 헤더가 전혀 없을 경우 `structural_pass = False`, 파일 상태를 `incomplete`로 격상.
  3. **Strict Mode Enforcement (`CORPUS_SYNC_STRICT=1`)**:
     - 중요 태그 파일이 `pdf_fallback`이거나 구조 검증을 통과하지 못하면 배치 인제스트 프로세스가 즉시 `SystemExit(1)`을 발생시켜 결함 데이터의 프로덕션 유입을 원천 차단.
  4. **Quality Report Output**: 테넌트별 소화 성적표인 `ingest_quality_{agent_id}.json` 생성.

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 저장된 데이터가 불량품이 아닌지 품질 검사관이 데이터의 형태를 정밀 검사합니다.
- **데이터 변환**:
  - "이 문서는 회사의 분기 공식 실적 보고서"라는 꼬리표가 붙어 있는 문서를 검사합니다.
  - 표의 첫 번째 줄(헤더)을 살펴봅니다: `[항목, 2099Q9, 2099Q8, QoQ]`.
  - 헤더 안에 "2099Q9", "QoQ"처럼 분기나 기간을 뜻하는 단어가 확실히 들어있는지 검사합니다.
  - 만약 엉뚱한 내용(예: 사내 식당 메뉴표 등)이 들어가서 기간 헤더가 없다면, 시스템은 즉시 **"불합격(Incomplete)"** 판정을 내리고 에러를 발생시켜 잘못된 데이터가 사용자 응답에 사용되는 사고를 방지합니다.

---

### Step 5: L2 IndexDB Ingest & Keyword Bridge (보조 검색 인덱싱)

#### [엔지니어 기술 명세]
- **담당 모듈**: `packages/doc_index_tool/doc_index_tool/index_db.py`, `doc_insight_agent/alias_bridge.py`
- **입력**: 정규화된 텍스트 블록들, 어휘사전(Lexicon)
- **처리 절차**:
  1. **SQLite Storage**: 파일 기반 또는 인메모리 SQLite DB에 `aliases`, `prose_chunks`, `terms` 테이블 초기화.
  2. **Korean Particle (Josa) Stripping**:
     - 한국어 텍스트 색인 시 일반적인 분절 외에 주요 조사(은/는/이/가/을/를/의/에/에서/으로/로/과/와/도 등)를 분리 제거하여 어근(Stem)과 복합어를 동시에 `terms` 테이블에 TF-IDF 형태로 인덱싱:
       $$\text{"총매출은"} \rightarrow \text{Tokens: ["총매출은", "총매출"]}$$
  3. **Lexicon Alias Synchronization (`sync_lexicon_aliases`)**:
     - 어휘사전의 표면형(`surfaces`)과 슬롯 힌트를 DB의 `aliases` 테이블에 양방향 동기화.
     - 이를 통해 L2 서술형 텍스트 검색 시 L1 정형 슬롯명("총매출")과 텍스트 본문 단어("매출액", "revenue") 간의 검색 브릿지 구축.

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 나중에 설명글이나 코멘터리를 빠르게 찾아볼 수 있도록 단어 색인 책(인덱스 사전)을 만듭니다.
- **데이터 변환**:
  - 녹취록에 `"총매출은 신사업 덕분에 성장했습니다"`라는 문장이 있으면, 한국어 특성을 고려해 조사 "은"을 뗀 `"총매출"`이라는 핵심 알맹이 단어도 함께 사전에 등록합니다.
  - 설계도에 적혀 있던 동의어 사전(`총매출 = 매출액 = Revenue`)을 검색 사전과 연결해 둡니다.
  - 덕분에 나중에 사용자가 "총매출"로 검색하든 "매출액"으로 검색하든, 해당 설명 문장을 0.001초 만에 정확하게 찾아낼 수 있게 됩니다.

---

## 3. 이력서 및 포트폴리오 핵심 어필 포인트 (Resume Bullets)

이력서나 기술 면접에서 본 프로젝트의 기여도를 설명할 때 활용할 수 있는 정량적/정성적 성과 정리입니다.

### 1. 결정론적 수치 파이프라인 설계를 통한 LLM 수치 환각(Hallucination) 0% 달성
- 비정형 텍스트 임베딩에 의존하는 기존 Vector RAG의 한계를 극복하기 위해, 수치 표 데이터는 임베딩을 거치지 않는 결정론적 그리드 추출(L1)과 순수 Python 산술 연산 레지스트리(Derive OPS)로 격리.
- 105개 단위/통합 테스트를 구축하여 산술 연산 및 스코어카드 판정 과정에서 LLM 호출을 0건으로 통제(Strict Invariants T1, T3, T4 100% 준수).

### 2. 대용량 비정형/정형 멀티모달 분할-병합 파싱 엔진(Parse Harness) 자체 구축
- 80페이지/8MB 이상의 대용량 복합 PDF에 대해 2페이지 오버랩 기반 분할 슬라이싱 및 병합 파이프라인 구축.
- 슬라이스 간 절대 페이지 오프셋 자동 보정 및 지문(Fingerprint) 기반 중복 블록 제거 알고리즘 구현.
- 기간 헤더 정규식 매칭을 통한 구조 검증(Structural Period QA) 및 Strict 모드 도입으로 결함 데이터의 프로덕션 유입 원천 차단.

### 3. 상태 기반 에이전틱 오케스트레이션 및 프록시 친화적 실시간 SSE 스트리밍 구현
- `Prepare → Plan → Extract → Derive → Synthesize → Check`의 명확한 책임을 갖는 LangGraph 기반 6스테이지 상태 그래프 아키텍처 설계.
- 클라우드 프록시 타임아웃(504 Gateway Timeout) 방지를 위한 연결 즉시 `accepted` 이벤트 방출 및 실시간 스테이지 전환, 80자 청크 단위 토큰 방출로 구성된 10단계 SSE 마이크로 시퀀스 엔드포인트(`POST /chat/stream`) 구현.

### 4. 제로 코어 오염(Zero-Core-Pollution) 기반의 확장 가능한 멀티 테넌트 아키텍처
- 코어 추출 엔진(`doc_insight_agent`) 내부에는 단 하나의 기업명이나 정답 숫자도 하드코딩하지 않고, 모든 도메인 지식과 시나리오를 외부 플레이북(`*.md`)과 파이프라인(`*.pipeline.yaml`) 계약으로 분리.
- 동일한 엔진 코드로 복수의 기업/도메인 테넌트를 코드 수정 없이 즉시 온보딩할 수 있는 엔터프라이즈 확장성 확보.

---

## 4. ATON-RAG v2.1 확장 아키텍처 (OGDA 경량 온톨로지 + 하이브리드 에이전틱 엔진)

v1의 6단계 고정 파이프라인과 T1/T3/T4 불변식을 훼손하지 않고 완전히 분리된 계층(`doc_ontology_tool`, `doc_insight_agent/agentic/`) 위에 구축된 **v2.1 차세대 파이프라인**입니다.

### 4.1 2-Stage 배치 확장 (Dual-Track `exp` + `normalized_docs/` + OGDA Data Caveats)

#### [엔지니어 기술 명세]
1. **형식 무관 Dual-Track 라우팅 (`doc_normalize_tool/dual_track.py`)**: 확장자가 아니라 블록 성격으로 정형 지표(`APathFact` + 고유 맥락 설명문 `exp`)와 비정형 서술(`BPathChunk`, BM25+128차원 해시 벡터)로 분리하고 공통 `source_doc`로 결합. 50행 초과 `csv`/`sqlite`는 `APathTableMeta`(`table_meta`)로 요약 분리.
2. **읽기 전용 원문 미러 (`normalized_docs/`)**: 배치 시 `eval/batch_ingest.py`가 `[loc: ...]`와 라인 번호를 보존한 마크다운 미러를 생성(대용량 테이블은 스키마+3행 샘플만 기록).
3. **2차 온톨로지 & OGDA Data Caveats (`doc_ontology_tool/builder.py`)**: `exp` 주도 관계망 구축 시 동일 `(key, as_of)` 3-Way 충돌(`v3 최종본` > `v1 초안` / `임시 xlsx`)을 `supersedes`로 판별하고, 패자 노드에 `⚠️ [Pitfall]`, 승자 노드에 `ℹ️ [Verified]` 경고 노트(`payload["caveat"]`)를 자동 태깅(NeoVolt 실빌드 **77노드 · 457엣지 · 12 `supersedes` · 17 Data Caveats**). 불완전 골든셋(질문만 존재 등)도 `golden_hint` 보조 가중치로 안전 수용.
4. **Batch Tool Registry (6종 자동 등록)**: `OntologyExpandTool`, `APathFactTool`, `BPathRagTool`, `TabularQueryTool`(다중 엔티티 비교 `breakdown_by_filter`), `CrossCheckTool`(`derive.OPS`), `FileInspectTool`.

#### [데이터 관점의 쉬운 예시 설명]
- **상황**: 9개 파일에 공식 실적·초안·잠정 엑셀·원가 노트·전략회의록 각주·120행 공장 DB가 뒤섞여 있을 때, 시스템은 미리 **정리된 숫자 카드(`A경로 + exp`)**, **설명 메모지(`B경로`)**, **함정 딱지(`Data Caveat`: "v1 초안 보지 말 것")**, 그리고 **줄 번호가 매겨진 원본 복사본(`normalized_docs/`)**을 함께 책상 위에 세팅해 둡니다.

### 4.2 런타임 2-Tier 하이브리드 에스컬레이션 (Fast Path + Deep Path)

```text
[사용자 질의]
   │
   ▼  Fast Path (초고속 · 결정론 우선)
[Hop 1] OntologyExpandTool (파생어 전개) + APathFactTool (supersedes/Caveat 적용)
   │
   ├─▶ 지표 괴리/원인 질의 ─▶ [Hop 2] BPathRagTool + TabularQueryTool (120행 Read-Only 집계)
   │
   └─▶ 각주·단서조항 / 미등록 롱테일 ─▶ Deep Path [OGDA 제약형 파일 판독]
          • grounded_read: 온톨로지 검증 문서만 읽어 각주(예: UL9540A 6/15 단서조항) 복구
          • fallback_grep: 배제 문서(v1 초안/임시 xlsx) 제외 후 미등록 롱테일(예: 코마츠테크) 검색
   │
   ▼
[CrossCheckTool + derive.OPS] 무LLM 연산 & 감사 로그(`audit_mode`, `caveats`) 포함 최종 보고서
```

- **보안·정합성 보증**: `FileInspectTool`은 LLM을 호출하지 않으며, `_safe_resolve()`로 `..`·절대경로·심볼릭 링크 탈출을 전면 차단합니다. (전체 **122개 Pytest** 통과)
