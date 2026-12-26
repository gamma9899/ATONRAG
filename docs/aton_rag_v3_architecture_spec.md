# ATON-RAG v3 마스터 아키텍처 스펙 및 단계별 구현 청사진 (P0 → P3)

> **목적**: 비정형 보고서·표·각주·초안·대용량 RDB가 혼재된 사내 파일에서 **무오염 AI-ready 데이터(A/B/C 3트랙 + 4축 차원 온톨로지 + 시맨틱 벡터)**를 구축하고, **질의 의도 프레임 → 키 군집 하이브리드 매칭 → 가중치 그래프 + 에이전틱 멀티홉 → 5계층 종합 평가 → Harness²형 2-Tier 재귀 개선**까지 완결하는 엔터프라이즈 AI-ready RAG 플랫폼 고도화 설계서입니다.  
> **오케스트레이션 전제**: **Antigravity Orchestrator (`Neon:High` Planner ↔ `Helium:High` Executor)** 2단계 실행 프로토콜. 각 Phase는 2~5개 파일 단위의 **원자적 실행 웨이브(Wave)**로 분할되며, 모든 웨이브에 입출력 계약·정량 검증 기준·`Re-plan if` 조건이 사전 고정됩니다.

---

## 0. Orchestrator (`Neon:High` ↔ `Helium:High`) 실행 모델 & 절대 불변식

### 오케스트레이션 분업 규칙
- **`Neon:High` (Planner / Reviewer)**: 패키지 간 데이터 계약(TypedDict·SQLite DDL·Reason Code), 불변식 보호 경계, 엣지 케이스 해소, 정량 합격 게이트, **`Re-plan if` 에스컬레이션 조건**을 사전 확정하고 Phase/Wave 완료 시 정량 리뷰 수행.
- **`Helium:High` (Executor)**: 각 Phase를 **2~5개 파일 단위의 원자적 웨이브(Wave)**로 실행 → 코드 구현 → 단위·통합·불변식 테스트 및 `ruff` 검증 → `Re-plan if` 조건 발생 시 임의 우회 금지, 즉시 Planner로 반환.
- **의존성 절제 원칙**: P0~P3 코어 전체가 추가 대형 패키지 없이 현행 [pyproject.toml](../pyproject.toml) + Python 표준 라이브러리로 동작(실제 임베딩·RAGAS·Parquet 어댑터는 optional/lazy import).

```mermaid
flowchart LR
    P["Neon:High (Planner)\n계약·스키마·불변식·검증기준·Re-plan 조건 확정"] -->|exit_plan_mode: Wave Plan| E["Helium:High (Executor)\n단일 Wave 구현 → 단위/통합/불변식 테스트 실행"]
    E -->|검증 통과 + 리포트| R["Neon:High (Review)\n산출물·정량 게이트 대조 → 다음 Wave 인계"]
    E -->|Re-plan if 트리거 발생| P
```

### 절대 준수 불변식 (전 Phase 공통 7대 가드레일)
1. **Zero-Core-Pollution** (`tests/test_v2_invariants.py`): `packages/**/*.py` 전역(주석·독스트링 포함)에 테넌트 고유어(`neovolt`, `네오볼트`, `democorp`, `울산2공장`, `울산 2공장`, `청주공장`) 0건.
2. **T1 / T3 / T4 & Tools 무LLM 불변식** (`tests/test_invariants.py`, `tests/test_v2_invariants.py`):
   - `doc_insight_agent/{extract,lookup,parse_gate,derive,scorecard}.py`는 수정하지 않으며 무임베딩/무LLM 유지.
   - `doc_insight_agent/agentic/tools.py`는 `LLMClient`/`openai` 참조 0건 + `from doc_insight_agent.derive import OPS` 유지(**LLM 개입 모듈은 반드시 `query_frame.py`, `synthesizer.py`, `harness/meta_tools.py`로 물리 격리**).
3. **Offline Deterministic(`DIA_USE_LLM=0`) + Live LLM(`DIA_USE_LLM=1`) 듀얼 호환**.
4. **Vision-First RAG 미도입**: 기존 3단계 PDF 파서(`docling` → `ocr-lite` → `pypdf_fallback`) 유지.
5. **보안·저장소 원칙**: 합성 기업 `네오볼트(NeoVolt)` 데이터만 사용, 슬라이드 파일(`.pptx`, `.pdf`) 및 생성 스크립트 커밋 금지.
6. **순환 의존 금지**: `doc_normalize_tool` 및 `doc_ontology_tool`은 `shared-doc-kit`에만 의존하며, 공통 단위 정규화 등은 `packages/shared_doc_kit/shared_doc_kit/units.py`에 배치.
7. **하위 호환성 & Pages 번들 정합성**: v1(`demo_corp`) 6노드 그래프 및 `eval/export_pages_bundle.py` JSON 스키마 append-only 호환성 유지.

---

## 1. Phase P0 상세 아키텍처 스펙 — 기반 정화, 4축 차원 온톨로지, 누출 차단, 폴백 정상화

> **해결 항목**: 진단 #1(추출 오염·오병합·배치 검증 게이트), #2(`fallback_grep` 은폐 해소), #8(#1 B-경로 초안 누출, #2 v2 라이브 LLM 표 보호, #7 패키징·경로 이식성)

