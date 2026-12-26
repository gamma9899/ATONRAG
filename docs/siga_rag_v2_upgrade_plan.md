# ATON-RAG v2 → v2.1 업그레이드 상세 개발 플랜 (구 SIGA-RAG 계승)

> [!IMPORTANT]
> **Archive Notice**: 본 문서는 v2.1 업그레이드 기록으로 보존됩니다. 최신 **ATON-RAG v3.1** 통합 설계·실측 벤치마크·UI 스펙은 [`docs/aton_rag_v3_architecture_spec.md`](./aton_rag_v3_architecture_spec.md)를 참조하세요.

> **목적**: 현행 v1 코어(슬롯·파이프라인 중심 6노드 고정 그래프)의 강점인 **Zero-Core-Pollution 원칙, 결정론적 연산(`derive.py`), 불변식 테스트(T1/T3/T4)**를 100% 보존하면서, **형식 무관 Dual-Track 1차 가공(A 경로 `JSON+exp` / B 경로 `RAG`) + `normalized_docs/` 미러 → `exp` · OGDA Data Caveats 기반 경량 온톨로지 증강(2차 가공) → 파생어 전개 · 6종 Tool Registry(`FileInspectTool` 포함) 동적 멀티홉 에이전틱 워크플로우**로 업그레이드하기 위한 단계별 실행 설계서입니다.  
> **대상 가상 도메인**: 100% Clean-room 합성 기업 **`네오볼트(NeoVolt)`** (v1 `DemoCorp` 공존)

---

## 1. 현행(v1) vs 목표(v2) 아키텍처 갭 분석 (Repository Mapping)

`pyproject.toml` 워크스페이스(`packages/*`, `apps/*`) 기준 각 모듈의 현재 역할과 v2 업그레이드 대상입니다.

| 레이어 / 패키지 | 현행(v1) 구현 상태 | 목표(v2) 업그레이드 내용 |
|---|---|---|
| `packages/shared_doc_kit` | `types.py` (`sha1_16`, `safe_rel_path`, `ensure_dir`) | 공통 해시/경로 유틸 그대로 유지 |
| `packages/doc_normalize_tool` | `normalize.py` (`PDF`, `xlsx/csv/tsv`, `html`, `md/txt` → `grid`/`text` 블록 변환) | `.pptx`, `.docx`, `.parquet` 및 문장 내 정량 수치 추출 지원 확장 + 신규 `dual_track.py` (**A 경로 `JSON+exp` / B 경로 `RAG 청크` 라우터**) 추가 |
| `packages/doc_index_tool` | `index_db.py` (`SQLite`: `aliases`, `prose_chunks`, `terms` BM25/TF-IDF 키워드 검색) | 기존 테이블 유지 + **벡터 임베딩 저장/하이브리드 검색(로컬 해시/TF-IDF 코사인 fallback + OpenAI Embedding 옵션)** 및 `linked_a_nodes` 교차 링크 컬럼 추가 |
| **`packages/doc_ontology_tool` (신규)** | *없음* | **2차 가공(검색 중심 경량 온톨로지)** 전용 패키지: SQLite 그래프 저장소(`ontology_nodes`, `ontology_edges`), `exp` 주도 + 불완전 골든셋 보강 자동 엣지 빌더, 파생어 전개 및 N-hop 네트워크 탐색기 |
| `packages/doc_insight_agent` | 고정 6노드용 모듈 (`extract.py`, `lookup.py`, `loop.py`, `derive.py`, `scorecard.py`, `decompose.py`, `lexicon_tree.py` 등) | 기존 v1 모듈 및 T1/T3/T4 불변식 **100% 보존** + 신규 `agentic/` 서브패키지(`tools.py`, `planner.py`, `executor.py`)를 추가해 **질의별 동적 워크플로우 플래닝 & 멀티홉 실행** 제공 |
| `apps/siga_chat` | `agents_registry.py`(`demo_corp`), `backend/graph.py`(6노드 순차), `backend/server.py`(`/chat`, `/chat/stream`), `frontend/` | `neovolt` 가상 테넌트 추가, `v1`/`v2` 엔진 선택 라우팅, `GET /ontology/graph` API, SSE 멀티홉/온톨로지 네트워크 이벤트 스트리밍 및 **온톨로지 네트워크·멀티홉 트레이스 시각화 UI** 추가 |
| `eval/` & `playbooks/` | `batch_ingest.py`, `playbooks/demo_corp.*`, `eval/fixtures/demo_*` | `eval/fixtures/neovolt/` (비정형+정형 혼재 가상 문서, 대용량 테이블, 불완전 골든셋), `playbooks/neovolt.*` 추가 및 `batch_ingest.py`에 Dual-Track + 온톨로지 증강 파이프라인 연결 |