### P0-W1: 환경 이식성 & 패키징 복구
- `apps/siga_chat/pyproject.toml`: `[build-system]`(`setuptools>=68`) 및 `[tool.setuptools]`(`packages = ["backend"]`, `py-modules = ["agents_registry"]`) 명시 → 클린 Linux/macOS 환경의 `uv sync` flat-layout 빌드 실패 해결.
- `eval/fixtures/neovolt/generate_neovolt_fixtures.py` & `neovolt_manifest.json`: 로컬 절대경로(`/Users/aa/sigar/...`) 제거, manifest 기준 상대 파일명 저장.
- `eval/batch_ingest.py`: `_resolve_manifest_file(entry, manifest_path)` 도입(`local_path` → `rel_path` → `manifest_dir / local_path` → `manifest_dir / rel_path` → `manifest_dir / basename` 순 해석). 누락 파일은 `missing_files`에 기록하고, 전체 파일이 0건 해석되면 `FileNotFoundError` 발생(무음 스킵 차단). `apps/siga_chat/backend/graph.py`의 `prepare_node()`도 동일하게 manifest 기준 상대경로 해석 지원.

### P0-W2: 포맷 파싱 보강 & 무오염 인라인 추출 · 구조적 B-청킹
- `packages/shared_doc_kit/shared_doc_kit/units.py` (NEW): `canonicalize_unit_value(numeric_value, unit)`로 통화 스케일(`조원`→`×10000 억원`, `백만원`→`÷100 억원`, `천만원`→`÷10 억원`, `만원`→`÷10000 억원`) 및 비율 단위 정규화.
- `packages/doc_normalize_tool/doc_normalize_tool/normalize.py` (`PARSER_VERSION = "3"`):
  - `_normalize_docx()`: OOXML 각주(`word/footnotes.xml`, `word/endnotes.xml`) 파싱(`[loc: footnote_<id>]`, `chunk_kind="footnote"`) + `w:gridSpan` 병합셀 보정.
  - `_normalize_pptx()`: 발표자 노트(`ppt/notesSlides/notesSlide*.xml`, `[loc: slide_<n>/notes]`) 추출 + `gridSpan` 보정.
  - `_normalize_spreadsheet()` / `_parse_xlsx_ooxml()`: 시트 상단 제목 배너 행 건너뛰기 + 상단 컨텍스트 텍스트 블록 보존.
  - **`extract_inline_metrics()` / `extract_inline_metrics_with_audit()` 전면 재설계**:
    - 숫자 경계 Lookbehind `(?<![0-9.,])`로 `4,040억원 → key='04', val='0억원'` 절단 버그 원천 제거.
    - **`validate_inline_metric()`**: 순수 숫자 키(`^\d+$`), 조사/전치사(`에서`, `으로`, `to`, `in`), 28자 초과·동사절 조각(`경우`, `완료해`, `상승으로`), 원문 비영(nonzero) 숫자의 `0` 오추출 전면 차단 및 거부 사유 코드 반환.
- `packages/parse_harness/parse_harness/parse_client.py`: `_ocr_lite_pdf_to_blocks()`의 줄 단위 `text` 파편을 문단·각주 경계 기준으로 병합해 3개 PDF 백엔드 간 블록 입도 통일.
- `packages/doc_normalize_tool/doc_normalize_tool/dual_track.py`:
  - `_extract_facts_from_grid()` Case B에서 `headers[0]` 외의 모든 비숫자 범주 컬럼(예: 고객사, 진행상태)을 `fact["attributes"]` 및 `exp`에 보존.
  - 연도 단위 `as_of` 폴백(`2026년`/`2026_` → `"2026"`) 및 `canonical_numeric_value`/`canonical_unit` 부여.
  - 구조적 B-청킹 `split_narrative_chunks(text, max_chars=600, overlap=80)` 및 `chunk_kind` (`"narrative" | "footnote" | "summary"`) 태깅, 거부 후보 `rejected_candidates` 반환.

### P0-W3: 4축 차원 온톨로지 스키마 & 규칙 엔진 (`rules.py`) · False `supersedes` 해결
- **신규 `packages/doc_ontology_tool/doc_ontology_tool/rules.py`**:
  - `EDGE_RULE_SPECS`: 모든 엣지(`has_metric`, `derived_from`, `caused_by`, `part_of`, `related_to`, `same_source_doc`, `supersedes`, `golden_hint`)의 허용 `(src_kind, dst_kind)`, 방향성, 기본 가중치, 홉 감쇠율, `requires_evidence_span`을 선행 선언하고 `validate_edge()` 및 `is_valid_concept_label()`로 위반 차단.
- `packages/doc_ontology_tool/doc_ontology_tool/schema.py`: `EdgeRelation`에 `"part_of"`, `EdgeOrigin`에 `"induced"` 추가(append-only), `FactDimensions` (`entity_scope`, `metric_concept`, `measure_type`, `as_of`) 정의.
- `packages/doc_ontology_tool/doc_ontology_tool/builder.py`:
  - **`decompose_fact_dimensions()`**: 4축 `(entity_scope, metric_concept, measure_type, as_of)` 분해 + **부분문자열 치환(`alias_key in low`) 폐지 → `raw_metric` 정확 일치(Exact Match)만 허용**.
  - **`supersedes` 그룹 키**: `(entity_scope, metric_concept, measure_type, as_of)` 4-튜플 적용 → 세부 사업부 매출이 전사 매출액으로 오병합되지 않고, 목표 수율이 실적 수율과 분리됨.
  - **Provisional Rollup Cascade**: 동일 잠정 문서의 전사 합계가 확정본에 의해 `supersedes`되고 나머지 세부 행도 모두 `provisional`이면, 세부 키를 훼손하지 않은 채 `rollup_stale=True` + `⚠️ [Pitfall]` 경고를 부여하고 문서 단위 `superseded_source_docs`에 `quarantine_reason="provisional_rollup_superseded"`로 등록 + `part_of` 엣지 연결.
  - **`related_to` Hairball 억제**: 엔티티명·분기·상태·단위 불용어 제외 후 `Jaccard >= 0.25` & 유의미 토큰 `>= 2`, 노드당 최대 `8`개(`max_related_per_node=8`) 상한.
  - **`golden_hint` 정화**: `superseded_ids` 대상 노드로는 `golden_hint` 생성 금지.
  - **5-튜플 `_authority_score()`**: `(status_rank, manifest_tag_rank, version_num, doc_date_num, table_over_inline_rank)`.