---

## 2. 절대 준수 불변식 & 설계 제약 (Guardrails)

1. **Zero-Core-Pollution (코어 무결성)**
   - `packages/` 하위의 모든 파일에는 `neovolt`, `네오볼트`, `DemoCorp`, 특정 회사 고유 지표나 하드코딩된 답변 규칙을 **절대 작성하지 않는다**.
   - 테넌트별 데이터·용어·시나리오·골든셋은 오직 `playbooks/`, `eval/fixtures/`, `apps/siga_chat/agents_registry.py`에만 배치한다.
2. **기존 105개 테스트 & T1/T3/T4 불변식 보존 (`tests/test_invariants.py`)**
   - **T1**: `doc_insight_agent/extract.py`, `lookup.py`, `parse_gate.py` 내부에는 `doc_index_tool`, `embedding`, `vector_search`, `search_prose_hits`를 절대 import하거나 문자열로도 참조하지 않는다. (v2의 벡터/온톨로지 탐색은 `doc_ontology_tool`과 `doc_insight_agent/agentic/`에 완전히 격리)
   - **T3**: `doc_insight_agent/derive.py`는 LLM 호출을 0회로 유지한다. v2 에이전틱 루프의 증감률(`qoq_pct`), 비율(`ratio`), 합계(`sum`) 계산도 반드시 `derive.py`의 OPS 레지스트리를 재사용한다.
   - **T4**: `doc_insight_agent/scorecard.py`는 LLM 호출을 0회로 유지한다.
   - `doc_insight_agent/schema.py`의 기존 TypedDict(`Section`, `Slot`, `Method`, `Datum`, `InsightPlan`, `FileState`, `Scorecard`) 필드명과 `coerce_*` 계약은 append-only로 유지한다.
3. **Offline/Deterministic + Live-LLM 듀얼 동작 보장**
   - `DIA_USE_LLM=0`(기본 테스트/CI 환경): 외부 API 키 없이도 규칙 기반(결정론적) `exp` 생성, 파생어 전개, 온톨로지 그래프 구축, 멀티홉 플래닝, 교차 검증, 답변 합성이 end-to-end로 동작해야 한다.
   - `DIA_USE_LLM=1`(실운영/데모 환경): `doc_insight_agent.llm_client.LLMClient`를 통해 LLM이 고품질 `exp` 문장 생성, 의미 기반 파생어 전개, 동적 툴 플랜 수립, 자연스러운 종합 보고서 작성을 수행한다.

---

## 3. 단계별 상세 구현 로드맵 (Phase 0 ~ Phase 5)

### Phase 0: `neovolt` 가상 데이터 · 시나리오 · 불완전 골든셋 구축

현업의 파편화·최신성 불일치·암묵지 문제를 그대로 재현하는 가상 코퍼스를 생성합니다.

* **생성/수정 파일 목록**
  - `eval/fixtures/neovolt/generate_neovolt_fixtures.py` (재현 가능한 9종 파편화 픽스처 생성 스크립트)
  - 생성 산출물 (`eval/fixtures/neovolt/`):
    1. `2026_1Q_경영실적_최종본_v3.pptx`: 확정 표(매출 4,250억, 영업이익 340억, 당기순이익 255억 / 25Q4 4,040억, 410억, 310억) + 요약 코멘트
    2. `2026_1Q_경영실적_초안_v1.pptx`: 마감 전 구버전 초안(매출 4,180억, 영업이익 370억 — 3-Way 버전 충돌 검증용)
    3. `2026_사업부별_매출집계_임시.xlsx`: 잠정 매출 4,120억(EV셀 2,720 + ESS 1,400)만 기록, 영업이익 누락
    4. `202604_배터리원가_이슈보고서.pdf` & `202604_배터리원가_분석노트.docx`: 리튬 단가(+18.0%), 울산2공장 수율 저하(84.5%)
    5. `2026_2Q_경영전략_및_수주전망_회의록.docx`: 2Q 가이던스(4,600억, OPM 10.5%, 수율 91.0%, CAPEX 3,800억) + 말미 각주 2종(`[각주 1]` ApexAuto `UL9540A` 6월 15일 인증 단서조항 / `[각주 2]` 미등록 롱테일 `코마츠테크(KomatsuTech)` 5월 10일 납기)
    6. `2026_글로벌_수주파이프라인_트래커.xlsx`: ApexAuto(1.2조 협의지연), EuroGrid(4,500억 확정), K-Energy(2,800억 검토중)
    7. `2026_월별_생산라인_실적.csv` & `2026_생산실적_rdb.sqlite`: 3개 공장(울산1·울산2·청주) 120행 대용량 테이블 (`table_meta` & 다중 공장 `TabularQueryTool` 검증용)
    8. `neovolt_manifest.json` & `neovolt_golden_set.json`: **현업의 불완전한 골든셋 형태**(완전 1건, 경로 누락 1건, 질문만 존재 2건) 모사
  - `playbooks/neovolt.md` & `playbooks/neovolt.pipeline.yaml`
  - `apps/siga_chat/agents_registry.py`: `_REGISTRY`에 `"neovolt"` 테넌트 등록 (`engine_version: "v2"` 메타 포함)
* **의존성 참고**: `.pptx`/`.xlsx`/`.docx` 직접 파싱/생성을 위해 `pyproject.toml`에 `python-pptx`, `openpyxl`, `python-docx` 등 추가 여부를 결정하거나, 미설치 시에도 표준 라이브러리/zip-XML 파서로 동작하도록 구현한다.
* **완료 기준 & 검증**
  ```bash
  uv run python eval/fixtures/neovolt/generate_neovolt_fixtures.py
  ls -la eval/fixtures/neovolt/
  ```

---

### Phase 1: 형식 무관 파싱 & Dual-Track 1차 가공 (A 경로 `JSON + exp` / B 경로 `RAG`)

확장자가 아니라 데이터 내부 성격에 따라 A/B 경로로 분기 추출하고 `source_doc`로 연결하는 1차 가공 파이프라인을 구현합니다.

* **핵심 데이터 스키마 (`packages/doc_normalize_tool/doc_normalize_tool/dual_track.py`)**
  - `APathFact` (정형 팩트 노드):
    - `node_id`, `record_type="fact"`, `source_doc`, `loc`, `key`, `value`, `unit`, `as_of`, `status` (`"확정"` | `"잠정"` | `"추정"`), `entity`, `exp` (한 줄 고유 맥락 설명문), `tags`
  - `APathTableMeta` (대용량 테이블 메타 노드):
    - `node_id`, `record_type="table_meta"`, `source_doc`, `loc`, `table_name`, `columns`, `period_range`, `row_count`, `summary_stats`, `query_ref` (파일 URI), `exp`
  - `BPathChunk` (비정형 청크 노드):
    - `chunk_id`, `source_doc`, `loc`, `text`, `linked_a_nodes: list[str]`, `embedding: list[float]`