### P0-W4: B-경로 초안 격리, `FileInspectTool` 정상화, LLM 잠긴 표 검증, Ingest/KG Quality Gate
- `packages/doc_index_tool/doc_index_tool/index_db.py`: `prose_chunks`에 `is_superseded`·`chunk_kind` 컬럼 추가 + `mark_superseded_sources()` + `search_prose()`/`search_hybrid()`에 `excluded_source_docs` / `exclude_superseded=True` 적용.
- `packages/doc_ontology_tool/doc_ontology_tool/expander.py` & `packages/doc_insight_agent/doc_insight_agent/agentic/tools.py`: `BPathRagTool`과 `expander`에서 `superseded_source_docs` 소속 B-청크를 `superseded_b_chunks`로 완전 격리(**초안 유입 0%**).
- `packages/doc_insight_agent/doc_insight_agent/agentic/planner.py` & `executor.py`:
  - `fallback_grep` 발동 축소: 한국어 서술어·부사 불용어 확장 + `no_primary_evidence` / `grounded_missed` / 미등록 고유명사·스펙코드 존재 시에만 허용.
  - 스코어카드에 `primary_coverage_pass`, `fallback_used`, `fallback_gap_tokens`, `fidelity_pass` 분리 기록 + `kg_coverage_gap` 이벤트 발행.
- **신규 `packages/doc_insight_agent/doc_insight_agent/agentic/synthesizer.py`**:
  - 코드 렌더링 **잠긴 마크다운 표**와 LLM 서술을 물리 분리(라이브 LLM이 표를 건드릴 수 없음) + **`verify_answer_fidelity()`**로 LLM 생성 문장 내 수치·잠정치 누출 사후 검증(위반 시 결정론적 안전 폴백).
- **신규 `packages/doc_ontology_tool/doc_ontology_tool/quality_gate.py`** + `eval/batch_ingest.py`:
  - `ingest_kg_audit_{agent_id}.json` 자동 생성: `garbage_fact_count == 0`, `garbage_concept_count == 0`, `false_supersedes_count == 0`, `b_path_draft_leak_count == 0`, `golden_hint_to_superseded_count == 0`, `edge_schema_violations == 0`, `max_node_degree_ratio`.
- **신규 테스트**: `tests/test_p0_integrity_gates.py`, `tests/test_pages_bundle_export.py`.
- **P0 검증 커맨드**: `uv sync && uv run python -m pytest tests/ -ra && uv run ruff check packages apps eval tests`
- **P0 `Re-plan if`**: 기존 124개 테스트 중 쓰레기 키나 초안 B-청크 존재를 암묵적으로 가정해 깨지는 항목이 발견되거나, `max_related_per_node=8`이 `test_ontology_graph.py`의 2-hop 테이블 도달성을 저해할 경우.

---

## 2. Phase P1 상세 아키텍처 스펙 — 의도 프레임, 진짜 시맨틱/키군집 매칭, 가중치 탐색, 거절, Zero-Golden 자동 유도

> **해결 항목**: 진단 #1(진짜 벡터), #3(의도→키 군집 매칭·가중치 탐색·다중조건 Tabular), #4(Zero-Golden/Zero-YAML 유도 + 배치 합성 프로브), #8(#3 무응답 거절)

### P1-W1: 플러거블 시맨틱 임베딩 & 통합 벡터 인덱스
- **신규 `packages/doc_index_tool/doc_index_tool/embedder.py`**: `BaseEmbedder` 프로토콜 + 3종 구현(`LocalHashEmbedder` 기본 / `OpenAICompatibleEmbedder` / optional `FastEmbedLocalEmbedder` CPU ONNX) + `DIA_EMBEDDER` 팩토리.
- `packages/doc_index_tool/doc_index_tool/index_db.py`:
  - `index_meta` 테이블(`embedder_id`, `embedding_dim`) + `entity_vectors` 테이블(`concept_cluster`, `a_fact`, `a_table`까지 벡터 색인).
  - **모델/차원 불일치 가드**: 배치↔질의 임베더 불일치 시 침묵 0점 대신 경고 로깅 + BM25 안전 강등.
  - 메모리 내 행렬 캐시(갱신 카운터 기반 무효화)로 매 질의 전체 테이블 JSON 파싱 병목 제거.

### P1-W2: Query Semantic Frame 파서 & 사후 무응답 거절(Abstention) 게이트
- **신규 `packages/doc_insight_agent/doc_insight_agent/agentic/query_frame.py`**:
  - `parse_query_frame()` → `QueryFrame` (`intents[]`, `target_entities[]`, `target_metrics[]`, `time_scopes[]`, `measure_types[]`, `agg_op`, `sub_queries[]` via `decompose.py`, `strict_constraints`). 오프라인 결정론 파서 + 라이브 LLM `chat_json` 듀얼 지원.
  - **`evaluate_abstention(query_frame, accumulated)`**: **반드시 1차 KG+Vector 탐색 및 제한적 `fallback_grep` 1회 확인 이후, 최종 합성 직전에 실행** → `strict_constraints`(예: `2030년`, 미존재 공장명)에 일치하는 근거가 전 채널에서 0건이면 `abstained=True`, `stop_reason="no_matching_evidence"` 반환(무관 지표 덤프 0건, 동시에 미색인 추록 검색 보존).

### P1-W3: 키 군집 하이브리드 매칭(RRF) + 가중치/관계형 그래프 탐색 + 고도화 `TabularQueryTool`
- **신규 `packages/doc_ontology_tool/doc_ontology_tool/matcher.py`**:
  - `key_clusters` 테이블 영속화 + **3신호 RRF 매칭**(① Exact/Alias + ② BM25 on `key/exp/columns` + ③ `entity_vectors` Dense 코사인) + **채택/탈락 후보 전수 및 점수 분해(`{alias, bm25, dense, rrf}`)** 반환.
- `packages/doc_ontology_tool/doc_ontology_tool/graph_store.py` & `expander.py`:
  - **`weighted_traverse(seed_scores, max_hops, top_k_nodes, min_score, intent_boosts)`**:
    - 인접 리스트 1회 일괄 로드로 N+1 SQL 쿼리 제거.
    - `EDGE_RULE_SPECS` 관계별 가중치(`has_metric` 0.90, `derived_from`/`caused_by` 0.85, `part_of` 0.80, `golden_hint` 0.75, `same_source_doc` 0.55, `related_to` 0.30, `supersedes` 탐색 차단) + **허브 감쇠(`1 / sqrt(degree)`)** + 의도별 부스트(`causal_diagnosis` 시 `caused_by` 1.0, 단건 `fact_lookup` 시 `max_hops=1`, `top_k_nodes=12`).
  - `APathFactTool` 호출 시 `QueryFrame`의 `time_scopes`, `target_entities`, `measure_types` 필터 전달 → 단건 매출 질의가 **1 Hop, 방문 노드 ≤ 15/77, 2Q 가이던스 미혼입**으로 정밀 수렴.
- `packages/doc_insight_agent/doc_insight_agent/agentic/tools.py`: `TabularQueryTool.run()`에 다중 컬럼 필터(`filters`), 집계 연산(`sum`/`mean`/`min`/`max`/`count` via `derive.OPS`), 동적 `group_by`, 파라미터화 Read-Only SQLite 쿼리 지원 추가(기존 시그니처 100% 하위 호환).

### P1-W4: Zero-YAML/Zero-Golden 자동 온톨로지 유도 & 배치 합성 프로브
- **신규 `packages/doc_ontology_tool/doc_ontology_tool/inductor.py`**:
  - ① **교차언어·동의어 키 자동 클러스터링**: `(as_of, canonical_unit, numeric_value, prev_numeric_value)` 공출현 + 임베딩 유사도(≥ 0.78) + 선택적 LLM 정규화.
  - ② **문서 근거 기반 인과 트리플 추출**: 한/영 인과 단서 패턴 + 선택적 LLM 추출. **모든 유도 엣지에 `evidence_span = {source_doc, loc, quote}` 및 원문 Substring 검증기 강제(미근거 환각 엣지 0% 차단)**.
  - ③ **가산 롤업(`part_of`) 자동 유도**: 동일 문서 내 합산 관계 및 접두 엔티티 계층 자동 생성.
- **신규 `eval/synthetic_probes.py`**:
  - 6유형(단건, 3-Way 충돌, 인과 멀티홉, 대용량 표 집계, 각주, 미존재 거절) **실버 프로브 자동 생성**(정답 값·노드 ID·금지 값은 100% 결정론적 추출, LLM은 질문 패러프레이징에만 선택 사용) + 배치 직후 Pre-flight 도달성 감사(`preflight_coverage_{agent_id}.json`).
- **P1 정량 게이트**: 단건 질의 1 Hop / ≤ 15노드, 무응답 질의 `abstained == True`, Cold Start(YAML·골든셋 제거)에서 `caused_by >= 2`·교차언어 자동 병합·대표 질의 `fallback_used == False` 통과.
- **P1 `Re-plan if`**: `weighted_traverse` 컷오프로 멀티홉 질의에서 `a_table` 도달이 끊기거나, Cold Start 값 공출현 클러스터링에서 우연 일치 오병합이 발생할 경우.

---

## 3. Phase P2 상세 아키텍처 스펙 — 통합 영구 Trace/Lineage 저장소 + 5계층 종합 평가 하네스

> **해결 항목**: 진단 #5(RAGAS + 에이전틱·데이터·워크플로우·의도 평가), #7(1~5 전 과정 영구 기록 & 탈락 사유 추적)

### P2-W1: 통합 Trace & Lineage 저장소 (`TraceStore`)
- **신규 `packages/doc_insight_agent/doc_insight_agent/telemetry/trace_store.py`**:
  - SQLite WAL 5테이블(`traces.sqlite`):
    1. `ingest_runs`: `ingest_run_id`, `harness_version`, `kg_version`, `embedder_id`, `manifest_hash`, `quality_gate_json`.
    2. `query_traces`: `trace_id`, `session_id`, `ingest_run_id`, `harness_version`, `raw_query`, `query_frame_json`, `final_answer`, `abstained`, `stop_reason`, `total_latency_ms`, `llm_calls`, `eval_scores_json`, `feedback_json`.
    3. `trace_spans`: 홉·단계별(`query_frame`/`key_match`/`graph_traverse`/`tool_call`/`cross_check`/`synthesize`/`verify`) 입출력·지연시간·상태.
    4. **`candidate_decisions`**: **채택 + 탈락(`pruned`, `superseded`, `filtered_time`, `filtered_entity`, `filtered_acl`, `below_threshold`) 후보 전수 + 점수 분해 + `reason_code`**.
    5. `failure_signals`: `fallback_grep_triggered`, `numeric_verify_fail`, `low_eval_score`, `abstain_mismatch`, `user_thumbs_down`, `superseded_leak`.