* **구현 작업**
  1. `packages/doc_normalize_tool/doc_normalize_tool/normalize.py` 확장:
     - `.pptx`(슬라이드별 텍스트 + 표 블록), `.docx`(문단 + 표 블록), `.parquet`/대용량 `.csv`(행 수 임계값 예: `> 50행`이면 `table_meta` 블록 생성) 지원 추가
     - 보고서 서술 문장 속 핵심 정량 수치(예: *"리튬 단가 +18% 상승"*, *"매출 4,250억 원"*)를 보조 추출하는 `extract_inline_metrics()` 추가
  2. `packages/doc_normalize_tool/doc_normalize_tool/dual_track.py` 신규 생성:
     - `generate_exp(raw_item, context_text, *, llm_client=None) -> str`: `DIA_USE_LLM=1`이면 LLM으로, `0`이면 결정론적 템플릿(`[엔티티] [시점] [상태] [지표명]([값][단위]), [비교/주변맥락]. 출처: [source_doc]`)으로 `exp` 생성
     - `route_dual_track(blocks, source_doc, *, table_row_threshold=50, llm_client=None)` → `{"a_facts": [...], "a_tables": [...], "b_chunks": [...]}` 반환 및 동일 `source_doc`/페이지 기반 `linked_a_nodes` 연결
  3. `packages/doc_index_tool/doc_index_tool/index_db.py` 확장:
     - 기존 `prose_chunks`에 `loc`, `linked_a_nodes`, `embedding_json` 컬럼 안전 마이그레이션(ALTER TABLE or recreate-if-missing)
     - 임베딩 유틸(`LocalHashEmbedder` deterministic fallback + OpenAI 호환 API 선택) 및 `search_hybrid(query, top_k=5)` (BM25 + 코사인 유사도 가중 합산) 추가
  4. `eval/batch_ingest.py` 확장:
     - `--mode v2` (또는 기본 듀얼트랙 지원) 옵션으로 1차 가공 산출물(`a_path.json`, `b_path` → `IndexDB`) 저장 및 품질 리포트 출력
* **완료 기준 & 검증**
  - `tests/test_dual_track_ingest.py` 작성: `.pptx` 내 확정 표와 `.xlsx` 내 잠정 표가 모두 A 경로 `APathFact` + `exp`로 추출되고, `pdf` 서술은 `BPathChunk` + `linked_a_nodes`로 연결되며, 120행 테이블은 `APathTableMeta`로 변환되는지 검증.

---

### Phase 2: `packages/doc_ontology_tool` — 2차 가공 (검색 중심 경량 온톨로지 & 파생어 전개)

`exp`를 주 축으로 하고 불완전한 골든셋을 보조 힌트로 삼아 그래프를 자동 구축하며, 질의 키워드를 하위 파생어로 펼쳐 A/B 후보를 한 번에 탐색하는 핵심 패키지를 구축합니다.

* **패키지 구조 (`packages/doc_ontology_tool/`)**
  - `pyproject.toml` (루트 `pyproject.toml`의 `dependencies` 및 `[tool.uv.sources]`에 `doc-ontology-tool = { workspace = true }` 등록)
  - `doc_ontology_tool/__init__.py`
  - `doc_ontology_tool/schema.py`: `OntologyNode`, `OntologyEdge`, `NetworkTrace` 데이터 계약
    - Node Types: `"concept"` (상위 개념/지표), `"a_fact"` (A 경로 팩트), `"a_table"` (대용량 테이블 메타), `"b_chunk"` (B 경로 청크/링크)
    - Edge Types: `"has_metric"`, `"derived_from"`, `"caused_by"`, `"same_source_doc"`, `"supersedes"` (확정본 > 잠정본, 최신 시점 > 과거 시점), `"golden_hint"`
  - `doc_ontology_tool/graph_store.py`: `OntologyStore` (SQLite 기반 `ontology_nodes`, `ontology_edges`, 이웃 노드 BFS/DFS N-hop 순회, JSON 직렬화 출력)
  - `doc_ontology_tool/builder.py`: `build_ontology_graph(a_facts, a_tables, b_chunks, golden_set=None, lexicon=None, llm_client=None)`
    - **1단계 (`exp` 주도 개념 & 엣지 추출)**: `exp` 텍스트에서 핵심 지표/엔티티/인과/상태(`확정` vs `잠정`)를 추출해 개념 노드와 `has_metric`·`caused_by` 엣지 자동 생성
    - **2단계 (최신성/권위 `supersedes` 엣지 생성)**: 동일 `(entity, key, as_of)` 군에서 `"확정"` 또는 상위 버전 문서가 `"잠정"` 노드를 `supersedes` 하도록 자동 연결
    - **3단계 (`same_source_doc` A-B 연결)**: 동일 `source_doc` 및 `linked_a_nodes` 기반 A↔B 엣지 생성
    - **4단계 (불완전 골든셋 보강)**: `golden_set` 항목 중 `question`/`source_paths`/`answer_memo`가 부분적으로만 있거나 비어 있어도 에러 없이 파싱하여, 매칭되는 노드에 `golden_hint` 가중치 부여 (골든셋이 `None`이어도 100% 동작)
  - `doc_ontology_tool/expander.py`: `expand_keywords_and_traverse(query, store, index_db=None, lexicon=None, llm_client=None, max_hops=2)`
    - 질의에서 핵심 키워드 추출 → **파생어 전개(Keyword Expansion)** (도메인 개념 사전 + 그래프 이웃 개념 + LLM 보강)
    - 온톨로지 N-hop 순회를 통해 **A 경로 후보군(`a_facts`, `a_tables`)**, **B 경로 후보군(`b_chunks`)**, **`supersedes`로 배제된 잠정/구버전 노드 및 배제 사유**, UI 시각화용 **`network_trace` (`nodes`, `edges`, `expanded_terms`)** 반환