- `apps/siga_chat/backend/server.py`: `GET /traces`, `GET /traces/{trace_id}`, `POST /traces/{trace_id}/feedback` 추가.

### P2-W2: 5계층 종합 평가 하네스 (`ATON-Eval`) & 3-Way 벤치마크
- **신규 `eval/metrics/` (`l1_ingest.py`, `l2_matching.py`, `l3_retrieval.py`, `l4_trajectory.py`, `l5_answer.py`) + `eval/eval_harness.py`**:
  - **L1 (Ingest/KG)**: `extraction_recall`, `garbage_rate`, `false_supersedes_rate`, `b_draft_leak_rate`, `hub_degree_max_ratio`.
  - **L2 (Intent/Key Match)**: `intent_f1`, `time_scope_acc`, `entity_acc`, `cluster_recall_at_k`, `derived_kw_precision`.
  - **L3 (Grounded Retrieval)**: `gold_node_recall_at_k`, `gold_chunk_recall_at_k`, `mrr`, `superseded_contamination_rate`, `primary_hit_rate`, `fallback_dependence_rate`.
  - **L4 (Agentic Trajectory)**: `tool_selection_f1`, `tool_arg_acc`, `hop_efficiency`, `rehop_precision`, `latency_ms`.
  - **L5 (Answer Quality)**: 결정론적 Verifier(`numeric_exactness`, `citation_grounding_rate`, `forbidden_leak_rate`, `abstention_f1`) + **RAGAS 4축**(`faithfulness`, `answer_relevancy`, `context_precision`, `context_recall` — 오프라인 프록시 / 라이브 LLM-Judge·`ragas` 어댑터).
- `packages/doc_insight_agent/doc_insight_agent/agentic/executor.py` & `tools.py`: 하드코딩된 `cross_check_pass=True`·`phase_pass=True`·`period_errors=0` 제거 → 실측 기반 v2 스코어카드 전환.
- **신규 `eval/benchmarks/neovolt_eval_suite.json` (24건, 3-Way Split)**: `dev_replay`(8건) / **불변 `held_out_regression`(12건 — 개선 에이전트 열람 금지)** / `adversarial_negative`(4건).
- **P2 정량 게이트**: `superseded_contamination_rate == 0.0`, `forbidden_leak_rate == 0.0`, `numeric_exactness >= 0.95`, `abstention_f1 >= 0.90`, `primary_hit_rate >= 0.85`, `traces.sqlite` 전 계층·탈락 후보 영구 저장 검증.
- **P2 `Re-plan if`**: 스코어카드 엄격화 후 기존 테스트 시나리오에서 시점 파싱 불일치로 `period_errors > 0`가 다수 발생할 경우.

---

## 4. Phase P3 상세 아키텍처 스펙 — Harness² 2-Tier 재귀 개선, 메타 도구 5종, 운영성, Lakehouse 브리지

> **해결 항목**: 진단 #6(Harness² 2-Tier 재귀 개선), #7(메타 도구 5종), #8(#4 증분, #5 ACL/프롬프트인젝션, #6 멀티턴, #7 True SSE, #8 Databricks SE Lakehouse 브리지)

### P3-W1: Editable Harness Registry & Tier 1 온라인 Task-Level Recursion (`Propose–Probe–Compose`)
- **신규 `packages/doc_insight_agent/doc_insight_agent/harness/registry.py`**: 불변 기준선 `H_0` + 버전 관리·Diff·원클릭 롤백 가능한 `HarnessSpec` (`extractor_rules`, `ontology_rules`, `alias_clusters`, `caveat_memory`, `planner_policy`, `synthesis_prompts`).
- **신규 `packages/doc_insight_agent/doc_insight_agent/harness/task_recursion.py`**: Verifier 실패 시 읽기 전용 예산(`MAX_TASK_RECURSION=2`) 내 **Propose**(대조 전략 2~3안) → **Probe**(격리 읽기 실행) → **Compose**(Verifier 최고안 합성 + `TraceStore` 대조 기록).

### P3-W2: Tier 2 오프라인 Harnessing-Level Recursion & 메타 에이전틱 도구 5종 + 회귀 게이트
- **신규 `packages/doc_insight_agent/doc_insight_agent/harness/meta_tools.py`** *(런타임 `agentic/tools.py`와 물리 격리)*:
  1. `TraceInspectTool`: `trace_id` 전 단계 스팬·점수·탈락 후보 조회.
  2. `FailureLocalizerTool`: 6계층 역추적(`normalized_docs` → `a_path/b_chunks` → `ontology` → `key_matcher` → `planner/tool` → `synthesizer`)으로 근본원인 계층 및 `failure_code` 귀속.
  3. `HarnessPatchProposerTool`: `RootCauseReport` + `ImprovementLibrary` 과거 교훈 기반 최소 블라스트 반경 패치 생성(단일 사이클 크기 정규화 + Zero-Core-Pollution 자동 검사).
  4. `ContrastiveReplayTool`: 격리 샌드박스에 `H_base + patch` 마운트 후 실패 트레이스 재실행 및 Before/After L1~L5 Diff 산출.
  5. `RegressionGateTool`: Failure Replay Set + **불변 Held-Out Regression Suite** + T1/T3/T4/Zero-Core-Pollution 일괄 검증 → **Target 개선 > 0 AND Held-out 회귀 == 0**일 때만 승격(`promoted`), 1건이라도 회귀 시 자동 기각(`rejected_regression`).