* **완료 기준 & 검증**
  - `uv sync` 실행 후 `tests/test_ontology_graph.py` 작성:
    - 불완전 골든셋(빈 경로/빈 답변 포함)과 정상/빈 골든셋 모두 크래시 없이 그래프가 구축되는지 검증
    - `"재무성과"` 질의 시 `"매출액"`, `"영업이익"` 파생어가 전개되고 `A-040`(확정)이 선택되며 `A-088`(잠정)은 `supersedes` 엣지로 우선순위 하향/배제되는지 검증

---

### Phase 3: `packages/doc_insight_agent/doc_insight_agent/agentic/` — 동적 멀티홉 에이전틱 워크플로우

질의 복잡도에 따라 툴 노드를 동적으로 배치하고, 중간 탐색 결과에 따라 추가 홉(Re-Hop)을 실행하며, A↔B 교차 검증 및 결정론적 Python 연산으로 최종 통합 답변을 생성합니다.

* **신규 서브패키지 구성 (`packages/doc_insight_agent/doc_insight_agent/agentic/`)**
  - `tools.py`: 에이전트가 조합할 수 있는 5종 표준 툴 인터페이스
    1. `OntologyExpandTool`: 파생어 전개 및 온톨로지 네트워크 탐색 (`network_trace` 생성)
    2. `APathFactTool`: A 경로 정형 팩트 조회 및 `supersedes` 기반 최신/확정 필터링
    3. `BPathRagTool`: `IndexDB.search_hybrid()` 기반 비정형 원인/맥락 청크 검색
    4. `TabularQueryTool`: `a_table` 메타 노드의 `query_ref`(`.csv`/`.parquet`)를 Read-Only로 안전하게 필터/집계 조회
    5. `CrossCheckTool`: B 경로 청크의 수치 주장 ↔ A 경로 확정 수치 대조 검증 + `derive.py` OPS 레지스트리 호출로 증감률(`qoq_pct`)·이익률(`ratio`) 등 결정론적 계산 수행
  - `planner.py`: `DynamicWorkflowPlanner`
    - 초기 질의 분석 후 실행할 툴 노드 체인(`WorkflowPlan`) 생성
    - **동적 Re-Hop 판정**: 각 Hop 실행 후 중간 결과를 검사해 미해결 원인·누락 지표·A↔B 불일치 감지 시 다음 Hop(예: Hop 1 매출↑/이익↓ 발견 → Hop 2 원가/수율 원인 탐색)을 동적으로 추가 (`MAX_HOPS` 예산 상한 준수)
  - `executor.py`: `run_agentic_workflow(query, store, index_db, *, config, budget, llm_client=None, on_event=None)`
    - Hop별 툴 실행 → 중간 상태 누적 → `CrossCheckTool` 검증(불일치/부족 시 Re-Hop) → 섹션별 통합 답변 생성(`Synthesize`) + `Scorecard` 산출 + 전체 `hop_trace` & `network_trace` 반환
* **환경변수 추가 (`doc_insight_agent/config.py` & `.env.example`)**
  - `SIGA_ENGINE_MODE=v2` (`v1` | `v2`)
  - `MAX_HOPS=3`
  - `ONTOLOGY_MAX_EXPANSIONS=12`