- **신규 `packages/doc_insight_agent/doc_insight_agent/harness/improver.py` & `eval/run_recursive_improve.py`**: `ImprovementLibrary`(`improvement_lessons` 테이블)에 증거 기반 교훈을 누적하는 Continual Improvement 루프 CLI.

### P3-W3: 엔터프라이즈 운영성 — 증분 Ingest, ACL Pre-Filter, 인젝션 방어, 멀티턴, True Async SSE
- **증분 Ingest (`batch_ingest.py`, `graph_store.py`, `index_db.py`)**: `file_state` 해시 비교로 추가/수정/삭제 문서의 노드·엣지·청크만 선택 갱신 + 영향 그룹 `supersedes` 재계산(`--rebuild`와 완전 동등성 테스트).
- **ACL Pre-Filtering & 간접 프롬프트 인젝션 방어**: `acl_groups` 메타데이터 + `user_groups` 기반 **검색 전(Pre-filter)** 격리(그래프·벡터·Tabular·FileInspect 전 채널 적용) + `synthesizer.py`의 `sanitize_untrusted_excerpt()` 및 `<evidence_data>` 경계 격리.
- **멀티턴 세션 (`apps/siga_chat/backend/session_store.py` + `server.py`)**: `ChatRequest`에 `session_id`, `user_groups` 추가, 직전 턴 엔티티/시점/배제 초안을 `QueryFrame`에 연계해 지시어 해소.
- **True Async SSE (`apps/siga_chat/backend/graph.py`)**: 동기 `captured` 버퍼 제거 → 워커 스레드 + `queue.Queue` 기반 실시간 이벤트 스트리밍.

### P3-W4: 정형↔비정형 Lakehouse 브리지 (Databricks / 글로벌 SE 포지셔닝 증명)
- **신규 `packages/doc_insight_agent/doc_insight_agent/bridge/reconciler.py`**: RDB/CSV 집계치 vs 비정형 보고서 확정치를 `derive.OPS`로 대조(`exact_match` / `within_tolerance` / `explained_by_caveat` / `reconciliation_alert`).
- **신규 `packages/doc_insight_agent/doc_insight_agent/bridge/catalog_export.py`**: 확정 A-팩트·키 군집·`supersedes` 리니지·`data_caveats`를 Unity Catalog / OpenLineage 호환 JSON + CSV/Parquet(`certified_unstructured_metrics`, `document_lineage_edges`, `data_caveat_registry`)로 내보내는 Export Bridge + 안전한 Read-Only ANSI Metric SQL 빌더(`build_safe_metric_sql()`).
- **GitHub Pages 번들 최종 동기화 (`eval/export_pages_bundle.py`)**: `ingest_kg_audit`, `eval_summary`, `reconciliation_preview`, `improvement_lessons` append-only 추가.
- **P3 `Re-plan if`**: `SIGAGraph.stream()` 스레드 전환 시 FastAPI 비동기 테스트에서 이벤트 순서 역전/데드락이 발생하거나, 증분 Ingest 그래프가 풀 리빌드와 불일치할 경우.

---

## 5. 8대 진단 항목 최종 충족도 평가 및 반복 강화 결과 (Step 3 ↔ Step 4 수렴)

### 적대적 자가 감사 2회차에서 사전 색출·보완한 7대 결함
1. **XLSX 다중 속성 유실 & 단위 불일치**(수주 트래커 고객사 컬럼 누락, `1.2조원` vs `12,000억원`) → `P0-W2`에 `attributes` 보존·`shared_doc_kit.units` 정규화·연도 `as_of` 폴백 반영.
2. **Abstention vs `fallback_grep` 순서 충돌**(거절 게이트가 먼저 돌면 미색인 추록 검색 파손) → `P1-W2`에서 **1차 검색 → 제한적 `fallback_grep` 1회 → 사후 `evaluate_abstention()`** 순서 확정.
3. **False `supersedes` 정화 시 잠정 집계 엑셀 문서 격리 테스트 충돌** → `P0-W3`에 **Provisional Rollup Cascade** 도입(세부 키 보존 + 문서 잠정 격리 + `part_of` 동시 충족).
4. **배치↔질의 임베딩 모델 변경 시 침묵 0점 반환** → `P1-W1`에 `index_meta` 차원/모델 ID 검증 + 안전 BM25 강등 추가.
5. **Zero-Golden 자동 유도 & 합성 프로브의 LLM 환각 위험** → `P1-W4`에 **결정론적 Evidence-Span Substring 검증기** + **정답 값 100% 결정론적 추출** 강제.
6. **Harness² 자기수정의 과적합·회귀 위험** → `P2-W2`/`P3-W2`에 **3-Way Split(불변 Held-out 분리)** + 블라스트 반경 정규화 + 불변 기준선 `H_0` 롤백 스택 강제.
7. **`ocr-lite` 줄 단위 파편화 & Pages 번들 파손 위험** → `P0-W2` 문단 병합 통일 + `P0-W4` `test_pages_bundle_export.py` 추가.

### 최종 8대 항목 충족도 매트릭스 (수렴 완료)