* **완료 기준 & 검증**
  - `tests/test_agentic_multihop.py` 작성:
    - 단일 홉 질의 vs 멀티홉 질의(*"1분기 재무성과 변화와 수익성 하락 원인"*)에서 동적으로 Hop 1 → Hop 2가 분기 실행되는지 검증
    - `TabularQueryTool`이 대용량 `2026_월별_생산라인_실적` 파일에서 울산 2공장 수치를 정확히 집계하는지 검증
    - 증감률 계산(+5.2%, -17.1%)이 `derive.py`를 통해 결정론적으로 계산되는지 검증

---

### Phase 4: `apps/siga_chat` v2 통합 & 온톨로지 네트워크 UI 시각화

포트폴리오 데모 시 사용자가 질의 과정에서 **파생어 전개 → 온톨로지 네트워크 탐색 → 멀티홉 추론 → 교차 검증 결과**를 실시간으로 눈으로 확인할 수 있도록 채팅 앱을 업그레이드합니다.

* **백엔드 수정 (`apps/siga_chat/backend/`)**
  - `graph.py`: 테넌트의 `engine_version == "v2"` (또는 `SIGA_ENGINE_MODE=v2`)일 때 Phase 1~3의 온톨로지 + 에이전틱 워크플로우(`run_agentic_workflow`)를 실행하고, `demo_corp` 등 기존 v1 테넌트는 기존 6노드 그래프를 그대로 유지(하위 호환성 100%).
  - `server.py`:
    - `GET /ontology/graph?agent_id=neovolt` 엔드포인트 추가 (전체 또는 질의 필터링된 노드/엣지 JSON 반환)
    - `POST /chat/stream` SSE 이벤트 확장: 기존 단계 외에 `keyword_expand`, `ontology_network`, `hop_start`, `hop_result`, `cross_check` 이벤트 스트리밍
* **프론트엔드 수정 (`apps/siga_chat/frontend/`)**
  - `index.html`, `app.js`, `style.css`:
    - 에이전트 선택기에 `네오볼트(NeoVolt v2)` 추가
    - 우측/하단 인스펙터 패널에 **① 파생어 전개 태그**, **② 온톨로지 네트워크 맵(탐색 노드·엣지 및 배제된 잠정 데이터 표시)**, **③ 멀티홉 실행 타임라인(Hop 1 → Hop 2 → Cross-Check)** 렌더링 추가
* **완료 기준 & 검증**
  - `tests/test_chat_app.py` 확장: `/agents`, `/ontology/graph`, `/chat`, `/chat/stream` SSE 이벤트 시퀀스 검증

---

### Phase 5: 종합 검증 · 불변식 테스트 · 포트폴리오 문서화 마감

* **불변식 & 통합 회귀 테스트**
  - `tests/test_v2_invariants.py` 추가:
    - Zero-Core-Pollution 검사: `packages/` 전체 소스 파일에 `"neovolt"`, `"네오볼트"`, `"DemoCorp"` 등 테넌트 고유 문자열이 없는지 AST/텍스트 전수 검사
    - `derive.py` 및 `scorecard.py` 무LLM 불변식 및 기존 `tests/test_invariants.py` (T1/T3/T4) 통과 확인
* **포트폴리오 문서 현행화**
  - `README.md` 및 `docs/siga_rag_architecture_spec.md`에 v2 Dual-Track + 온톨로지 + 동적 멀티홉 아키텍처 반영
* **최종 검증 커맨드**
  ```bash
  export PATH="$HOME/.local/bin:$PATH"
  uv sync
  uv run python -m pytest tests/ -v
  uv run ruff check packages apps eval tests
  ```

---

## 4. 개발 시 주의해야 할 핵심 함정 (Pitfalls & Mitigations)