| 진단 항목 | 대응 웨이브 | 잔여 보완점 | 충족도 |
|---|---|---|---|
| **1. 원천→AI-ready(KG/벡터) 재구성·규칙·검증** | P0-W2/W3/W4, P1-W1 | 없음 | **100%** |
| **2. 폴백 파일시스템 검색의 핵심 기능 은폐 해소** | P0-W4, P1-W2 | 없음 | **100%** |
| **3. 질의 의도 → 데이터명(키값) 군집 매칭 알고리즘** | P1-W1/W2/W3 | 없음 | **100%** |
| **4. 골든셋 부족 시 배치 대비책** | P1-W4 | 없음 | **100%** |
| **5. 답변 평가 기준 (RAGAS + 에이전틱/데이터/워크플로우/의도)** | P2-W2 | 없음 | **100%** |
| **6. 실패 원인 추적 & Harness²형 2-Tier 재귀 개선** | P3-W1/W2 | 없음 | **100%** |
| **7. 1~5 통합 기록(Trace/Lineage) + 메타 개선 도구 5종** | P2-W1, P3-W2 | 없음 | **100%** |
| **8. 추가 사각지대 8종 (누출·LLM표·거절·증분·ACL·멀티턴·SSE/패키징·Lakehouse 브리지)** | P0-W1/W4, P1-W2, P3-W3/W4 | 없음 | **100%** |

---

## 6. Phase P4 (v3.1) 3rd-Party Audit Closure Spec & Verified Scorecard

제3자 감사에서 도출된 **A(원문 대비 누락/축소 4건) · B(착시·단절 4건) · C(엔터프라이즈 사각지대 3건)** 보완 결과를 실제 측정치와 함께 기록한다.

### 6.1 주요 보완 아키텍처
1. **범용 파일 인제스트 (`PARSER_VERSION = "4"`)**: `utf-8-sig → utf-8 → cp949 → euc-kr → latin-1` 자동 인코딩 감지, `.hwpx`/`.hwp`/`.xls`, 구조화 `.json`/`.jsonl`, `.eml`, 단독 이미지 OCR(`rapidocr_onnxruntime` 지연 로딩), 경로 탈출 차단 `.zip`(depth ≤ 1, max 25), PPTX `chart*.xml` & alt-text, DOCX `wp:docPr` alt-text 지원.
2. **비정형·정성 문서 온톨로지 (`clause` 스키마)**: `NodeKind += "clause"`, `EdgeRelation += {"defines_rule", "has_exception", "applies_to"}`. `dual_track.py`의 `extract_qualitative_clauses()` 및 `inductor.py`의 `_induce_qualitative_relations()`(`verify_evidence_span()` 검증)로 수치가 0개인 규정 문서에서도 연결 KG 구축 및 `fallback_grep` 없는 질의 응답 달성.
3. **선언형 규칙 & 무손실 KG/벡터 품질 게이트**: `extractor_rules`, `ontology_rules`, `synthesizer_policy`를 런타임 및 배치 경로에 실제 배선. `quality_gate.py`가 `source_numeric_recall`, `source_section_coverage`, `vector_self_retrieval_recall`, `embedding_collapse_rate`, `chunk_boundary_integrity`, `graph_collapse`를 실측 산출. `batch_ingest.py` 기본값 `run_preflight=True`.
4. **의미 확장 & 복합 에이전틱 워크플로우**: `query_frame.py`에 `derived_query_concepts` 및 한·영 `expand_query_concepts()` 추가. `matcher.py`에 비지도 동의 키 군집화 `cluster_synonymous_keys()` 및 `clause` 엔티티 벡터 색인 통합. `executor.py`에서 `sub_queries` Map-Reduce(최대 3개 분기 병합, `sub_query_branch` 스팬) 및 `TabularQueryTool.join_tables()` 지원. `planner.py`에 스키마 검증 기반 LLM 멀티 툴 플래닝 배선.
5. **무부풀림(Uninflated) 평가 체계**: `l1_ingest.py`, `l2_matching.py`, `l3_retrieval.py`, `l4_trajectory.py`의 가짜 `1.0` 반환을 모두 `None`으로 제거하고 `eval_harness.py`에 `_mean_non_null()` 및 `measured_counts`, `tool_selection_f1_gte: 0.80` 게이트 도입. `neovolt_eval_suite.json` v3.1 전 24문항에 정직한 `expected_tools`/`expected_intents` 주석 부여 및 `allow_fallback_grep: true` 크러치 전면 제거(0건).
6. **Tier 2 L1 재적재 폐루프 & HITL 거버넌스**: `ContrastiveReplayTool`이 `extractor_rules`/`ontology_rules` 패치 시 격리 임시 디렉터리에서 재인제스트(`reingested`, `l1_diff`) 수행. `RecursiveImprovementAgent` 다중 가설 루프 및 `GovernanceStore`(`governance_proposals`, `pinned_edges`) + FastAPI `/governance/*` 승인 큐 구현.
7. **스케일 · 보안 · 원문 줄번호 점프**: `VectorBackend` 프로토콜(`SQLiteLinearVectorBackend`, `HNSWVectorBackend`, `ExternalVectorSearchAdapter`), `IndexDB` 연동, `apps/siga_chat/backend/security.py`(JWT/Bearer ACL 해석, 한국형 PII 마스킹, 비용 추정), `TraceStore` 토큰/비용/PII 컬럼 마이그레이션, `GET /corpus/source/{source_doc}`(manifest ACL 403 검증 + 줄번호 슬라이싱).

### 6.2 NeoVolt 실측 스코어카드 (무부풀림 `H0`, `neovolt_v3_24`)
- **Batch Summary**: 원본 9파일 · A 팩트 25건 · 테이블 2건(120행) · B 청크 7건 · 조항(`clause`) 1건 · 노드 75개 · 엣지 323개(`supersedes` 5건, `part_of` 8건) · 거부 후보 13건 · Caveat 11건 · 자동 Preflight **6/6 통과 (`1.0`)**.
- **L1 Ingest & KG/Vector Audit (`gate_pass: true`)**:
  - `source_numeric_recall`: `0.9565`
  - `source_section_coverage`: `1.0`
  - `vector_self_retrieval_recall`: `1.0`
  - `embedding_collapse_rate`: `0.0959` (`LocalHashEmbedder` 실측 해시 충돌률)
  - `chunk_boundary_integrity`: `1.0`
  - `graph_collapse`: `false`
  - `garbage_rate`: `0.0` / `false_supersedes_rate`: `0.0` / `b_draft_leak_rate`: `0.0` / `hub_degree_max_ratio`: `0.347`