| 리스크 / 함정 | 원인 | 대응 설계 (Mitigation) |
|---|---|---|
| **1. 기존 T1 불변식 테스트 깨짐** | `tests/test_invariants.py`가 `extract.py`, `lookup.py`, `parse_gate.py` 소스에 `doc_index_tool`, `embedding` 문자열 자체가 있는지 검사함 | v2의 임베딩/온톨로지/멀티홉 로직은 **반드시 신규 `doc_ontology_tool/`과 `doc_insight_agent/agentic/`에만 작성**하고 기존 v1 파일은 건드리지 않음 |
| **2. 대용량 테이블의 JSON 폭발** | 수만 행 `csv/parquet/RDB`를 전부 `APathFact`로 쪼개면 컨텍스트·그래프가 마비됨 | `table_row_threshold`(기본 50행) 초과 시 자동으로 `APathTableMeta`(`record_type="table_meta"`) + `exp`만 그래프에 올리고 `TabularQueryTool`로 런타임 조회 |
| **3. 불완전 골든셋 파싱 오류** | 현업 골든셋은 질문만 있거나 경로/정답이 비어 있는 경우가 많음 | 골든셋 스키마 모든 보조 필드를 `Optional` + coerce 처리하고, 엣지 생성은 **`exp` 100% 주도**, 골든셋은 존재 시 가중치만 보강 |
| **4. 에이전틱 멀티홉 무한 루프** | Re-Hop 조건이 계속 충족되어 API 호출/시간 폭주 | `Budget` + `MAX_HOPS`(기본 3) 강제, 이미 방문한 `(tool, args_hash)` 중복 실행 차단, `no_progress` 감지 시 즉시 `Synthesize`로 종료 |
| **5. `uv` 워크스페이스 패키지 인식 누락** | `packages/doc_ontology_tool` 생성 후 루트 `pyproject.toml` 미등록 시 `ImportError` 발생 | 루트 `pyproject.toml`의 `dependencies`와 `[tool.uv.sources]`에 `doc-ontology-tool` 등록 후 반드시 `uv sync` 실행 |

---

### Phase 6 (v2.1 구현 완료): OGDA 제약형 하이브리드 `FileInspectTool` & Data Caveats

[OGDA (arXiv:2611.12114)](https://arxiv.org/abs/2611.12114) 논문의 **Ontology-Grounded Constrained Access**와 **Data Pitfall Experience Strings**를 결합해, 청킹 손실(각주·단서조항)과 미등록 롱테일 질의를 컨텍스트 폭발 없이 해결하는 2-Tier 하이브리드 확장을 완료했습니다.

* **배치 원문 미러 (`eval/batch_ingest.py`)**:
  - `run_dual_track_ingest()` 실행 시 `<out_dir>/normalized_docs/<source_doc>.md` + `manifest.json` 자동 생성 (50행 초과 CSV/SQLite는 스키마+샘플 3행만 기록).
* **OGDA Data Caveat / Pitfall Notes (`doc_ontology_tool/builder.py`)**:
  - `supersedes` 판별 직후 배제 노드(`⚠️ [Pitfall]`) 및 채택 노드(`ℹ️ [Verified]`)에 `payload["caveat"]` 자동 기록, 전량 배제된 `superseded_source_docs` 목록 집계(NeoVolt 기준 77노드 · 457엣지 · 12 `supersedes` · 17 Data Caveats).
* **6번째 도구 `FileInspectTool` (`doc_insight_agent/agentic/tools.py`, `planner.py`, `executor.py`)**:
  - **Zero-LLM & Read-Only 샌드박스**: `_safe_resolve()`로 `..`·절대경로·심볼릭 링크 탈출 전면 차단.
  - **`mode="grounded_read"`**: 각주/단서/조건 신호 감지 시 온톨로지가 선별한 비배제 `allowed_source_docs` 내에서만 원문 정밀 판독.
  - **`mode="fallback_grep"`**: 미등록 롱테일 토큰 감지 시 `Data Caveat` 배제 문서(`excluded_source_docs`)를 제외하고 전체 `normalized_docs/` 검색 + `event: file_inspect` SSE 발행.
* **다중 엔티티 테이블 비교 (`TabularQueryTool`)**: 단일 엔티티 필터 호환성을 유지하면서 복수 공장/엔티티 비교 시 `breakdown_by_filter`로 동시 집계.
* **최종 검증 결과**: `tests/test_file_inspect_hybrid.py` 등 **122/122 Pytest 통과** 및 GitHub Pages([docs/index.html](./index.html)) 동적 샌드박스 연동 완료.