- **6대 릴리스 게이트 (`gates_pass: true`)**:
  - `superseded_contamination_rate`: `0.0` (`== 0.0`)
  - `forbidden_leak_rate`: `0.0` (`== 0.0`)
  - `numeric_exactness`: `1.0` (`>= 0.95`, 24/24)
  - `abstention_f1`: `1.0` (`>= 0.90`, 24/24)
  - `primary_hit_rate`: `1.0` (`>= 0.85`, 24/24)
  - `tool_selection_f1`: `0.9106` (`>= 0.80`, 24/24)
- **3-Way Split 주요 지표 (무부풀림 실측치)**:
  - `dev_replay` (8건): `numeric_exactness=1.0`, `fallback_dependence_rate=0.0`, `tool_selection_f1=0.9331`, `mrr=1.0`, `latency_ms=90.25`
  - `held_out_regression` (12건): `numeric_exactness=1.0`, `fallback_dependence_rate=0.0`, `tool_selection_f1=0.8992`, `mrr=0.7188`, `latency_ms=103.53`
  - `adversarial_negative` (4건): `abstention_f1=1.0`, `cluster_recall_at_k=null` (`measured=0`), `fallback_dependence_rate=0.5`, `latency_ms=38.02`
- **Lakehouse Reconciliation Preview**: `total_checked=1`, `exact_match=1` (울산2공장 2026Q1 수율 `84.5% == 84.5%`, `delta=0.0`), `superseded_audit_count=5`.


---

## 7. v3.1 Showcase Dataset, Real UI Visual Architecture & GitHub Pages Interactive Spec

1. **Synthetic Showcase Pack (`eval/fixtures/v31_showcase/`)** — Core 9 files under `eval/fixtures/neovolt/` remain strictly immutable (`tests/test_p3_harness_and_enterprise.py`). Supplementary fixtures isolate all v3.1 demonstrations:
   - `정보보안_사고대응_및_원격근무_규정.md` + `policy_manifest.json`: Zero-number policy corpus cold-starting **3 clauses · 11 nodes · 27 edges** with `fallback_used=false`.
   - `plant_production.csv` (60r) & `plant_capacity.csv` (60r) + `join_manifest.json`: Multi-table auto-join verification (`matched_rows=720`, distinct schemas joined; identical CSV/SQLite mirrors skipped).
   - `exec_board_memo.md`: Synthetic Korean PII (`phone`, `email`, `card`, `kr_rrn`) and ACL policy check (`finance_exec → 200`, `guest → 403`).
   - `generate_universal_format_pack(target_dir)`: Ephemerally constructs **8 universal formats** (CP949 CSV, JSON, JSONL, HWPX, EML, traversal-guarded ZIP blocking `../evil.txt`, stdlib OOXML PPTX with `chart*.xml` + alt-text, TSV `.xls`) inside `tmp_dir` without committing `.pptx` binaries.
   - Playbooks: `playbooks/v31_showcase.md` & `playbooks/v31_showcase.pipeline.yaml`, registered as tenant `"v31_showcase"` in `apps/siga_chat/agents_registry.py`.

2. **Real FastAPI UI Visual Architecture (`apps/siga_chat/frontend/`)** — Five live 1440×900 (1.5x HiDPI) screenshots captured in headless Chrome (`docs/assets/ui_01~05.png`):
   - `ui_01_multihop_kg_workflow.png`: QueryFrame intent/time pills, real nested `scores.rrf` (`A / B / D`) bars, uncluttered SVG KG subgraph, `TabularQueryTool`, and `grounded_read`.
   - `ui_02_subqueries_mapreduce.png`: Composite query decomposition, citation jump chips, trace cost/latency footer, feedback buttons, and live Workflow DAG (`QueryFrame & Planner → Hop 1 → Hop 2`).
   - `ui_03_source_linejump_modal.png`: `GET /corpus/source/{source_doc}` line-jump modal highlighting `L7–L10` (`[각주 1]` UL9540A · `[각주 2]` KomatsuTech).
   - `ui_04_policy_clause_kg.png`: `v31_showcase` Clause KG (`CL:4`) with Korean PII redaction enabled.
   - `ui_05_hitl_governance_pii.png`: Locked Markdown table (`매출액` + `당기순이익`), Scorecard (`PASS`, `fallback_used=FALSE`), PII redaction (`2건`), and HITL Governance queue (`PENDING` `[승인][반려]`).

3. **Modular GitHub Pages v3.1 (`docs/index.html`, `docs/en/index.html`, `docs/js/aton_pages_v31.js`)**:
   - Consumes `docs/data/neovolt_runtime_bundle.js` (20 original keys + `v31_showcase` 7-block extension) with zero hardcoded mock JSON.
   - 3-Tab Workspace: **(1)** 6-Stage Before→Mechanism→After batch transforms + 12-tab raw source inspector + 6-tab artifact explorer (raw logs tucked in `<details>`), **(2)** 10 unified 4-block scenarios + 12-preset interactive client-side sandbox with Korean PII toggle & line-jump modal, **(3)** 5 live FastAPI UI captures gallery.
   - `#v31-dashboard` promoted above Architecture & Quick Start showing uninflated 24/24 release gates, split metrics, L1 audit telemetry, preflight probes, RDB reconciliation, and live Harness² HITL transition (`H0 → H1 pending_approval → approved`).
