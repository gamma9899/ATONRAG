window.ATON_RUNTIME_BUNDLE = {
  "agent_id": "neovolt",
  "runtime_version": "v3.1",
  "entity": "네오볼트",
  "playbook": {
    "concept_expansions": {
      "재무성과": [
        "매출액",
        "영업이익",
        "당기순이익",
        "영업이익률",
        "전분기"
      ],
      "재무제표": [
        "매출액",
        "영업이익",
        "당기순이익",
        "제조원가"
      ],
      "수익성": [
        "영업이익",
        "영업이익률",
        "제조원가",
        "리튬 단가",
        "울산2공장 수율",
        "수율"
      ],
      "매출액": [
        "매출",
        "EV셀",
        "ESS",
        "매출 가이던스",
        "전분기"
      ],
      "영업이익": [
        "영업이익률",
        "리튬 단가",
        "울산2공장 수율",
        "제조원가"
      ],
      "당기순이익": [
        "영업이익",
        "영업이익률",
        "매출액"
      ],
      "원가": [
        "리튬 단가",
        "제조원가",
        "울산2공장 수율",
        "불량률",
        "LTA"
      ],
      "생산": [
        "울산2공장 수율",
        "울산1공장",
        "청주공장",
        "수율",
        "불량률",
        "생산라인"
      ],
      "수율": [
        "울산2공장 수율",
        "울산1공장",
        "청주공장",
        "불량률",
        "제조원가",
        "생산라인"
      ],
      "불량률": [
        "수율",
        "울산2공장 수율",
        "청주공장",
        "생산라인"
      ],
      "청주공장": [
        "수율",
        "불량률",
        "생산라인",
        "울산1공장",
        "울산2공장"
      ],
      "울산1공장": [
        "수율",
        "불량률",
        "생산라인",
        "울산2공장"
      ],
      "울산2공장": [
        "울산2공장 수율",
        "수율",
        "불량률",
        "제조원가",
        "울산2공장 목표 수율"
      ],
      "수주": [
        "북미 EV셀 3세대",
        "ApexAuto",
        "EuroGrid",
        "매출 가이던스",
        "리스크"
      ],
      "가이던스": [
        "매출 가이던스",
        "목표 영업이익률",
        "울산2공장 목표 수율",
        "연간 CAPEX"
      ],
      "리스크": [
        "ApexAuto",
        "리튬 단가",
        "울산2공장 수율",
        "수주"
      ],
      "전략": [
        "매출 가이던스",
        "목표 영업이익률",
        "연간 CAPEX",
        "리튬 단가"
      ],
      "CAPEX": [
        "연간 CAPEX",
        "울산2공장 목표 수율",
        "매출 가이던스"
      ]
    },
    "aliases": {
      "매출액": [
        "매출",
        "총매출",
        "revenue",
        "sales"
      ],
      "영업이익": [
        "영업익",
        "operating profit",
        "op"
      ],
      "당기순이익": [
        "순이익",
        "net income"
      ],
      "리튬 단가": [
        "lithium price",
        "리튬 가격",
        "원자재 단가",
        "원재료 단가"
      ],
      "울산2공장 수율": [
        "ulsan plant 2 yield",
        "울산 2공장 수율",
        "공장 수율",
        "수율",
        "yield_pct"
      ],
      "청주공장": [
        "청주 공장",
        "청주 라인"
      ],
      "울산1공장": [
        "울산 1공장"
      ],
      "ApexAuto": [
        "북미 고객사",
        "북미 완성차",
        "에이펙스오토"
      ],
      "매출 가이던스": [
        "2분기 가이던스",
        "2분기 매출",
        "가이던스"
      ],
      "연간 CAPEX": [
        "capex",
        "설비투자"
      ]
    },
    "causal_hints": [
      {
        "effect": "수익성",
        "causes": [
          "리튬 단가",
          "울산2공장 수율",
          "제조원가"
        ]
      },
      {
        "effect": "영업이익",
        "causes": [
          "리튬 단가",
          "울산2공장 수율",
          "제조원가"
        ]
      },
      {
        "effect": "제조원가",
        "causes": [
          "리튬 단가",
          "울산2공장 수율"
        ]
      },
      {
        "effect": "매출 가이던스",
        "causes": [
          "ApexAuto",
          "울산2공장 목표 수율",
          "연간 CAPEX"
        ]
      }
    ]
  },
  "tool_registry": [
    {
      "tool_id": "OntologyExpandTool",
      "trigger": "2차 4축 온톨로지 & 품질 게이트 통과 시 등록",
      "role": "4축(entity_scope·metric_concept·measure_type·as_of) 그래프 · part_of · 상한 제한 related_to 탐색 및 excluded_source_docs 격리"
    },
    {
      "tool_id": "APathFactTool",
      "trigger": "A 경로 정제 JSON(단위 정규화·attributes+exp) 적재 시 등록",
      "role": "정확 4축 supersedes 확정본 선별 · rollup_stale 세목 격리 · 단위 정규화(1.2조원↔12,000억원) · 범주형 attributes 조회"
    },
    {
      "tool_id": "BPathRagTool",
      "trigger": "B 경로 IndexDB(is_superseded·chunk_kind) 색인 시 등록",
      "role": "SQL 레벨 is_superseded=0 및 excluded_source_docs 차단 기반 BM25+벡터 검색(초안 누수 0건)"
    },
    {
      "tool_id": "TabularQueryTool",
      "trigger": "50행 초과 대용량 테이블(table_meta) 감지 시 등록",
      "role": "CSV / SQLite RDB 120행 대상 Read-Only 실시간 조건 필터링 및 분기·공장별 집계"
    },
    {
      "tool_id": "CrossCheckTool",
      "trigger": "파이프라인 검증 및 충실도 가드 로드 시 활성화",
      "role": "A↔B 교차 검증 · Python derive.OPS 무LLM 연산 · 코드 잠금 마크다운 표 및 verify_answer_fidelity() LLM 변조 차단"
    },
    {
      "tool_id": "FileInspectTool",
      "trigger": "정규화 원문 미러(normalized_docs/) 생성 시 등록",
      "role": "검증 미러 각주 정독(grounded_read) 및 디마스킹 fallback_grep(미등록 롱테일 시 kg_coverage_gap 이벤트 방출)"
    }
  ],
  "a_facts": [
    {
      "node_id": "A-7eb28d27",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_1/table_1",
      "key": "매출액",
      "value": "4,250억원",
      "numeric_value": 4250.0,
      "unit": "억원",
      "canonical_numeric_value": 4250.0,
      "canonical_unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "4,040억원",
      "prev_numeric_value": 4040.0,
      "prev_as_of": "2025Q4",
      "tags": [
        "authoritative_report",
        "pptx"
      ],
      "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-5a6b641c",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_1/table_1",
      "key": "영업이익",
      "value": "340억원",
      "numeric_value": 340.0,
      "unit": "억원",
      "canonical_numeric_value": 340.0,
      "canonical_unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "410억원",
      "prev_numeric_value": 410.0,
      "prev_as_of": "2025Q4",
      "tags": [
        "authoritative_report",
        "pptx"
      ],
      "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-5095348a",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_1/table_1",
      "key": "당기순이익",
      "value": "255억원",
      "numeric_value": 255.0,
      "unit": "억원",
      "canonical_numeric_value": 255.0,
      "canonical_unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "310억원",
      "prev_numeric_value": 310.0,
      "prev_as_of": "2025Q4",
      "tags": [
        "authoritative_report",
        "pptx"
      ],
      "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-INL-ccc48f12",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "key": "리튬 원재료 매입 단가 상승",
      "value": "+18.0%",
      "numeric_value": 18.0,
      "unit": "%",
      "canonical_numeric_value": 18.0,
      "canonical_unit": "%",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "authoritative_report",
        "pptx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 확정 리튬 원재료 매입 단가 상승: +18.0% — 리튬 원재료 매입 단가 상승: +18.0% [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
      "acl_groups": []
    },
    {
      "node_id": "A-ae09208d",
      "record_type": "fact",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
      "loc": "sheet_1:매출집계_잠정",
      "key": "EV셀 매출",
      "value": "2720",
      "numeric_value": 2720.0,
      "unit": "억원",
      "canonical_numeric_value": 2720.0,
      "canonical_unit": "억원",
      "as_of": "2026Q1",
      "status": "provisional",
      "entity": "네오볼트",
      "attributes": {
        "상태": "잠정"
      },
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "provisional_sheet",
        "xlsx"
      ],
      "exp": "네오볼트 2026Q1 잠정 EV셀 매출: 2720억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
      "acl_groups": []
    },
    {
      "node_id": "A-b3667550",
      "record_type": "fact",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
      "loc": "sheet_1:매출집계_잠정",
      "key": "ESS 매출",
      "value": "1400",
      "numeric_value": 1400.0,
      "unit": "억원",
      "canonical_numeric_value": 1400.0,
      "canonical_unit": "억원",
      "as_of": "2026Q1",
      "status": "provisional",
      "entity": "네오볼트",
      "attributes": {
        "상태": "잠정"
      },
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "provisional_sheet",
        "xlsx"
      ],
      "exp": "네오볼트 2026Q1 잠정 ESS 매출: 1400억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
      "acl_groups": []
    },
    {
      "node_id": "A-5d7c12a6",
      "record_type": "fact",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
      "loc": "sheet_1:매출집계_잠정",
      "key": "매출액",
      "value": "4120",
      "numeric_value": 4120.0,
      "unit": "억원",
      "canonical_numeric_value": 4120.0,
      "canonical_unit": "억원",
      "as_of": "2026Q1",
      "status": "provisional",
      "entity": "네오볼트",
      "attributes": {
        "상태": "잠정"
      },
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "provisional_sheet",
        "xlsx"
      ],
      "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
      "acl_groups": []
    },
    {
      "node_id": "A-d62b786c",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "key": "Lithium Price",
      "value": "14.75",
      "numeric_value": 14.75,
      "unit": "USD/kg",
      "canonical_numeric_value": 14.75,
      "canonical_unit": "USD/kg",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "12.5",
      "prev_numeric_value": 12.5,
      "prev_as_of": "2025Q4",
      "tags": [
        "cost_issue_report",
        "pdf"
      ],
      "exp": "네오볼트 2026Q1 일반 Lithium Price: 14.75USD/kg (비교 기준 2025Q4: 12.5) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
      "acl_groups": []
    },
    {
      "node_id": "A-49d65618",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "key": "Ulsan Plant 2 Yield",
      "value": "84.5",
      "numeric_value": 84.5,
      "unit": "%",
      "canonical_numeric_value": 84.5,
      "canonical_unit": "%",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "91.2",
      "prev_numeric_value": 91.2,
      "prev_as_of": "2025Q4",
      "tags": [
        "cost_issue_report",
        "pdf"
      ],
      "exp": "네오볼트 2026Q1 일반 Ulsan Plant 2 Yield: 84.5% (비교 기준 2025Q4: 91.2) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
      "acl_groups": []
    },
    {
      "node_id": "A-INL-270818c0",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "key": "Lithium Price surge",
      "value": "+18.0%",
      "numeric_value": 18.0,
      "unit": "%",
      "canonical_numeric_value": 18.0,
      "canonical_unit": "%",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "cost_issue_report",
        "pdf",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 일반 Lithium Price surge: +18.0% — Lithium Price surge: +18.0% [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
      "acl_groups": []
    },
    {
      "node_id": "A-dabde938",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
      "loc": "table_1",
      "key": "리튬 단가",
      "value": "14.75 USD/kg",
      "numeric_value": 14.75,
      "unit": "USD/kg",
      "canonical_numeric_value": 14.75,
      "canonical_unit": "USD/kg",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "12.5 USD/kg",
      "prev_numeric_value": 12.5,
      "prev_as_of": "2025Q4",
      "tags": [
        "cost_issue_note",
        "docx"
      ],
      "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-8b53f458",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
      "loc": "table_1",
      "key": "울산2공장 수율",
      "value": "84.5%",
      "numeric_value": 84.5,
      "unit": "%",
      "canonical_numeric_value": 84.5,
      "canonical_unit": "%",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "91.2%",
      "prev_numeric_value": 91.2,
      "prev_as_of": "2025Q4",
      "tags": [
        "cost_issue_note",
        "docx"
      ],
      "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-INL-899bc834",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "key": "1분기 리튬 단가",
      "value": "12.5USD/kg",
      "numeric_value": 12.5,
      "unit": "USD/kg",
      "canonical_numeric_value": 12.5,
      "canonical_unit": "USD/kg",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "cost_issue_note",
        "docx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 일반 1분기 리튬 단가: 12.5USD/kg — 1분기 리튬 단가: 12.5USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-e1c12456",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
      "loc": "slide_1/table_1",
      "key": "매출액",
      "value": "4,180억원",
      "numeric_value": 4180.0,
      "unit": "억원",
      "canonical_numeric_value": 4180.0,
      "canonical_unit": "억원",
      "as_of": "2026Q1",
      "status": "provisional",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "4,040억원",
      "prev_numeric_value": 4040.0,
      "prev_as_of": "2025Q4",
      "tags": [
        "draft_report",
        "pptx"
      ],
      "exp": "네오볼트 2026Q1 잠정 매출액: 4,180억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-65d07ee7",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
      "loc": "slide_1/table_1",
      "key": "영업이익",
      "value": "370억원",
      "numeric_value": 370.0,
      "unit": "억원",
      "canonical_numeric_value": 370.0,
      "canonical_unit": "억원",
      "as_of": "2026Q1",
      "status": "provisional",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "410억원",
      "prev_numeric_value": 410.0,
      "prev_as_of": "2025Q4",
      "tags": [
        "draft_report",
        "pptx"
      ],
      "exp": "네오볼트 2026Q1 잠정 영업이익: 370억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-e046d4a1",
      "record_type": "fact",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "table_1",
      "key": "매출 가이던스",
      "value": "4,600억원",
      "numeric_value": 4600.0,
      "unit": "억원",
      "canonical_numeric_value": 4600.0,
      "canonical_unit": "억원",
      "as_of": "2026Q2",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "4,250억원",
      "prev_numeric_value": 4250.0,
      "prev_as_of": "2026Q1",
      "tags": [
        "strategy_note",
        "docx"
      ],
      "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-057e5f16",
      "record_type": "fact",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "table_1",
      "key": "목표 영업이익률",
      "value": "10.5%",
      "numeric_value": 10.5,
      "unit": "%",
      "canonical_numeric_value": 10.5,
      "canonical_unit": "%",
      "as_of": "2026Q2",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "8.0%",
      "prev_numeric_value": 8.0,
      "prev_as_of": "2026Q1",
      "tags": [
        "strategy_note",
        "docx"
      ],
      "exp": "네오볼트 2026Q2 확정 목표 영업이익률: 10.5% (비교 기준 2026Q1: 8.0%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-6b154609",
      "record_type": "fact",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "table_1",
      "key": "울산2공장 목표 수율",
      "value": "91.0%",
      "numeric_value": 91.0,
      "unit": "%",
      "canonical_numeric_value": 91.0,
      "canonical_unit": "%",
      "as_of": "2026Q2",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "84.5%",
      "prev_numeric_value": 84.5,
      "prev_as_of": "2026Q1",
      "tags": [
        "strategy_note",
        "docx"
      ],
      "exp": "네오볼트 2026Q2 확정 울산2공장 목표 수율: 91.0% (비교 기준 2026Q1: 84.5%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-11c6929f",
      "record_type": "fact",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "table_1",
      "key": "연간 CAPEX",
      "value": "3,800억원",
      "numeric_value": 3800.0,
      "unit": "억원",
      "canonical_numeric_value": 3800.0,
      "canonical_unit": "억원",
      "as_of": "2026Q2",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": "920억원",
      "prev_numeric_value": 920.0,
      "prev_as_of": "2026Q1",
      "tags": [
        "strategy_note",
        "docx"
      ],
      "exp": "네오볼트 2026Q2 확정 연간 CAPEX: 3,800억원 (비교 기준 2026Q1: 920억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-INL-1cbd29d9",
      "record_type": "fact",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "section_1",
      "key": "북미 완성차 고객사 ApexAuto",
      "value": "1.2조원",
      "numeric_value": 1.2,
      "unit": "조원",
      "canonical_numeric_value": 12000.0,
      "canonical_unit": "억원",
      "as_of": "2026Q2",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "strategy_note",
        "docx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q2 확정 북미 완성차 고객사 ApexAuto: 1.2조원 — 북미 완성차 고객사 ApexAuto: 1.2조원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-INL-309fa47a",
      "record_type": "fact",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "section_1",
      "key": "유럽 EuroGrid ESS 프로젝트",
      "value": "4,500억원",
      "numeric_value": 4500.0,
      "unit": "억원",
      "canonical_numeric_value": 4500.0,
      "canonical_unit": "억원",
      "as_of": "2026Q2",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "strategy_note",
        "docx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q2 확정 유럽 EuroGrid ESS 프로젝트: 4,500억원 — 유럽 EuroGrid ESS 프로젝트: 4,500억원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-INL-d3675b47",
      "record_type": "fact",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "section_1",
      "key": "3분기 초도 물량",
      "value": "15%",
      "numeric_value": 15.0,
      "unit": "%",
      "canonical_numeric_value": 15.0,
      "canonical_unit": "%",
      "as_of": "2026Q2",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {},
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "strategy_note",
        "docx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q2 확정 3분기 초도 물량: 15% — 3분기 초도 물량: 15% [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
      "acl_groups": []
    },
    {
      "node_id": "A-2c02a90d",
      "record_type": "fact",
      "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_글로벌_수주파이프라인_트래커.xlsx",
      "loc": "sheet_1:수주파이프라인",
      "key": "북미 EV셀 3세대 예상규모",
      "value": "12000",
      "numeric_value": 12000.0,
      "unit": "억원",
      "canonical_numeric_value": 12000.0,
      "canonical_unit": "억원",
      "as_of": "2026",
      "status": "unknown",
      "entity": "네오볼트",
      "attributes": {
        "고객사": "ApexAuto",
        "진행상태": "협의지연"
      },
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "order_tracker",
        "xlsx"
      ],
      "exp": "네오볼트 2026 일반 북미 EV셀 3세대 예상규모: 12000억원 [고객사=ApexAuto, 진행상태=협의지연] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
      "acl_groups": []
    },
    {
      "node_id": "A-8b2cd2f8",
      "record_type": "fact",
      "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_글로벌_수주파이프라인_트래커.xlsx",
      "loc": "sheet_1:수주파이프라인",
      "key": "유럽 ESS 그리드 예상규모",
      "value": "4500",
      "numeric_value": 4500.0,
      "unit": "억원",
      "canonical_numeric_value": 4500.0,
      "canonical_unit": "억원",
      "as_of": "2026",
      "status": "confirmed",
      "entity": "네오볼트",
      "attributes": {
        "고객사": "EuroGrid",
        "진행상태": "확정"
      },
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "order_tracker",
        "xlsx"
      ],
      "exp": "네오볼트 2026 확정 유럽 ESS 그리드 예상규모: 4500억원 [고객사=EuroGrid, 진행상태=확정] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
      "acl_groups": []
    },
    {
      "node_id": "A-85cefd87",
      "record_type": "fact",
      "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_글로벌_수주파이프라인_트래커.xlsx",
      "loc": "sheet_1:수주파이프라인",
      "key": "국내 ESS 2차 예상규모",
      "value": "2800",
      "numeric_value": 2800.0,
      "unit": "억원",
      "canonical_numeric_value": 2800.0,
      "canonical_unit": "억원",
      "as_of": "2026",
      "status": "unknown",
      "entity": "네오볼트",
      "attributes": {
        "고객사": "K-Energy",
        "진행상태": "검토중"
      },
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "order_tracker",
        "xlsx"
      ],
      "exp": "네오볼트 2026 일반 국내 ESS 2차 예상규모: 2800억원 [고객사=K-Energy, 진행상태=검토중] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
      "acl_groups": []
    }
  ],
  "a_tables": [
    {
      "node_id": "A-TBL-1652412c",
      "record_type": "table_meta",
      "source_doc": "2026_월별_생산라인_실적.csv",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
      "loc": "sheet_1",
      "table_name": "2026_월별_생산라인_실적",
      "columns": [
        "month",
        "plant",
        "line_id",
        "output_mwh",
        "yield_pct",
        "defect_rate_pct"
      ],
      "period_range": "2025-04 ~ 2026-03",
      "row_count": 120,
      "summary_stats": {
        "month": {
          "min": 2025.0,
          "max": 2026.0,
          "avg": 2025.25
        },
        "output_mwh": {
          "min": 435.0,
          "max": 534.0,
          "avg": 497.7
        },
        "yield_pct": {
          "min": 84.5,
          "max": 94.0,
          "avg": 92.34
        },
        "defect_rate_pct": {
          "min": 1.5,
          "max": 5.4,
          "avg": 2.05
        }
      },
      "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
      "tags": [
        "production_table",
        "csv"
      ],
      "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
      "entity": "네오볼트",
      "acl_groups": []
    },
    {
      "node_id": "A-TBL-520642e9",
      "record_type": "table_meta",
      "source_doc": "2026_생산실적_rdb.sqlite",
      "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite",
      "loc": "rdb_table:line_performance",
      "table_name": "line_performance",
      "columns": [
        "month",
        "plant",
        "line_id",
        "output_mwh",
        "yield_pct",
        "defect_rate_pct"
      ],
      "period_range": "2025-04 ~ 2025-04",
      "row_count": 120,
      "summary_stats": {
        "month": {
          "min": 2025.0,
          "max": 2025.0,
          "avg": 2025.0
        },
        "output_mwh": {
          "min": 435.0,
          "max": 526.0,
          "avg": 485.8
        },
        "yield_pct": {
          "min": 91.2,
          "max": 94.0,
          "avg": 92.88
        },
        "defect_rate_pct": {
          "min": 1.5,
          "max": 2.1,
          "avg": 1.74
        }
      },
      "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
      "tags": [
        "production_rdb",
        "sqlite"
      ],
      "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
      "entity": "네오볼트",
      "acl_groups": []
    }
  ],
  "b_chunks": [
    {
      "chunk_id": "B-a4384035",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_1",
      "text": "네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)",
      "page": 1,
      "linked_a_nodes": [
        "A-7eb28d27",
        "A-5a6b641c",
        "A-5095348a",
        "A-INL-ccc48f12"
      ],
      "is_superseded": false,
      "chunk_kind": "narrative"
    },
    {
      "chunk_id": "B-dc5a5962",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "text": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
      "page": 2,
      "linked_a_nodes": [
        "A-7eb28d27",
        "A-5a6b641c",
        "A-5095348a",
        "A-INL-ccc48f12"
      ],
      "is_superseded": false,
      "chunk_kind": "narrative"
    },
    {
      "chunk_id": "B-db9cd987",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "text": "NeoVolt 2026Q1 Battery Cost Issue Report",
      "page": 0,
      "linked_a_nodes": [
        "A-d62b786c",
        "A-49d65618",
        "A-INL-270818c0"
      ],
      "is_superseded": false,
      "chunk_kind": "narrative"
    },
    {
      "chunk_id": "B-8c6935bd",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "text": "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%.",
      "page": 0,
      "linked_a_nodes": [
        "A-d62b786c",
        "A-49d65618",
        "A-INL-270818c0"
      ],
      "is_superseded": false,
      "chunk_kind": "narrative"
    },
    {
      "chunk_id": "B-b6467f67",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "text": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
      "page": 1,
      "linked_a_nodes": [
        "A-dabde938",
        "A-8b53f458",
        "A-INL-899bc834"
      ],
      "is_superseded": false,
      "chunk_kind": "narrative"
    },
    {
      "chunk_id": "B-bfadba75",
      "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
      "loc": "slide_1",
      "text": "네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치)",
      "page": 1,
      "linked_a_nodes": [
        "A-e1c12456",
        "A-65d07ee7"
      ],
      "is_superseded": true,
      "chunk_kind": "narrative"
    },
    {
      "chunk_id": "B-46701ec3",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "section_1",
      "text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
      "page": 1,
      "linked_a_nodes": [
        "A-e046d4a1",
        "A-057e5f16",
        "A-6b154609",
        "A-11c6929f",
        "A-INL-1cbd29d9",
        "A-INL-309fa47a",
        "A-INL-d3675b47"
      ],
      "is_superseded": false,
      "chunk_kind": "footnote"
    }
  ],
  "rejected_candidates": [
    {
      "key": "전분기",
      "value": "4,040억원",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "reason_code": "comparison_reference_skipped"
    },
    {
      "key": "대비",
      "value": "+5.2%",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "reason_code": "stopword_key"
    },
    {
      "key": "전분기",
      "value": "410억원",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "reason_code": "comparison_reference_skipped"
    },
    {
      "key": "대비",
      "value": "-17.1%",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "reason_code": "stopword_key"
    },
    {
      "key": "전사 매출액",
      "value": "4,250억원",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "reason_code": "duplicate_of_table_fact"
    },
    {
      "key": "영업이익",
      "value": "340억원",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "reason_code": "duplicate_inline_exact"
    },
    {
      "key": "Ulsan Plant 2 initial ramp-up yield decline to",
      "value": "84.5%",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "reason_code": "invalid_key_length"
    },
    {
      "key": "에서",
      "value": "14.75USD/kg",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "reason_code": "stopword_key"
    },
    {
      "key": "",
      "value": "+18.0%",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "reason_code": "invalid_key_length"
    },
    {
      "key": "",
      "value": "91.2%",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "reason_code": "invalid_key_length"
    },
    {
      "key": "울산2공장 EV셀 신규 생산라인의 초기 가동 수율",
      "value": "84.5%",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "reason_code": "duplicate_of_table_fact"
    },
    {
      "key": "2분기 목표 수율",
      "value": "91.0%",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "section_1",
      "reason_code": "duplicate_of_table_fact"
    },
    {
      "key": "연간 설비투자",
      "value": "3,800억원",
      "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "loc": "section_1",
      "reason_code": "duplicate_of_table_fact"
    }
  ],
  "ontology": {
    "nodes": [
      {
        "node_id": "CONCEPT-f25ccc1c",
        "kind": "concept",
        "label": "재무성과",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 재무성과",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "재무성과"
        }
      },
      {
        "node_id": "CONCEPT-b86e1935",
        "kind": "concept",
        "label": "매출액",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 매출액",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "매출액"
        }
      },
      {
        "node_id": "CONCEPT-2d311bd7",
        "kind": "concept",
        "label": "영업이익",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 영업이익",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "영업이익"
        }
      },
      {
        "node_id": "CONCEPT-6e15ff0a",
        "kind": "concept",
        "label": "당기순이익",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 당기순이익",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "당기순이익"
        }
      },
      {
        "node_id": "CONCEPT-c62afef8",
        "kind": "concept",
        "label": "영업이익률",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 영업이익률",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "영업이익률"
        }
      },
      {
        "node_id": "CONCEPT-128c11ea",
        "kind": "concept",
        "label": "재무제표",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 재무제표",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "재무제표"
        }
      },
      {
        "node_id": "CONCEPT-2a5f9a58",
        "kind": "concept",
        "label": "제조원가",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 제조원가",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "제조원가"
        }
      },
      {
        "node_id": "CONCEPT-83c70029",
        "kind": "concept",
        "label": "수익성",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 수익성",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "수익성"
        }
      },
      {
        "node_id": "CONCEPT-03562987",
        "kind": "concept",
        "label": "리튬 단가",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 리튬 단가",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "리튬 단가"
        }
      },
      {
        "node_id": "CONCEPT-2585006c",
        "kind": "concept",
        "label": "울산2공장 수율",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 울산2공장 수율",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "울산2공장 수율"
        }
      },
      {
        "node_id": "CONCEPT-f1288ec1",
        "kind": "concept",
        "label": "EV셀",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: EV셀",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "EV셀"
        }
      },
      {
        "node_id": "CONCEPT-524f25fe",
        "kind": "concept",
        "label": "ESS",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: ESS",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "ESS"
        }
      },
      {
        "node_id": "CONCEPT-dff11fbf",
        "kind": "concept",
        "label": "매출 가이던스",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 매출 가이던스",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "매출 가이던스"
        }
      },
      {
        "node_id": "CONCEPT-d1ccc52a",
        "kind": "concept",
        "label": "원가",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 원가",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "원가"
        }
      },
      {
        "node_id": "CONCEPT-b13c13dd",
        "kind": "concept",
        "label": "불량률",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 불량률",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "불량률"
        }
      },
      {
        "node_id": "CONCEPT-213530a2",
        "kind": "concept",
        "label": "LTA",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: LTA",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "LTA"
        }
      },
      {
        "node_id": "CONCEPT-88f7ae58",
        "kind": "concept",
        "label": "생산",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 생산",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "생산"
        }
      },
      {
        "node_id": "CONCEPT-df1a4400",
        "kind": "concept",
        "label": "울산1공장",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 울산1공장",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "울산1공장"
        }
      },
      {
        "node_id": "CONCEPT-15447df8",
        "kind": "concept",
        "label": "청주공장",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 청주공장",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "청주공장"
        }
      },
      {
        "node_id": "CONCEPT-e4423bbe",
        "kind": "concept",
        "label": "생산라인",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 생산라인",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "생산라인"
        }
      },
      {
        "node_id": "CONCEPT-26b8cef0",
        "kind": "concept",
        "label": "울산2공장",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 울산2공장",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "울산2공장"
        }
      },
      {
        "node_id": "CONCEPT-8959a13f",
        "kind": "concept",
        "label": "울산2공장 목표 수율",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 울산2공장 목표 수율",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "울산2공장 목표 수율"
        }
      },
      {
        "node_id": "CONCEPT-73bc537c",
        "kind": "concept",
        "label": "수주",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 수주",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "수주"
        }
      },
      {
        "node_id": "CONCEPT-01eb321d",
        "kind": "concept",
        "label": "북미 EV셀 3세대",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 북미 EV셀 3세대",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "북미 EV셀 3세대"
        }
      },
      {
        "node_id": "CONCEPT-4767f33d",
        "kind": "concept",
        "label": "ApexAuto",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: ApexAuto",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "ApexAuto"
        }
      },
      {
        "node_id": "CONCEPT-2ac8714c",
        "kind": "concept",
        "label": "EuroGrid",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: EuroGrid",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "EuroGrid"
        }
      },
      {
        "node_id": "CONCEPT-720097a0",
        "kind": "concept",
        "label": "리스크",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 리스크",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "리스크"
        }
      },
      {
        "node_id": "CONCEPT-36f5857b",
        "kind": "concept",
        "label": "목표 영업이익률",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 목표 영업이익률",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "목표 영업이익률"
        }
      },
      {
        "node_id": "CONCEPT-c56e16c9",
        "kind": "concept",
        "label": "연간 CAPEX",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 연간 CAPEX",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "연간 CAPEX"
        }
      },
      {
        "node_id": "CONCEPT-913a74b9",
        "kind": "concept",
        "label": "전략",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 전략",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "전략"
        }
      },
      {
        "node_id": "A-5095348a",
        "kind": "a_fact",
        "label": "당기순이익",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_1/table_1",
        "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-5095348a",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_1/table_1",
          "key": "당기순이익",
          "value": "255억원",
          "numeric_value": 255.0,
          "unit": "억원",
          "canonical_numeric_value": 255.0,
          "canonical_unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "310억원",
          "prev_numeric_value": 310.0,
          "prev_as_of": "2025Q4",
          "tags": [
            "authoritative_report",
            "pptx"
          ],
          "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
          "acl_groups": [],
          "canonical_key": "당기순이익",
          "entity_scope": "전사",
          "metric_concept": "당기순이익",
          "measure_type": "actual"
        }
      },
      {
        "node_id": "A-INL-ccc48f12",
        "kind": "a_fact",
        "label": "리튬 원재료 매입 단가 상승",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_2",
        "exp": "네오볼트 2026Q1 확정 리튬 원재료 매입 단가 상승: +18.0% — 리튬 원재료 매입 단가 상승: +18.0% [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-ccc48f12",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_2",
          "key": "리튬 원재료 매입 단가 상승",
          "value": "+18.0%",
          "numeric_value": 18.0,
          "unit": "%",
          "canonical_numeric_value": 18.0,
          "canonical_unit": "%",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "authoritative_report",
            "pptx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 확정 리튬 원재료 매입 단가 상승: +18.0% — 리튬 원재료 매입 단가 상승: +18.0% [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
          "acl_groups": [],
          "canonical_key": "리튬 원재료 매입 단가 상승",
          "entity_scope": "전사",
          "metric_concept": "리튬 원재료 매입 단가 상승",
          "measure_type": "actual"
        }
      },
      {
        "node_id": "CONCEPT-714660d7",
        "kind": "concept",
        "label": "리튬 원재료 매입 단가 상승",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 리튬 원재료 매입 단가 상승",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "리튬 원재료 매입 단가 상승"
        }
      },
      {
        "node_id": "A-INL-270818c0",
        "kind": "a_fact",
        "label": "Lithium Price surge",
        "source_doc": "202604_배터리원가_이슈보고서.pdf",
        "loc": "page_0",
        "exp": "네오볼트 2026Q1 일반 Lithium Price surge: +18.0% — Lithium Price surge: +18.0% [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
        "status": "unknown",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-270818c0",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_이슈보고서.pdf",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "key": "Lithium Price surge",
          "value": "+18.0%",
          "numeric_value": 18.0,
          "unit": "%",
          "canonical_numeric_value": 18.0,
          "canonical_unit": "%",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "cost_issue_report",
            "pdf",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 일반 Lithium Price surge: +18.0% — Lithium Price surge: +18.0% [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
          "acl_groups": [],
          "canonical_key": "Lithium Price surge",
          "entity_scope": "전사",
          "metric_concept": "Lithium Price surge",
          "measure_type": "actual"
        }
      },
      {
        "node_id": "CONCEPT-02514599",
        "kind": "concept",
        "label": "Lithium Price surge",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: Lithium Price surge",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "Lithium Price surge"
        }
      },
      {
        "node_id": "A-INL-899bc834",
        "kind": "a_fact",
        "label": "1분기 리튬 단가",
        "source_doc": "202604_배터리원가_분석노트.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026Q1 일반 1분기 리튬 단가: 12.5USD/kg — 1분기 리튬 단가: 12.5USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]",
        "status": "unknown",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-899bc834",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_분석노트.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "section_1",
          "key": "1분기 리튬 단가",
          "value": "12.5USD/kg",
          "numeric_value": 12.5,
          "unit": "USD/kg",
          "canonical_numeric_value": 12.5,
          "canonical_unit": "USD/kg",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "cost_issue_note",
            "docx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 일반 1분기 리튬 단가: 12.5USD/kg — 1분기 리튬 단가: 12.5USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]",
          "acl_groups": [],
          "canonical_key": "1분기 리튬 단가",
          "entity_scope": "1분기",
          "metric_concept": "리튬 단가",
          "measure_type": "actual"
        }
      },
      {
        "node_id": "CONCEPT-068653db",
        "kind": "concept",
        "label": "1분기",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 1분기",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "1분기"
        }
      },
      {
        "node_id": "A-e046d4a1",
        "kind": "a_fact",
        "label": "매출 가이던스",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "table_1",
        "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
        "status": "confirmed",
        "as_of": "2026Q2",
        "payload": {
          "node_id": "A-e046d4a1",
          "record_type": "fact",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "table_1",
          "key": "매출 가이던스",
          "value": "4,600억원",
          "numeric_value": 4600.0,
          "unit": "억원",
          "canonical_numeric_value": 4600.0,
          "canonical_unit": "억원",
          "as_of": "2026Q2",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "4,250억원",
          "prev_numeric_value": 4250.0,
          "prev_as_of": "2026Q1",
          "tags": [
            "strategy_note",
            "docx"
          ],
          "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
          "acl_groups": [],
          "canonical_key": "매출 가이던스",
          "entity_scope": "전사",
          "metric_concept": "매출 가이던스",
          "measure_type": "guidance"
        }
      },
      {
        "node_id": "A-057e5f16",
        "kind": "a_fact",
        "label": "목표 영업이익률",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "table_1",
        "exp": "네오볼트 2026Q2 확정 목표 영업이익률: 10.5% (비교 기준 2026Q1: 8.0%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
        "status": "confirmed",
        "as_of": "2026Q2",
        "payload": {
          "node_id": "A-057e5f16",
          "record_type": "fact",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "table_1",
          "key": "목표 영업이익률",
          "value": "10.5%",
          "numeric_value": 10.5,
          "unit": "%",
          "canonical_numeric_value": 10.5,
          "canonical_unit": "%",
          "as_of": "2026Q2",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "8.0%",
          "prev_numeric_value": 8.0,
          "prev_as_of": "2026Q1",
          "tags": [
            "strategy_note",
            "docx"
          ],
          "exp": "네오볼트 2026Q2 확정 목표 영업이익률: 10.5% (비교 기준 2026Q1: 8.0%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
          "acl_groups": [],
          "canonical_key": "목표 영업이익률",
          "entity_scope": "전사",
          "metric_concept": "목표 영업이익률",
          "measure_type": "target"
        }
      },
      {
        "node_id": "A-6b154609",
        "kind": "a_fact",
        "label": "울산2공장 목표 수율",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "table_1",
        "exp": "네오볼트 2026Q2 확정 울산2공장 목표 수율: 91.0% (비교 기준 2026Q1: 84.5%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
        "status": "confirmed",
        "as_of": "2026Q2",
        "payload": {
          "node_id": "A-6b154609",
          "record_type": "fact",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "table_1",
          "key": "울산2공장 목표 수율",
          "value": "91.0%",
          "numeric_value": 91.0,
          "unit": "%",
          "canonical_numeric_value": 91.0,
          "canonical_unit": "%",
          "as_of": "2026Q2",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "84.5%",
          "prev_numeric_value": 84.5,
          "prev_as_of": "2026Q1",
          "tags": [
            "strategy_note",
            "docx"
          ],
          "exp": "네오볼트 2026Q2 확정 울산2공장 목표 수율: 91.0% (비교 기준 2026Q1: 84.5%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
          "acl_groups": [],
          "canonical_key": "울산2공장 목표 수율",
          "entity_scope": "울산2공장",
          "metric_concept": "울산2공장 수율",
          "measure_type": "target"
        }
      },
      {
        "node_id": "A-11c6929f",
        "kind": "a_fact",
        "label": "연간 CAPEX",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "table_1",
        "exp": "네오볼트 2026Q2 확정 연간 CAPEX: 3,800억원 (비교 기준 2026Q1: 920억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
        "status": "confirmed",
        "as_of": "2026Q2",
        "payload": {
          "node_id": "A-11c6929f",
          "record_type": "fact",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "table_1",
          "key": "연간 CAPEX",
          "value": "3,800억원",
          "numeric_value": 3800.0,
          "unit": "억원",
          "canonical_numeric_value": 3800.0,
          "canonical_unit": "억원",
          "as_of": "2026Q2",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "920억원",
          "prev_numeric_value": 920.0,
          "prev_as_of": "2026Q1",
          "tags": [
            "strategy_note",
            "docx"
          ],
          "exp": "네오볼트 2026Q2 확정 연간 CAPEX: 3,800억원 (비교 기준 2026Q1: 920억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
          "acl_groups": [],
          "canonical_key": "연간 CAPEX",
          "entity_scope": "전사",
          "metric_concept": "연간 CAPEX",
          "measure_type": "budget"
        }
      },
      {
        "node_id": "A-INL-1cbd29d9",
        "kind": "a_fact",
        "label": "북미 완성차 고객사 ApexAuto",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026Q2 확정 북미 완성차 고객사 ApexAuto: 1.2조원 — 북미 완성차 고객사 ApexAuto: 1.2조원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
        "status": "confirmed",
        "as_of": "2026Q2",
        "payload": {
          "node_id": "A-INL-1cbd29d9",
          "record_type": "fact",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "section_1",
          "key": "북미 완성차 고객사 ApexAuto",
          "value": "1.2조원",
          "numeric_value": 1.2,
          "unit": "조원",
          "canonical_numeric_value": 12000.0,
          "canonical_unit": "억원",
          "as_of": "2026Q2",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "strategy_note",
            "docx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q2 확정 북미 완성차 고객사 ApexAuto: 1.2조원 — 북미 완성차 고객사 ApexAuto: 1.2조원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
          "acl_groups": [],
          "canonical_key": "북미 완성차 고객사 ApexAuto",
          "entity_scope": "북미 완성차 고객사",
          "metric_concept": "ApexAuto",
          "measure_type": "actual"
        }
      },
      {
        "node_id": "CONCEPT-8561764a",
        "kind": "concept",
        "label": "북미 완성차 고객사",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 북미 완성차 고객사",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "북미 완성차 고객사"
        }
      },
      {
        "node_id": "A-INL-309fa47a",
        "kind": "a_fact",
        "label": "유럽 EuroGrid ESS 프로젝트",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026Q2 확정 유럽 EuroGrid ESS 프로젝트: 4,500억원 — 유럽 EuroGrid ESS 프로젝트: 4,500억원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
        "status": "confirmed",
        "as_of": "2026Q2",
        "payload": {
          "node_id": "A-INL-309fa47a",
          "record_type": "fact",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "section_1",
          "key": "유럽 EuroGrid ESS 프로젝트",
          "value": "4,500억원",
          "numeric_value": 4500.0,
          "unit": "억원",
          "canonical_numeric_value": 4500.0,
          "canonical_unit": "억원",
          "as_of": "2026Q2",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "strategy_note",
            "docx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q2 확정 유럽 EuroGrid ESS 프로젝트: 4,500억원 — 유럽 EuroGrid ESS 프로젝트: 4,500억원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
          "acl_groups": [],
          "canonical_key": "유럽 EuroGrid ESS 프로젝트",
          "entity_scope": "전사",
          "metric_concept": "유럽 EuroGrid ESS 프로젝트",
          "measure_type": "actual"
        }
      },
      {
        "node_id": "CONCEPT-f01f0916",
        "kind": "concept",
        "label": "유럽 EuroGrid ESS 프로젝트",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 유럽 EuroGrid ESS 프로젝트",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "유럽 EuroGrid ESS 프로젝트"
        }
      },
      {
        "node_id": "A-INL-d3675b47",
        "kind": "a_fact",
        "label": "3분기 초도 물량",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026Q2 확정 3분기 초도 물량: 15% — 3분기 초도 물량: 15% [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
        "status": "confirmed",
        "as_of": "2026Q2",
        "payload": {
          "node_id": "A-INL-d3675b47",
          "record_type": "fact",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "section_1",
          "key": "3분기 초도 물량",
          "value": "15%",
          "numeric_value": 15.0,
          "unit": "%",
          "canonical_numeric_value": 15.0,
          "canonical_unit": "%",
          "as_of": "2026Q2",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "strategy_note",
            "docx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q2 확정 3분기 초도 물량: 15% — 3분기 초도 물량: 15% [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
          "acl_groups": [],
          "canonical_key": "3분기 초도 물량",
          "entity_scope": "전사",
          "metric_concept": "3분기 초도 물량",
          "measure_type": "actual"
        }
      },
      {
        "node_id": "CONCEPT-1f990185",
        "kind": "concept",
        "label": "3분기 초도 물량",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 3분기 초도 물량",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "3분기 초도 물량"
        }
      },
      {
        "node_id": "A-2c02a90d",
        "kind": "a_fact",
        "label": "북미 EV셀 3세대 예상규모",
        "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
        "loc": "sheet_1:수주파이프라인",
        "exp": "네오볼트 2026 일반 북미 EV셀 3세대 예상규모: 12000억원 [고객사=ApexAuto, 진행상태=협의지연] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
        "status": "unknown",
        "as_of": "2026",
        "payload": {
          "node_id": "A-2c02a90d",
          "record_type": "fact",
          "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_글로벌_수주파이프라인_트래커.xlsx",
          "loc": "sheet_1:수주파이프라인",
          "key": "북미 EV셀 3세대 예상규모",
          "value": "12000",
          "numeric_value": 12000.0,
          "unit": "억원",
          "canonical_numeric_value": 12000.0,
          "canonical_unit": "억원",
          "as_of": "2026",
          "status": "unknown",
          "entity": "네오볼트",
          "attributes": {
            "고객사": "ApexAuto",
            "진행상태": "협의지연"
          },
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "order_tracker",
            "xlsx"
          ],
          "exp": "네오볼트 2026 일반 북미 EV셀 3세대 예상규모: 12000억원 [고객사=ApexAuto, 진행상태=협의지연] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
          "acl_groups": [],
          "canonical_key": "북미 EV셀 3세대 예상규모",
          "entity_scope": "ApexAuto:북미 EV셀 3세대",
          "metric_concept": "예상규모",
          "measure_type": "estimate"
        }
      },
      {
        "node_id": "CONCEPT-7e0e43cc",
        "kind": "concept",
        "label": "예상규모",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 예상규모",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "예상규모"
        }
      },
      {
        "node_id": "A-8b2cd2f8",
        "kind": "a_fact",
        "label": "유럽 ESS 그리드 예상규모",
        "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
        "loc": "sheet_1:수주파이프라인",
        "exp": "네오볼트 2026 확정 유럽 ESS 그리드 예상규모: 4500억원 [고객사=EuroGrid, 진행상태=확정] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
        "status": "confirmed",
        "as_of": "2026",
        "payload": {
          "node_id": "A-8b2cd2f8",
          "record_type": "fact",
          "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_글로벌_수주파이프라인_트래커.xlsx",
          "loc": "sheet_1:수주파이프라인",
          "key": "유럽 ESS 그리드 예상규모",
          "value": "4500",
          "numeric_value": 4500.0,
          "unit": "억원",
          "canonical_numeric_value": 4500.0,
          "canonical_unit": "억원",
          "as_of": "2026",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {
            "고객사": "EuroGrid",
            "진행상태": "확정"
          },
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "order_tracker",
            "xlsx"
          ],
          "exp": "네오볼트 2026 확정 유럽 ESS 그리드 예상규모: 4500억원 [고객사=EuroGrid, 진행상태=확정] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
          "acl_groups": [],
          "canonical_key": "유럽 ESS 그리드 예상규모",
          "entity_scope": "EuroGrid:유럽 ESS 그리드",
          "metric_concept": "예상규모",
          "measure_type": "estimate"
        }
      },
      {
        "node_id": "A-85cefd87",
        "kind": "a_fact",
        "label": "국내 ESS 2차 예상규모",
        "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
        "loc": "sheet_1:수주파이프라인",
        "exp": "네오볼트 2026 일반 국내 ESS 2차 예상규모: 2800억원 [고객사=K-Energy, 진행상태=검토중] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
        "status": "unknown",
        "as_of": "2026",
        "payload": {
          "node_id": "A-85cefd87",
          "record_type": "fact",
          "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_글로벌_수주파이프라인_트래커.xlsx",
          "loc": "sheet_1:수주파이프라인",
          "key": "국내 ESS 2차 예상규모",
          "value": "2800",
          "numeric_value": 2800.0,
          "unit": "억원",
          "canonical_numeric_value": 2800.0,
          "canonical_unit": "억원",
          "as_of": "2026",
          "status": "unknown",
          "entity": "네오볼트",
          "attributes": {
            "고객사": "K-Energy",
            "진행상태": "검토중"
          },
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "order_tracker",
            "xlsx"
          ],
          "exp": "네오볼트 2026 일반 국내 ESS 2차 예상규모: 2800억원 [고객사=K-Energy, 진행상태=검토중] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
          "acl_groups": [],
          "canonical_key": "국내 ESS 2차 예상규모",
          "entity_scope": "K-Energy:국내 ESS 2차",
          "metric_concept": "예상규모",
          "measure_type": "estimate"
        }
      },
      {
        "node_id": "CONCEPT-0d786ad4",
        "kind": "concept",
        "label": "K-Energy",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: K-Energy",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "K-Energy"
        }
      },
      {
        "node_id": "A-TBL-1652412c",
        "kind": "a_table",
        "label": "2026_월별_생산라인_실적",
        "source_doc": "2026_월별_생산라인_실적.csv",
        "loc": "sheet_1",
        "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
        "status": "table_meta",
        "as_of": "2025-04 ~ 2026-03",
        "payload": {
          "node_id": "A-TBL-1652412c",
          "record_type": "table_meta",
          "source_doc": "2026_월별_생산라인_실적.csv",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
          "loc": "sheet_1",
          "table_name": "2026_월별_생산라인_실적",
          "columns": [
            "month",
            "plant",
            "line_id",
            "output_mwh",
            "yield_pct",
            "defect_rate_pct"
          ],
          "period_range": "2025-04 ~ 2026-03",
          "row_count": 120,
          "summary_stats": {
            "month": {
              "min": 2025.0,
              "max": 2026.0,
              "avg": 2025.25
            },
            "output_mwh": {
              "min": 435.0,
              "max": 534.0,
              "avg": 497.7
            },
            "yield_pct": {
              "min": 84.5,
              "max": 94.0,
              "avg": 92.34
            },
            "defect_rate_pct": {
              "min": 1.5,
              "max": 5.4,
              "avg": 2.05
            }
          },
          "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
          "tags": [
            "production_table",
            "csv"
          ],
          "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
          "entity": "네오볼트",
          "acl_groups": []
        }
      },
      {
        "node_id": "A-TBL-520642e9",
        "kind": "a_table",
        "label": "line_performance",
        "source_doc": "2026_생산실적_rdb.sqlite",
        "loc": "rdb_table:line_performance",
        "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
        "status": "table_meta",
        "as_of": "2025-04 ~ 2025-04",
        "payload": {
          "node_id": "A-TBL-520642e9",
          "record_type": "table_meta",
          "source_doc": "2026_생산실적_rdb.sqlite",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite",
          "loc": "rdb_table:line_performance",
          "table_name": "line_performance",
          "columns": [
            "month",
            "plant",
            "line_id",
            "output_mwh",
            "yield_pct",
            "defect_rate_pct"
          ],
          "period_range": "2025-04 ~ 2025-04",
          "row_count": 120,
          "summary_stats": {
            "month": {
              "min": 2025.0,
              "max": 2025.0,
              "avg": 2025.0
            },
            "output_mwh": {
              "min": 435.0,
              "max": 526.0,
              "avg": 485.8
            },
            "yield_pct": {
              "min": 91.2,
              "max": 94.0,
              "avg": 92.88
            },
            "defect_rate_pct": {
              "min": 1.5,
              "max": 2.1,
              "avg": 1.74
            }
          },
          "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
          "tags": [
            "production_rdb",
            "sqlite"
          ],
          "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
          "entity": "네오볼트",
          "acl_groups": []
        }
      },
      {
        "node_id": "B-a4384035",
        "kind": "b_chunk",
        "label": "2026_1Q_경영실적_최종본_v3.pptx slide_1",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_1",
        "exp": "네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)",
        "status": "narrative",
        "as_of": "",
        "payload": {
          "chunk_id": "B-a4384035",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_1",
          "text": "네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)",
          "page": 1,
          "linked_a_nodes": [
            "A-7eb28d27",
            "A-5a6b641c",
            "A-5095348a",
            "A-INL-ccc48f12"
          ],
          "source_tag": "authoritative_report",
          "chunk_kind": "narrative",
          "acl_groups": []
        }
      },
      {
        "node_id": "B-dc5a5962",
        "kind": "b_chunk",
        "label": "2026_1Q_경영실적_최종본_v3.pptx slide_2",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_2",
        "exp": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
        "status": "narrative",
        "as_of": "",
        "payload": {
          "chunk_id": "B-dc5a5962",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_2",
          "text": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
          "page": 2,
          "linked_a_nodes": [
            "A-7eb28d27",
            "A-5a6b641c",
            "A-5095348a",
            "A-INL-ccc48f12"
          ],
          "source_tag": "authoritative_report",
          "chunk_kind": "narrative",
          "acl_groups": []
        }
      },
      {
        "node_id": "B-db9cd987",
        "kind": "b_chunk",
        "label": "202604_배터리원가_이슈보고서.pdf page_0",
        "source_doc": "202604_배터리원가_이슈보고서.pdf",
        "loc": "page_0",
        "exp": "NeoVolt 2026Q1 Battery Cost Issue Report",
        "status": "narrative",
        "as_of": "",
        "payload": {
          "chunk_id": "B-db9cd987",
          "source_doc": "202604_배터리원가_이슈보고서.pdf",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "text": "NeoVolt 2026Q1 Battery Cost Issue Report",
          "page": 0,
          "linked_a_nodes": [
            "A-d62b786c",
            "A-49d65618",
            "A-INL-270818c0"
          ],
          "source_tag": "cost_issue_report",
          "chunk_kind": "narrative",
          "acl_groups": []
        }
      },
      {
        "node_id": "B-8c6935bd",
        "kind": "b_chunk",
        "label": "202604_배터리원가_이슈보고서.pdf page_0",
        "source_doc": "202604_배터리원가_이슈보고서.pdf",
        "loc": "page_0",
        "exp": "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%.",
        "status": "narrative",
        "as_of": "",
        "payload": {
          "chunk_id": "B-8c6935bd",
          "source_doc": "202604_배터리원가_이슈보고서.pdf",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "text": "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%.",
          "page": 0,
          "linked_a_nodes": [
            "A-d62b786c",
            "A-49d65618",
            "A-INL-270818c0"
          ],
          "source_tag": "cost_issue_report",
          "chunk_kind": "narrative",
          "acl_groups": []
        }
      },
      {
        "node_id": "B-b6467f67",
        "kind": "b_chunk",
        "label": "202604_배터리원가_분석노트.docx section_1",
        "source_doc": "202604_배터리원가_분석노트.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확",
        "status": "narrative",
        "as_of": "",
        "payload": {
          "chunk_id": "B-b6467f67",
          "source_doc": "202604_배터리원가_분석노트.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "section_1",
          "text": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
          "page": 1,
          "linked_a_nodes": [
            "A-dabde938",
            "A-8b53f458",
            "A-INL-899bc834"
          ],
          "source_tag": "cost_issue_note",
          "chunk_kind": "narrative",
          "acl_groups": []
        }
      },
      {
        "node_id": "B-bfadba75",
        "kind": "b_chunk",
        "label": "2026_1Q_경영실적_초안_v1.pptx slide_1",
        "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
        "loc": "slide_1",
        "exp": "네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치)",
        "status": "narrative",
        "as_of": "",
        "payload": {
          "chunk_id": "B-bfadba75",
          "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
          "loc": "slide_1",
          "text": "네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치)",
          "page": 1,
          "linked_a_nodes": [
            "A-e1c12456",
            "A-65d07ee7"
          ],
          "source_tag": "draft_report",
          "chunk_kind": "narrative",
          "acl_groups": []
        }
      },
      {
        "node_id": "B-46701ec3",
        "kind": "b_chunk",
        "label": "2026_2Q_경영전략_및_수주전망_회의록.docx section_1",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가",
        "status": "narrative",
        "as_of": "",
        "payload": {
          "chunk_id": "B-46701ec3",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "section_1",
          "text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
          "page": 1,
          "linked_a_nodes": [
            "A-e046d4a1",
            "A-057e5f16",
            "A-6b154609",
            "A-11c6929f",
            "A-INL-1cbd29d9",
            "A-INL-309fa47a",
            "A-INL-d3675b47"
          ],
          "source_tag": "strategy_note",
          "chunk_kind": "footnote",
          "acl_groups": []
        }
      },
      {
        "node_id": "CL-6eea12c7",
        "kind": "clause",
        "label": "2026_2Q_경영전략_및_수주전망_회의록",
        "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
        "loc": "section_1/clause_1",
        "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
        "status": "policy_clause",
        "as_of": "",
        "payload": {
          "node_id": "CL-6eea12c7",
          "record_type": "clause",
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "loc": "section_1/clause_1",
          "section_title": "",
          "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
          "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
          "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
          "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
          "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
          "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
          "tags": [
            "strategy_note",
            "docx",
            "qualitative_clause"
          ],
          "acl_groups": []
        }
      },
      {
        "node_id": "CONCEPT-532918a7",
        "kind": "concept",
        "label": "2026_2Q_경영전략_및_수주전망_회의록",
        "source_doc": "",
        "loc": "",
        "exp": "규정 대상 개념: 2026_2Q_경영전략_및_수주전망_회의록",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "2026_2Q_경영전략_및_수주전망_회의록"
        }
      },
      {
        "node_id": "A-e1c12456",
        "kind": "a_fact",
        "label": "매출액",
        "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
        "loc": "slide_1/table_1",
        "exp": "네오볼트 2026Q1 잠정 매출액: 4,180억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
        "status": "provisional",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-e1c12456",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
          "loc": "slide_1/table_1",
          "key": "매출액",
          "value": "4,180억원",
          "numeric_value": 4180.0,
          "unit": "억원",
          "canonical_numeric_value": 4180.0,
          "canonical_unit": "억원",
          "as_of": "2026Q1",
          "status": "provisional",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "4,040억원",
          "prev_numeric_value": 4040.0,
          "prev_as_of": "2025Q4",
          "tags": [
            "draft_report",
            "pptx"
          ],
          "exp": "네오볼트 2026Q1 잠정 매출액: 4,180억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
          "acl_groups": [],
          "canonical_key": "매출액",
          "entity_scope": "전사",
          "metric_concept": "매출액",
          "measure_type": "actual",
          "caveat": "⚠️ [Pitfall] 동일 지표(매출액, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)",
          "superseded_by": "A-7eb28d27"
        }
      },
      {
        "node_id": "A-5d7c12a6",
        "kind": "a_fact",
        "label": "매출액",
        "source_doc": "2026_사업부별_매출집계_임시.xlsx",
        "loc": "sheet_1:매출집계_잠정",
        "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
        "status": "provisional",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-5d7c12a6",
          "record_type": "fact",
          "source_doc": "2026_사업부별_매출집계_임시.xlsx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
          "loc": "sheet_1:매출집계_잠정",
          "key": "매출액",
          "value": "4120",
          "numeric_value": 4120.0,
          "unit": "억원",
          "canonical_numeric_value": 4120.0,
          "canonical_unit": "억원",
          "as_of": "2026Q1",
          "status": "provisional",
          "entity": "네오볼트",
          "attributes": {
            "상태": "잠정"
          },
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "provisional_sheet",
            "xlsx"
          ],
          "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
          "acl_groups": [],
          "canonical_key": "매출액",
          "entity_scope": "전사",
          "metric_concept": "매출액",
          "measure_type": "actual",
          "caveat": "⚠️ [Pitfall] 동일 지표(매출액, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)",
          "superseded_by": "A-7eb28d27"
        }
      },
      {
        "node_id": "A-65d07ee7",
        "kind": "a_fact",
        "label": "영업이익",
        "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
        "loc": "slide_1/table_1",
        "exp": "네오볼트 2026Q1 잠정 영업이익: 370억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
        "status": "provisional",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-65d07ee7",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
          "loc": "slide_1/table_1",
          "key": "영업이익",
          "value": "370억원",
          "numeric_value": 370.0,
          "unit": "억원",
          "canonical_numeric_value": 370.0,
          "canonical_unit": "억원",
          "as_of": "2026Q1",
          "status": "provisional",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "410억원",
          "prev_numeric_value": 410.0,
          "prev_as_of": "2025Q4",
          "tags": [
            "draft_report",
            "pptx"
          ],
          "exp": "네오볼트 2026Q1 잠정 영업이익: 370억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
          "acl_groups": [],
          "canonical_key": "영업이익",
          "entity_scope": "전사",
          "metric_concept": "영업이익",
          "measure_type": "actual",
          "caveat": "⚠️ [Pitfall] 동일 지표(영업이익, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)",
          "superseded_by": "A-5a6b641c"
        }
      },
      {
        "node_id": "A-d62b786c",
        "kind": "a_fact",
        "label": "리튬 단가",
        "source_doc": "202604_배터리원가_이슈보고서.pdf",
        "loc": "page_0",
        "exp": "네오볼트 2026Q1 일반 Lithium Price: 14.75USD/kg (비교 기준 2025Q4: 12.5) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
        "status": "unknown",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-d62b786c",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_이슈보고서.pdf",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "key": "Lithium Price",
          "value": "14.75",
          "numeric_value": 14.75,
          "unit": "USD/kg",
          "canonical_numeric_value": 14.75,
          "canonical_unit": "USD/kg",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "12.5",
          "prev_numeric_value": 12.5,
          "prev_as_of": "2025Q4",
          "tags": [
            "cost_issue_report",
            "pdf"
          ],
          "exp": "네오볼트 2026Q1 일반 Lithium Price: 14.75USD/kg (비교 기준 2025Q4: 12.5) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
          "acl_groups": [],
          "canonical_key": "리튬 단가",
          "entity_scope": "전사",
          "metric_concept": "리튬 단가",
          "measure_type": "actual",
          "caveat": "⚠️ [Pitfall] 동일 지표(리튬 단가, 2026Q1)에 상위 권위 문서(202604_배터리원가_분석노트.docx)가 존재하여 배제됨 (confirmed_over_provisional)",
          "superseded_by": "A-dabde938"
        }
      },
      {
        "node_id": "A-49d65618",
        "kind": "a_fact",
        "label": "울산2공장 수율",
        "source_doc": "202604_배터리원가_이슈보고서.pdf",
        "loc": "page_0",
        "exp": "네오볼트 2026Q1 일반 Ulsan Plant 2 Yield: 84.5% (비교 기준 2025Q4: 91.2) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
        "status": "unknown",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-49d65618",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_이슈보고서.pdf",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "key": "Ulsan Plant 2 Yield",
          "value": "84.5",
          "numeric_value": 84.5,
          "unit": "%",
          "canonical_numeric_value": 84.5,
          "canonical_unit": "%",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "91.2",
          "prev_numeric_value": 91.2,
          "prev_as_of": "2025Q4",
          "tags": [
            "cost_issue_report",
            "pdf"
          ],
          "exp": "네오볼트 2026Q1 일반 Ulsan Plant 2 Yield: 84.5% (비교 기준 2025Q4: 91.2) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
          "acl_groups": [],
          "canonical_key": "울산2공장 수율",
          "entity_scope": "전사",
          "metric_concept": "울산2공장 수율",
          "measure_type": "actual",
          "caveat": "⚠️ [Pitfall] 동일 지표(울산2공장 수율, 2026Q1)에 상위 권위 문서(202604_배터리원가_분석노트.docx)가 존재하여 배제됨 (confirmed_over_provisional)",
          "superseded_by": "A-8b53f458"
        }
      },
      {
        "node_id": "A-7eb28d27",
        "kind": "a_fact",
        "label": "매출액",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_1/table_1",
        "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-7eb28d27",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_1/table_1",
          "key": "매출액",
          "value": "4,250억원",
          "numeric_value": 4250.0,
          "unit": "억원",
          "canonical_numeric_value": 4250.0,
          "canonical_unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "4,040억원",
          "prev_numeric_value": 4040.0,
          "prev_as_of": "2025Q4",
          "tags": [
            "authoritative_report",
            "pptx"
          ],
          "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
          "acl_groups": [],
          "canonical_key": "매출액",
          "entity_scope": "전사",
          "metric_concept": "매출액",
          "measure_type": "actual",
          "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 2건(2026_1Q_경영실적_초안_v1.pptx, 2026_사업부별_매출집계_임시.xlsx)을 supersedes로 배제 후 확정 채택"
        }
      },
      {
        "node_id": "A-5a6b641c",
        "kind": "a_fact",
        "label": "영업이익",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_1/table_1",
        "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-5a6b641c",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_1/table_1",
          "key": "영업이익",
          "value": "340억원",
          "numeric_value": 340.0,
          "unit": "억원",
          "canonical_numeric_value": 340.0,
          "canonical_unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "410억원",
          "prev_numeric_value": 410.0,
          "prev_as_of": "2025Q4",
          "tags": [
            "authoritative_report",
            "pptx"
          ],
          "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
          "acl_groups": [],
          "canonical_key": "영업이익",
          "entity_scope": "전사",
          "metric_concept": "영업이익",
          "measure_type": "actual",
          "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(2026_1Q_경영실적_초안_v1.pptx)을 supersedes로 배제 후 확정 채택"
        }
      },
      {
        "node_id": "A-dabde938",
        "kind": "a_fact",
        "label": "리튬 단가",
        "source_doc": "202604_배터리원가_분석노트.docx",
        "loc": "table_1",
        "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-dabde938",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_분석노트.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "table_1",
          "key": "리튬 단가",
          "value": "14.75 USD/kg",
          "numeric_value": 14.75,
          "unit": "USD/kg",
          "canonical_numeric_value": 14.75,
          "canonical_unit": "USD/kg",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "12.5 USD/kg",
          "prev_numeric_value": 12.5,
          "prev_as_of": "2025Q4",
          "tags": [
            "cost_issue_note",
            "docx"
          ],
          "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
          "acl_groups": [],
          "canonical_key": "리튬 단가",
          "entity_scope": "전사",
          "metric_concept": "리튬 단가",
          "measure_type": "actual",
          "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(202604_배터리원가_이슈보고서.pdf)을 supersedes로 배제 후 확정 채택"
        }
      },
      {
        "node_id": "A-8b53f458",
        "kind": "a_fact",
        "label": "울산2공장 수율",
        "source_doc": "202604_배터리원가_분석노트.docx",
        "loc": "table_1",
        "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-8b53f458",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_분석노트.docx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "table_1",
          "key": "울산2공장 수율",
          "value": "84.5%",
          "numeric_value": 84.5,
          "unit": "%",
          "canonical_numeric_value": 84.5,
          "canonical_unit": "%",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "attributes": {},
          "prev_value": "91.2%",
          "prev_numeric_value": 91.2,
          "prev_as_of": "2025Q4",
          "tags": [
            "cost_issue_note",
            "docx"
          ],
          "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
          "acl_groups": [],
          "canonical_key": "울산2공장 수율",
          "entity_scope": "전사",
          "metric_concept": "울산2공장 수율",
          "measure_type": "actual",
          "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(202604_배터리원가_이슈보고서.pdf)을 supersedes로 배제 후 확정 채택"
        }
      },
      {
        "node_id": "A-ae09208d",
        "kind": "a_fact",
        "label": "EV셀 매출",
        "source_doc": "2026_사업부별_매출집계_임시.xlsx",
        "loc": "sheet_1:매출집계_잠정",
        "exp": "네오볼트 2026Q1 잠정 EV셀 매출: 2720억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
        "status": "provisional",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-ae09208d",
          "record_type": "fact",
          "source_doc": "2026_사업부별_매출집계_임시.xlsx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
          "loc": "sheet_1:매출집계_잠정",
          "key": "EV셀 매출",
          "value": "2720",
          "numeric_value": 2720.0,
          "unit": "억원",
          "canonical_numeric_value": 2720.0,
          "canonical_unit": "억원",
          "as_of": "2026Q1",
          "status": "provisional",
          "entity": "네오볼트",
          "attributes": {
            "상태": "잠정"
          },
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "provisional_sheet",
            "xlsx"
          ],
          "exp": "네오볼트 2026Q1 잠정 EV셀 매출: 2720억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
          "acl_groups": [],
          "canonical_key": "EV셀 매출",
          "entity_scope": "EV셀",
          "metric_concept": "매출액",
          "measure_type": "actual",
          "rollup_stale": true,
          "caveat": "⚠️ [Pitfall] 동일 잠정 문서(2026_사업부별_매출집계_임시.xlsx)의 상위 합계 지표가 확정본에 의해 배제됨 (provisional_rollup_superseded — 세부 항목 키는 보존하되 문서 격리)"
        }
      },
      {
        "node_id": "A-b3667550",
        "kind": "a_fact",
        "label": "ESS 매출",
        "source_doc": "2026_사업부별_매출집계_임시.xlsx",
        "loc": "sheet_1:매출집계_잠정",
        "exp": "네오볼트 2026Q1 잠정 ESS 매출: 1400억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
        "status": "provisional",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-b3667550",
          "record_type": "fact",
          "source_doc": "2026_사업부별_매출집계_임시.xlsx",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
          "loc": "sheet_1:매출집계_잠정",
          "key": "ESS 매출",
          "value": "1400",
          "numeric_value": 1400.0,
          "unit": "억원",
          "canonical_numeric_value": 1400.0,
          "canonical_unit": "억원",
          "as_of": "2026Q1",
          "status": "provisional",
          "entity": "네오볼트",
          "attributes": {
            "상태": "잠정"
          },
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "provisional_sheet",
            "xlsx"
          ],
          "exp": "네오볼트 2026Q1 잠정 ESS 매출: 1400억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
          "acl_groups": [],
          "canonical_key": "ESS 매출",
          "entity_scope": "ESS",
          "metric_concept": "매출액",
          "measure_type": "actual",
          "rollup_stale": true,
          "caveat": "⚠️ [Pitfall] 동일 잠정 문서(2026_사업부별_매출집계_임시.xlsx)의 상위 합계 지표가 확정본에 의해 배제됨 (provisional_rollup_superseded — 세부 항목 키는 보존하되 문서 격리)"
        }
      },
      {
        "node_id": "CONCEPT-3890d517",
        "kind": "concept",
        "label": "단가",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 단가",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "단가"
        }
      }
    ],
    "edges": [
      {
        "src": "CONCEPT-f25ccc1c",
        "dst": "CONCEPT-b86e1935",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "재무성과",
          "child": "매출액"
        }
      },
      {
        "src": "CONCEPT-f25ccc1c",
        "dst": "CONCEPT-2d311bd7",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "재무성과",
          "child": "영업이익"
        }
      },
      {
        "src": "CONCEPT-f25ccc1c",
        "dst": "CONCEPT-6e15ff0a",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "재무성과",
          "child": "당기순이익"
        }
      },
      {
        "src": "CONCEPT-f25ccc1c",
        "dst": "CONCEPT-c62afef8",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "재무성과",
          "child": "영업이익률"
        }
      },
      {
        "src": "CONCEPT-128c11ea",
        "dst": "CONCEPT-b86e1935",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "재무제표",
          "child": "매출액"
        }
      },
      {
        "src": "CONCEPT-128c11ea",
        "dst": "CONCEPT-2d311bd7",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "재무제표",
          "child": "영업이익"
        }
      },
      {
        "src": "CONCEPT-128c11ea",
        "dst": "CONCEPT-6e15ff0a",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "재무제표",
          "child": "당기순이익"
        }
      },
      {
        "src": "CONCEPT-128c11ea",
        "dst": "CONCEPT-2a5f9a58",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "재무제표",
          "child": "제조원가"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-2d311bd7",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수익성",
          "child": "영업이익"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-c62afef8",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수익성",
          "child": "영업이익률"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-2a5f9a58",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수익성",
          "child": "제조원가"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-03562987",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수익성",
          "child": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수익성",
          "child": "수율"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "CONCEPT-f1288ec1",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "매출액",
          "child": "EV셀"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "CONCEPT-524f25fe",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "매출액",
          "child": "ESS"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "CONCEPT-dff11fbf",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "매출액",
          "child": "매출 가이던스"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "CONCEPT-c62afef8",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "영업이익",
          "child": "영업이익률"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "CONCEPT-03562987",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "영업이익",
          "child": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "영업이익",
          "child": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "CONCEPT-2a5f9a58",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "영업이익",
          "child": "제조원가"
        }
      },
      {
        "src": "CONCEPT-6e15ff0a",
        "dst": "CONCEPT-2d311bd7",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "당기순이익",
          "child": "영업이익"
        }
      },
      {
        "src": "CONCEPT-6e15ff0a",
        "dst": "CONCEPT-c62afef8",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "당기순이익",
          "child": "영업이익률"
        }
      },
      {
        "src": "CONCEPT-6e15ff0a",
        "dst": "CONCEPT-b86e1935",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "당기순이익",
          "child": "매출액"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "CONCEPT-03562987",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "원가",
          "child": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "CONCEPT-2a5f9a58",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "원가",
          "child": "제조원가"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "원가",
          "child": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "CONCEPT-b13c13dd",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "원가",
          "child": "불량률"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "CONCEPT-213530a2",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "원가",
          "child": "LTA"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "CONCEPT-df1a4400",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "생산",
          "child": "울산1공장"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "CONCEPT-15447df8",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "생산",
          "child": "청주공장"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "생산",
          "child": "수율"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "CONCEPT-b13c13dd",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "생산",
          "child": "불량률"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "CONCEPT-e4423bbe",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "생산",
          "child": "생산라인"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "CONCEPT-df1a4400",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수율",
          "child": "울산1공장"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "CONCEPT-15447df8",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수율",
          "child": "청주공장"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "CONCEPT-b13c13dd",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수율",
          "child": "불량률"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "CONCEPT-2a5f9a58",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수율",
          "child": "제조원가"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "CONCEPT-e4423bbe",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수율",
          "child": "생산라인"
        }
      },
      {
        "src": "CONCEPT-b13c13dd",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "불량률",
          "child": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-b13c13dd",
        "dst": "CONCEPT-15447df8",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "불량률",
          "child": "청주공장"
        }
      },
      {
        "src": "CONCEPT-b13c13dd",
        "dst": "CONCEPT-e4423bbe",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "불량률",
          "child": "생산라인"
        }
      },
      {
        "src": "CONCEPT-15447df8",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "청주공장",
          "child": "수율"
        }
      },
      {
        "src": "CONCEPT-15447df8",
        "dst": "CONCEPT-b13c13dd",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "청주공장",
          "child": "불량률"
        }
      },
      {
        "src": "CONCEPT-15447df8",
        "dst": "CONCEPT-e4423bbe",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "청주공장",
          "child": "생산라인"
        }
      },
      {
        "src": "CONCEPT-15447df8",
        "dst": "CONCEPT-df1a4400",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "청주공장",
          "child": "울산1공장"
        }
      },
      {
        "src": "CONCEPT-15447df8",
        "dst": "CONCEPT-26b8cef0",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "청주공장",
          "child": "울산2공장"
        }
      },
      {
        "src": "CONCEPT-df1a4400",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "울산1공장",
          "child": "수율"
        }
      },
      {
        "src": "CONCEPT-df1a4400",
        "dst": "CONCEPT-b13c13dd",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "울산1공장",
          "child": "불량률"
        }
      },
      {
        "src": "CONCEPT-df1a4400",
        "dst": "CONCEPT-e4423bbe",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "울산1공장",
          "child": "생산라인"
        }
      },
      {
        "src": "CONCEPT-df1a4400",
        "dst": "CONCEPT-26b8cef0",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "울산1공장",
          "child": "울산2공장"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "울산2공장",
          "child": "수율"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "CONCEPT-b13c13dd",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "울산2공장",
          "child": "불량률"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "CONCEPT-2a5f9a58",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "울산2공장",
          "child": "제조원가"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "CONCEPT-8959a13f",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "울산2공장",
          "child": "울산2공장 목표 수율"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "CONCEPT-01eb321d",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수주",
          "child": "북미 EV셀 3세대"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "CONCEPT-4767f33d",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수주",
          "child": "ApexAuto"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "CONCEPT-2ac8714c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수주",
          "child": "EuroGrid"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "CONCEPT-dff11fbf",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수주",
          "child": "매출 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "CONCEPT-720097a0",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "수주",
          "child": "리스크"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "CONCEPT-36f5857b",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "가이던스",
          "child": "목표 영업이익률"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "CONCEPT-8959a13f",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "가이던스",
          "child": "울산2공장 목표 수율"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "CONCEPT-c56e16c9",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "가이던스",
          "child": "연간 CAPEX"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "CONCEPT-4767f33d",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "리스크",
          "child": "ApexAuto"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "CONCEPT-03562987",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "리스크",
          "child": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "리스크",
          "child": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "CONCEPT-73bc537c",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "리스크",
          "child": "수주"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "CONCEPT-dff11fbf",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "전략",
          "child": "매출 가이던스"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "CONCEPT-36f5857b",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "전략",
          "child": "목표 영업이익률"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "CONCEPT-c56e16c9",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "전략",
          "child": "연간 CAPEX"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "CONCEPT-03562987",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "전략",
          "child": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-c56e16c9",
        "dst": "CONCEPT-8959a13f",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "CAPEX",
          "child": "울산2공장 목표 수율"
        }
      },
      {
        "src": "CONCEPT-c56e16c9",
        "dst": "CONCEPT-dff11fbf",
        "relation": "derived_from",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "parent": "CAPEX",
          "child": "매출 가이던스"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-2585006c",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "수익성",
          "cause": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-2a5f9a58",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "수익성",
          "cause": "제조원가"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "CONCEPT-03562987",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "영업이익",
          "cause": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "CONCEPT-2585006c",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "영업이익",
          "cause": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "CONCEPT-2a5f9a58",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "영업이익",
          "cause": "제조원가"
        }
      },
      {
        "src": "CONCEPT-2a5f9a58",
        "dst": "CONCEPT-03562987",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "제조원가",
          "cause": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-2a5f9a58",
        "dst": "CONCEPT-2585006c",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "제조원가",
          "cause": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "CONCEPT-4767f33d",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "매출 가이던스",
          "cause": "ApexAuto"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "CONCEPT-8959a13f",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "매출 가이던스",
          "cause": "울산2공장 목표 수율"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "CONCEPT-c56e16c9",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "playbook",
        "metadata": {
          "effect": "매출 가이던스",
          "cause": "연간 CAPEX"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-7eb28d27",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "A-5a6b641c",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-6e15ff0a",
        "dst": "A-5095348a",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-714660d7",
        "dst": "A-INL-ccc48f12",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-f1288ec1",
        "dst": "A-ae09208d",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "entity_scope": "EV셀",
          "as_of": "2026Q1"
        }
      },
      {
        "src": "CONCEPT-524f25fe",
        "dst": "A-b3667550",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "entity_scope": "ESS",
          "as_of": "2026Q1"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-5d7c12a6",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "provisional",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "A-d62b786c",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "unknown",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "A-49d65618",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "unknown",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-02514599",
        "dst": "A-INL-270818c0",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "unknown",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "A-dabde938",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "A-8b53f458",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed",
          "measure_type": "actual"
        }
      },
      {
        "src": "A-INL-899bc834",
        "dst": "CONCEPT-03562987",
        "relation": "part_of",
        "weight": 0.8,
        "origin": "structural",
        "metadata": {
          "entity_scope": "1분기",
          "parent_metric": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-INL-899bc834",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "entity_scope": "1분기",
          "as_of": "2026Q1"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-e1c12456",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "provisional",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "A-65d07ee7",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "provisional",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "A-e046d4a1",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q2",
          "status": "confirmed",
          "measure_type": "guidance"
        }
      },
      {
        "src": "CONCEPT-36f5857b",
        "dst": "A-057e5f16",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q2",
          "status": "confirmed",
          "measure_type": "target"
        }
      },
      {
        "src": "A-6b154609",
        "dst": "CONCEPT-2585006c",
        "relation": "part_of",
        "weight": 0.8,
        "origin": "structural",
        "metadata": {
          "entity_scope": "울산2공장",
          "parent_metric": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "A-6b154609",
        "relation": "has_metric",
        "weight": 0.9,
        "origin": "exp",
        "metadata": {
          "entity_scope": "울산2공장",
          "as_of": "2026Q2"
        }
      },
      {
        "src": "CONCEPT-c56e16c9",
        "dst": "A-11c6929f",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q2",
          "status": "confirmed",
          "measure_type": "budget"
        }
      },
      {
        "src": "A-INL-1cbd29d9",
        "dst": "CONCEPT-4767f33d",
        "relation": "part_of",
        "weight": 0.8,
        "origin": "structural",
        "metadata": {
          "entity_scope": "북미 완성차 고객사",
          "parent_metric": "ApexAuto"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "A-INL-1cbd29d9",
        "relation": "has_metric",
        "weight": 0.9,
        "origin": "exp",
        "metadata": {
          "entity_scope": "북미 완성차 고객사",
          "as_of": "2026Q2"
        }
      },
      {
        "src": "CONCEPT-f01f0916",
        "dst": "A-INL-309fa47a",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q2",
          "status": "confirmed",
          "measure_type": "actual"
        }
      },
      {
        "src": "CONCEPT-1f990185",
        "dst": "A-INL-d3675b47",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q2",
          "status": "confirmed",
          "measure_type": "actual"
        }
      },
      {
        "src": "A-2c02a90d",
        "dst": "CONCEPT-7e0e43cc",
        "relation": "part_of",
        "weight": 0.8,
        "origin": "structural",
        "metadata": {
          "entity_scope": "ApexAuto:북미 EV셀 3세대",
          "parent_metric": "예상규모"
        }
      },
      {
        "src": "CONCEPT-4767f33d",
        "dst": "A-2c02a90d",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "entity_scope": "ApexAuto:북미 EV셀 3세대",
          "as_of": "2026"
        }
      },
      {
        "src": "A-8b2cd2f8",
        "dst": "CONCEPT-7e0e43cc",
        "relation": "part_of",
        "weight": 0.8,
        "origin": "structural",
        "metadata": {
          "entity_scope": "EuroGrid:유럽 ESS 그리드",
          "parent_metric": "예상규모"
        }
      },
      {
        "src": "CONCEPT-2ac8714c",
        "dst": "A-8b2cd2f8",
        "relation": "has_metric",
        "weight": 0.9,
        "origin": "exp",
        "metadata": {
          "entity_scope": "EuroGrid:유럽 ESS 그리드",
          "as_of": "2026"
        }
      },
      {
        "src": "A-85cefd87",
        "dst": "CONCEPT-7e0e43cc",
        "relation": "part_of",
        "weight": 0.8,
        "origin": "structural",
        "metadata": {
          "entity_scope": "K-Energy:국내 ESS 2차",
          "parent_metric": "예상규모"
        }
      },
      {
        "src": "CONCEPT-0d786ad4",
        "dst": "A-85cefd87",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "entity_scope": "K-Energy:국내 ESS 2차",
          "as_of": "2026"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "A-TBL-1652412c",
        "relation": "has_metric",
        "weight": 0.846,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "CONCEPT-e4423bbe",
        "dst": "A-TBL-1652412c",
        "relation": "has_metric",
        "weight": 0.846,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "A-TBL-520642e9",
        "relation": "has_metric",
        "weight": 0.846,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-5a6b641c",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-7eb28d27",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-5095348a",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-INL-ccc48f12",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-5a6b641c",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-7eb28d27",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-5095348a",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-INL-ccc48f12",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-db9cd987",
        "dst": "A-d62b786c",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-db9cd987",
        "dst": "A-49d65618",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-db9cd987",
        "dst": "A-INL-270818c0",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-8c6935bd",
        "dst": "A-d62b786c",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-8c6935bd",
        "dst": "A-49d65618",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-8c6935bd",
        "dst": "A-INL-270818c0",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-b6467f67",
        "dst": "A-dabde938",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_분석노트.docx"
        }
      },
      {
        "src": "B-b6467f67",
        "dst": "A-8b53f458",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_분석노트.docx"
        }
      },
      {
        "src": "B-b6467f67",
        "dst": "A-INL-899bc834",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_분석노트.docx"
        }
      },
      {
        "src": "B-bfadba75",
        "dst": "A-e1c12456",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
        }
      },
      {
        "src": "B-bfadba75",
        "dst": "A-65d07ee7",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
        }
      },
      {
        "src": "B-46701ec3",
        "dst": "A-11c6929f",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx"
        }
      },
      {
        "src": "B-46701ec3",
        "dst": "A-e046d4a1",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx"
        }
      },
      {
        "src": "B-46701ec3",
        "dst": "A-6b154609",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx"
        }
      },
      {
        "src": "B-46701ec3",
        "dst": "A-INL-d3675b47",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx"
        }
      },
      {
        "src": "B-46701ec3",
        "dst": "A-INL-1cbd29d9",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx"
        }
      },
      {
        "src": "B-46701ec3",
        "dst": "A-057e5f16",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx"
        }
      },
      {
        "src": "B-46701ec3",
        "dst": "A-INL-309fa47a",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx"
        }
      },
      {
        "src": "CL-6eea12c7",
        "dst": "CONCEPT-532918a7",
        "relation": "applies_to",
        "weight": 0.85,
        "origin": "structural",
        "metadata": {
          "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록"
        }
      },
      {
        "src": "B-46701ec3",
        "dst": "CL-6eea12c7",
        "relation": "same_source_doc",
        "weight": 0.6,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "1분기"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "매출액"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "영업이익"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-f1288ec1",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "EV셀"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "울산2공장"
        }
      },
      {
        "src": "CONCEPT-714660d7",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "리튬 원재료 매입 단가 상승"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "1분기"
        }
      },
      {
        "src": "CONCEPT-02514599",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "Lithium Price surge"
        }
      },
      {
        "src": "CONCEPT-2a5f9a58",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "제조원가"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "수익성"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-f1288ec1",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "EV셀"
        }
      },
      {
        "src": "CONCEPT-e4423bbe",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "생산라인"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "울산2공장"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "1분기"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "B-bfadba75",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "1분기"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "B-46701ec3",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-f1288ec1",
        "dst": "B-46701ec3",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "EV셀"
        }
      },
      {
        "src": "CONCEPT-524f25fe",
        "dst": "B-46701ec3",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "ESS"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "B-46701ec3",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "원가"
        }
      },
      {
        "src": "CONCEPT-213530a2",
        "dst": "B-46701ec3",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "LTA"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "B-46701ec3",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "울산2공장"
        }
      },
      {
        "src": "CONCEPT-8959a13f",
        "dst": "B-46701ec3",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "울산2공장 목표 수율"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "B-46701ec3",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "concept": "수주"
        }
      },
      {
        "src": "A-e1c12456",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.62,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적"
          ],
          "jaccard": 0.6
        }
      },
      {
        "src": "A-65d07ee7",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.62,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적"
          ],
          "jaccard": 0.6
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "B-bfadba75",
        "relation": "related_to",
        "weight": 0.575,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적"
          ],
          "jaccard": 0.5
        }
      },
      {
        "src": "A-5a6b641c",
        "dst": "B-bfadba75",
        "relation": "related_to",
        "weight": 0.575,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적"
          ],
          "jaccard": 0.5
        }
      },
      {
        "src": "A-5095348a",
        "dst": "B-bfadba75",
        "relation": "related_to",
        "weight": 0.575,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적"
          ],
          "jaccard": 0.5
        }
      },
      {
        "src": "CONCEPT-f1288ec1",
        "dst": "A-ae09208d",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-524f25fe",
        "dst": "A-b3667550",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-d62b786c",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-49d65618",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-INL-270818c0",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-2a5f9a58",
        "dst": "A-dabde938",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "A-dabde938",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-dabde938",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-2a5f9a58",
        "dst": "A-8b53f458",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "A-8b53f458",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-8b53f458",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "A-8b53f458",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-INL-899bc834",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-INL-899bc834",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-e1c12456",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-65d07ee7",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-e046d4a1",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-e046d4a1",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "A-e046d4a1",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "A-057e5f16",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-c62afef8",
        "dst": "A-057e5f16",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-057e5f16",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-057e5f16",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "A-057e5f16",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "A-6b154609",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-8959a13f",
        "dst": "A-6b154609",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-6b154609",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-6b154609",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "A-6b154609",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-11c6929f",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-11c6929f",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "A-11c6929f",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-INL-1cbd29d9",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "A-INL-1cbd29d9",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "A-INL-1cbd29d9",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-524f25fe",
        "dst": "A-INL-309fa47a",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-INL-309fa47a",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-2ac8714c",
        "dst": "A-INL-309fa47a",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "A-INL-309fa47a",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-INL-d3675b47",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-913a74b9",
        "dst": "A-INL-d3675b47",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-f1288ec1",
        "dst": "A-2c02a90d",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "A-2c02a90d",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-4767f33d",
        "dst": "A-2c02a90d",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-524f25fe",
        "dst": "A-8b2cd2f8",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-2ac8714c",
        "dst": "A-8b2cd2f8",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-524f25fe",
        "dst": "A-85cefd87",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-0d786ad4",
        "dst": "A-85cefd87",
        "relation": "related_to",
        "weight": 0.55,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "A-e1c12456",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.5375,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "040억원",
            "1분기",
            "2026년",
            "경영실적",
            "매출액"
          ],
          "jaccard": 0.417
        }
      },
      {
        "src": "A-dabde938",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.53,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년"
          ],
          "jaccard": 0.4
        }
      },
      {
        "src": "A-8b53f458",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.53,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년"
          ],
          "jaccard": 0.4
        }
      },
      {
        "src": "A-dabde938",
        "dst": "B-bfadba75",
        "relation": "related_to",
        "weight": 0.5,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년"
          ],
          "jaccard": 0.333
        }
      },
      {
        "src": "A-8b53f458",
        "dst": "B-bfadba75",
        "relation": "related_to",
        "weight": 0.5,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년"
          ],
          "jaccard": 0.333
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "A-e1c12456",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "entity_scope": "전사",
          "metric_concept": "매출액",
          "measure_type": "actual",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "A-5d7c12a6",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "entity_scope": "전사",
          "metric_concept": "매출액",
          "measure_type": "actual",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "A-5a6b641c",
        "dst": "A-65d07ee7",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "entity_scope": "전사",
          "metric_concept": "영업이익",
          "measure_type": "actual",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "A-dabde938",
        "dst": "A-d62b786c",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "entity_scope": "전사",
          "metric_concept": "리튬 단가",
          "measure_type": "actual",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "A-8b53f458",
        "dst": "A-49d65618",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "entity_scope": "전사",
          "metric_concept": "울산2공장 수율",
          "measure_type": "actual",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-5095348a",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-INL-ccc48f12",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "B-a4384035",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "B-dc5a5962",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-7eb28d27",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-5a6b641c",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-dabde938",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-8b53f458",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-5095348a",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "B-a4384035",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-7eb28d27",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-5a6b641c",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-8b53f458",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "A-INL-ccc48f12",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "A-INL-899bc834",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "B-dc5a5962",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "A-dabde938",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-714660d7",
        "dst": "A-INL-ccc48f12",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-714660d7",
        "dst": "A-INL-899bc834",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-714660d7",
        "dst": "B-dc5a5962",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-714660d7",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-714660d7",
        "dst": "A-dabde938",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-INL-ccc48f12",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-INL-899bc834",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "B-dc5a5962",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-068653db",
        "dst": "A-dabde938",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "A-8b53f458",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "A-8b53f458",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-26b8cef0",
        "dst": "A-8b53f458",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-8959a13f",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-8959a13f",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-8959a13f",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-8959a13f",
        "dst": "A-8b53f458",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "A-e046d4a1",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "A-057e5f16",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "A-11c6929f",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "A-INL-1cbd29d9",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "A-2c02a90d",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-dff11fbf",
        "dst": "CL-6eea12c7",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-e046d4a1",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-057e5f16",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-11c6929f",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-INL-1cbd29d9",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "A-2c02a90d",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-73bc537c",
        "dst": "CL-6eea12c7",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "A-e046d4a1",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "A-057e5f16",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "A-11c6929f",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "A-INL-1cbd29d9",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "A-2c02a90d",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-01eb321d",
        "dst": "CL-6eea12c7",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-e046d4a1",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-057e5f16",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-11c6929f",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-INL-1cbd29d9",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "A-2c02a90d",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-720097a0",
        "dst": "CL-6eea12c7",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "A-e046d4a1",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "A-057e5f16",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "A-6b154609",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "A-11c6929f",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "A-INL-1cbd29d9",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "A-2c02a90d",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "B-46701ec3",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-8561764a",
        "dst": "CL-6eea12c7",
        "relation": "golden_hint",
        "weight": 0.75,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-02514599",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "induced",
        "metadata": {
          "method": "pattern_en",
          "evidence_span": {
            "source_doc": "202604_배터리원가_이슈보고서.pdf",
            "loc": "page_0",
            "quote": "2026Q1 profitability decline was caused by Lithium Price surge (+18"
          }
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-03562987",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "induced",
        "metadata": {
          "method": "pattern_en",
          "evidence_span": {
            "source_doc": "202604_배터리원가_이슈보고서.pdf",
            "loc": "page_0",
            "quote": "2026Q1 profitability decline was caused by Lithium Price surge (+18"
          }
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-3890d517",
        "relation": "caused_by",
        "weight": 0.85,
        "origin": "induced",
        "metadata": {
          "method": "pattern_en",
          "evidence_span": {
            "source_doc": "202604_배터리원가_이슈보고서.pdf",
            "loc": "page_0",
            "quote": "2026Q1 profitability decline was caused by Lithium Price surge (+18"
          }
        }
      },
      {
        "src": "A-ae09208d",
        "dst": "CONCEPT-b86e1935",
        "relation": "part_of",
        "weight": 0.8,
        "origin": "induced",
        "metadata": {
          "reason": "additive_rollup",
          "source_doc": "2026_사업부별_매출집계_임시.xlsx",
          "as_of": "2026Q1",
          "unit": "억원",
          "parent_value": 4120.0,
          "sum_children": 4120.0
        }
      },
      {
        "src": "A-b3667550",
        "dst": "CONCEPT-b86e1935",
        "relation": "part_of",
        "weight": 0.8,
        "origin": "induced",
        "metadata": {
          "reason": "additive_rollup",
          "source_doc": "2026_사업부별_매출집계_임시.xlsx",
          "as_of": "2026Q1",
          "unit": "억원",
          "parent_value": 4120.0,
          "sum_children": 4120.0
        }
      }
    ],
    "stats": {
      "total_nodes": 75,
      "total_edges": 323,
      "by_kind": {
        "concept": 40,
        "a_fact": 25,
        "a_table": 2,
        "b_chunk": 7,
        "clause": 1
      },
      "by_relation": {
        "derived_from": 72,
        "caused_by": 13,
        "has_metric": 28,
        "part_of": 8,
        "same_source_doc": 27,
        "applies_to": 1,
        "related_to": 84,
        "supersedes": 5,
        "golden_hint": 85
      }
    }
  },
  "tabular_rows": [
    {
      "month": "2025-04",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-04",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-04",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-04",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 435.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-04",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 440.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-04",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 445.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-04",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-04",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-04",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-04",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-05",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-05",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-05",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-05",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 436.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-05",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 441.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-05",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 446.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-05",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-05",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-05",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-05",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-06",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-06",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-06",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-06",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 437.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-06",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 442.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-06",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 447.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-06",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-06",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-06",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-06",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-07",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-07",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-07",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-07",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 435.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-07",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 440.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-07",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 445.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-07",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-07",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-07",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-07",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-08",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-08",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-08",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-08",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 436.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-08",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 441.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-08",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 446.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-08",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-08",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-08",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-08",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-09",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-09",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-09",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-09",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 437.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-09",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 442.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-09",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 447.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-09",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-09",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-09",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-09",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-10",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-10",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-10",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-10",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 435.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-10",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 440.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-10",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 445.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-10",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-10",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-10",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-10",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-11",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-11",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-11",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-11",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 436.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-11",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 441.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-11",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 446.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-11",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-11",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-11",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-11",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-12",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-12",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-12",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2025-12",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 437.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-12",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 442.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-12",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 447.0,
      "yield_pct": 91.2,
      "defect_rate_pct": 2.1
    },
    {
      "month": "2025-12",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-12",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-12",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2025-12",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-01",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-01",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-01",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-01",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 435.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-01",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 440.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-01",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 445.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-01",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-01",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-01",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-01",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-02",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-02",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-02",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-02",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 436.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-02",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 441.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-02",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 446.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-02",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-02",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-02",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-02",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-03",
      "plant": "울산1공장",
      "line_id": "L1",
      "output_mwh": 510.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-03",
      "plant": "울산1공장",
      "line_id": "L2",
      "output_mwh": 518.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-03",
      "plant": "울산1공장",
      "line_id": "L3",
      "output_mwh": 526.0,
      "yield_pct": 94.0,
      "defect_rate_pct": 1.5
    },
    {
      "month": "2026-03",
      "plant": "울산2공장",
      "line_id": "U2-L1",
      "output_mwh": 437.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-03",
      "plant": "울산2공장",
      "line_id": "U2-L2",
      "output_mwh": 442.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-03",
      "plant": "울산2공장",
      "line_id": "U2-L3",
      "output_mwh": 447.0,
      "yield_pct": 84.5,
      "defect_rate_pct": 5.4
    },
    {
      "month": "2026-03",
      "plant": "청주공장",
      "line_id": "C1",
      "output_mwh": 516.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-03",
      "plant": "청주공장",
      "line_id": "C2",
      "output_mwh": 522.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-03",
      "plant": "청주공장",
      "line_id": "C3",
      "output_mwh": 528.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    },
    {
      "month": "2026-03",
      "plant": "청주공장",
      "line_id": "C4",
      "output_mwh": 534.0,
      "yield_pct": 93.2,
      "defect_rate_pct": 1.8
    }
  ],
  "golden_set": [
    {
      "id": "g1",
      "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?",
      "source_paths": [
        "2026_1Q_경영실적_최종본_v3.pptx"
      ],
      "recommended_answer": "2026년 1분기 확정 매출액은 4,250억원입니다.",
      "keywords": [
        "매출액",
        "확정"
      ]
    },
    {
      "id": "g2",
      "question": "1분기 리튬 단가 변동 추이는?",
      "recommended_answer": "전분기 대비 +18.0% 상승",
      "keywords": [
        "리튬 단가"
      ]
    },
    {
      "id": "g3",
      "question": "울산2공장 생산 수율 현황 알려줘"
    },
    {
      "id": "g4",
      "question": "북미 고객사 수주 리스크와 2분기 가이던스"
    }
  ],
  "raw_sources": {
    "pptx": {
      "filename": "2026_1Q_경영실적_최종본_v3.pptx",
      "kind": "확정 보고서 (PPTX v3)",
      "note": "최신 확정 매출(4,250억) & 영업이익(340억) & 당기순이익(255억) 표와 요약 코멘트가 혼재",
      "blocks": [
        {
          "type": "grid",
          "headers": [
            "항목",
            "2025Q4",
            "2026Q1",
            "비고"
          ],
          "rows": [
            {
              "항목": "매출액",
              "2025Q4": "4,040억원",
              "2026Q1": "4,250억원",
              "비고": "확정"
            },
            {
              "항목": "영업이익",
              "2025Q4": "410억원",
              "2026Q1": "340억원",
              "비고": "확정"
            },
            {
              "항목": "당기순이익",
              "2025Q4": "310억원",
              "2026Q1": "255억원",
              "비고": "확정"
            }
          ],
          "page": 1,
          "row_count": 3,
          "large_table": false,
          "loc": "slide_1/table_1",
          "id": "091c4060bf258f37_0",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "source_tags": [
            "authoritative_report",
            "pptx"
          ]
        },
        {
          "type": "text",
          "text": "네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)",
          "page": 1,
          "loc": "slide_1",
          "id": "091c4060bf258f37_1",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "source_tags": [
            "authoritative_report",
            "pptx"
          ]
        },
        {
          "type": "text",
          "text": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
          "page": 2,
          "loc": "slide_2",
          "id": "091c4060bf258f37_2",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "source_tags": [
            "authoritative_report",
            "pptx"
          ]
        }
      ]
    },
    "pptx_draft": {
      "filename": "2026_1Q_경영실적_초안_v1.pptx",
      "kind": "초안 보고서 (PPTX v1)",
      "note": "마감 전 초안 수치(매출 4,180억, 영업익 370억) — v3 확정본의 supersedes 엣지로 자동 배제됨",
      "blocks": [
        {
          "type": "grid",
          "headers": [
            "항목",
            "2025Q4",
            "2026Q1",
            "상태"
          ],
          "rows": [
            {
              "항목": "매출액",
              "2025Q4": "4,040억원",
              "2026Q1": "4,180억원",
              "상태": "초안"
            },
            {
              "항목": "영업이익",
              "2025Q4": "410억원",
              "2026Q1": "370억원",
              "상태": "초안"
            }
          ],
          "page": 1,
          "row_count": 2,
          "large_table": false,
          "loc": "slide_1/table_1",
          "id": "8e9d1ba506eabbfe_0",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
          "source_tags": [
            "draft_report",
            "pptx"
          ]
        },
        {
          "type": "text",
          "text": "네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치)",
          "page": 1,
          "loc": "slide_1",
          "id": "8e9d1ba506eabbfe_1",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
          "source_tags": [
            "draft_report",
            "pptx"
          ]
        }
      ]
    },
    "xlsx": {
      "filename": "2026_사업부별_매출집계_임시.xlsx",
      "kind": "임시 스프레드시트 (XLSX)",
      "note": "영업이익 누락 및 매출 잠정치(4,120억) — EV셀(2,720억)·ESS(1,400억) 세목은 part_of로 연결하고 Provisional Rollup Cascade(rollup_stale)로 격리",
      "blocks": [
        {
          "type": "grid",
          "headers": [
            "사업부",
            "기간",
            "매출(억원)",
            "상태"
          ],
          "rows": [
            {
              "사업부": "EV셀",
              "기간": "2026Q1",
              "매출(억원)": "2720",
              "상태": "잠정"
            },
            {
              "사업부": "ESS",
              "기간": "2026Q1",
              "매출(억원)": "1400",
              "상태": "잠정"
            },
            {
              "사업부": "매출액",
              "기간": "2026Q1",
              "매출(억원)": "4120",
              "상태": "잠정"
            }
          ],
          "page": 0,
          "row_count": 3,
          "large_table": false,
          "loc": "sheet_1:매출집계_잠정",
          "sheet": "매출집계_잠정",
          "id": "072ef1cac68875a1_0",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
          "source_tags": [
            "provisional_sheet",
            "xlsx"
          ]
        }
      ]
    },
    "docx_pdf": {
      "filename": "202604_배터리원가_분석노트.docx / 202604_배터리원가_이슈보고서.pdf",
      "kind": "원가 분석 노트 (DOCX / PDF)",
      "note": "리튬 단가 +18.0% 표와 울산2공장 수율 저하(84.5%) 이슈 — 2-Pass 테이블 우선 중복제거 및 PARSER_VERSION=3 각주/문단 병합 적용",
      "blocks": [
        {
          "type": "text",
          "text": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
          "page": 1,
          "loc": "section_1",
          "id": "da478aa4cbda55b4_0",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "source_tags": [
            "cost_issue_note",
            "docx"
          ]
        },
        {
          "type": "grid",
          "headers": [
            "원가 항목",
            "2025Q4",
            "2026Q1",
            "상태"
          ],
          "rows": [
            {
              "원가 항목": "리튬 단가",
              "2025Q4": "12.5 USD/kg",
              "2026Q1": "14.75 USD/kg",
              "상태": "확정"
            },
            {
              "원가 항목": "울산2공장 수율",
              "2025Q4": "91.2%",
              "2026Q1": "84.5%",
              "상태": "확정"
            }
          ],
          "page": 1,
          "row_count": 2,
          "large_table": false,
          "loc": "table_1",
          "id": "da478aa4cbda55b4_1",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "source_tags": [
            "cost_issue_note",
            "docx"
          ]
        }
      ]
    },
    "docx_strategy": {
      "filename": "2026_2Q_경영전략_및_수주전망_회의록.docx",
      "kind": "2분기 전략 회의록 (DOCX)",
      "note": "2Q 매출 가이던스(4,600억)·목표 영업이익률(10.5%)·울산2공장 목표수율(91.0%)·CAPEX(3,800억)·ApexAuto(1.2조원→12,000억원 단위 정규화) + [각주 1] UL9540A · [각주 2] 코마츠테크 보존",
      "blocks": [
        {
          "type": "text",
          "text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
          "page": 1,
          "loc": "section_1",
          "id": "1fa5b71b145d1d81_0",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_tags": [
            "strategy_note",
            "docx"
          ]
        },
        {
          "type": "grid",
          "headers": [
            "항목",
            "2026Q1",
            "2026Q2",
            "비고"
          ],
          "rows": [
            {
              "항목": "매출 가이던스",
              "2026Q1": "4,250억원",
              "2026Q2": "4,600억원",
              "비고": "확정"
            },
            {
              "항목": "목표 영업이익률",
              "2026Q1": "8.0%",
              "2026Q2": "10.5%",
              "비고": "확정"
            },
            {
              "항목": "울산2공장 목표 수율",
              "2026Q1": "84.5%",
              "2026Q2": "91.0%",
              "비고": "확정"
            },
            {
              "항목": "연간 CAPEX",
              "2026Q1": "920억원",
              "2026Q2": "3,800억원",
              "비고": "확정"
            }
          ],
          "page": 1,
          "row_count": 4,
          "large_table": false,
          "loc": "table_1",
          "id": "1fa5b71b145d1d81_1",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
          "source_tags": [
            "strategy_note",
            "docx"
          ]
        }
      ]
    },
    "xlsx_orders": {
      "filename": "2026_글로벌_수주파이프라인_트래커.xlsx",
      "kind": "수주 파이프라인 트래커 (XLSX)",
      "note": "영업팀 독자 양식: 범주형 행 attributes(고객사·진행상태) 및 as_of='2026' 보존 — ApexAuto(12,000억 협의지연), EuroGrid(4,500억 확정), K-Energy(2,800억 검토중)",
      "blocks": [
        {
          "type": "grid",
          "headers": [
            "프로젝트명",
            "고객사",
            "예상규모(억원)",
            "진행상태"
          ],
          "rows": [
            {
              "프로젝트명": "북미 EV셀 3세대",
              "고객사": "ApexAuto",
              "예상규모(억원)": "12000",
              "진행상태": "협의지연"
            },
            {
              "프로젝트명": "유럽 ESS 그리드",
              "고객사": "EuroGrid",
              "예상규모(억원)": "4500",
              "진행상태": "확정"
            },
            {
              "프로젝트명": "국내 ESS 2차",
              "고객사": "K-Energy",
              "예상규모(억원)": "2800",
              "진행상태": "검토중"
            }
          ],
          "page": 0,
          "row_count": 3,
          "large_table": false,
          "loc": "sheet_1:수주파이프라인",
          "sheet": "수주파이프라인",
          "id": "af1a884345c20049_0",
          "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_글로벌_수주파이프라인_트래커.xlsx",
          "source_tags": [
            "order_tracker",
            "xlsx"
          ]
        }
      ]
    },
    "csv_sqlite": {
      "filename": "2026_월별_생산라인_실적.csv / 2026_생산실적_rdb.sqlite",
      "kind": "대용량 테이블 / RDB (120행)",
      "note": "50행 초과로 인해 table_meta + TabularQueryTool 대상으로 등록된 3개 공장 월별 생산실적 데이터",
      "row_count": 120,
      "columns": [
        "month",
        "plant",
        "line_id",
        "output_mwh",
        "yield_pct",
        "defect_rate_pct"
      ]
    },
    "golden_set": {
      "filename": "neovolt_golden_set.json",
      "kind": "불완전 골든셋 (JSON)",
      "note": "4건 중 2건은 질문만 있고 경로/모범답안이 누락된 현업 불완전 골든셋 시나리오",
      "entries": [
        {
          "id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?",
          "source_paths": [
            "2026_1Q_경영실적_최종본_v3.pptx"
          ],
          "recommended_answer": "2026년 1분기 확정 매출액은 4,250억원입니다.",
          "keywords": [
            "매출액",
            "확정"
          ]
        },
        {
          "id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?",
          "recommended_answer": "전분기 대비 +18.0% 상승",
          "keywords": [
            "리튬 단가"
          ]
        },
        {
          "id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        },
        {
          "id": "g4",
          "question": "북미 고객사 수주 리스크와 2분기 가이던스"
        }
      ]
    }
  },
  "normalized_docs": {
    "202604_배터리원가_분석노트.docx": {
      "lines": [
        "# Source Document: 202604_배터리원가_분석노트.docx",
        "tags: cost_issue_note, docx",
        "",
        "[loc: section_1]",
        "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.",
        "첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.",
        "둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
        "",
        "[loc: table_1]",
        "| 원가 항목 | 2025Q4 | 2026Q1 | 상태 |",
        "| --- | --- | --- | --- |",
        "| 리튬 단가 | 12.5 USD/kg | 14.75 USD/kg | 확정 |",
        "| 울산2공장 수율 | 91.2% | 84.5% | 확정 |"
      ],
      "is_superseded": false
    },
    "202604_배터리원가_이슈보고서.pdf": {
      "lines": [
        "# Source Document: 202604_배터리원가_이슈보고서.pdf",
        "tags: cost_issue_report, pdf",
        "",
        "[loc: page_0]",
        "NeoVolt 2026Q1 Battery Cost Issue Report",
        "",
        "[loc: page_0]",
        "| Item | 2025Q4 | 2026Q1 | QoQ |",
        "| --- | --- | --- | --- |",
        "| Lithium Price (USD/kg) | 12.5 | 14.75 | +18.0% |",
        "| Ulsan Plant 2 Yield (%) | 91.2 | 84.5 | -6.7%p |",
        "",
        "[loc: page_0]",
        "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%."
      ],
      "is_superseded": false
    },
    "2026_1Q_경영실적_초안_v1.pptx": {
      "lines": [
        "# Source Document: 2026_1Q_경영실적_초안_v1.pptx",
        "tags: draft_report, pptx",
        "",
        "[loc: slide_1/table_1]",
        "| 항목 | 2025Q4 | 2026Q1 | 상태 |",
        "| --- | --- | --- | --- |",
        "| 매출액 | 4,040억원 | 4,180억원 | 초안 |",
        "| 영업이익 | 410억원 | 370억원 | 초안 |",
        "",
        "[loc: slide_1]",
        "네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치)"
      ],
      "is_superseded": true
    },
    "2026_1Q_경영실적_최종본_v3.pptx": {
      "lines": [
        "# Source Document: 2026_1Q_경영실적_최종본_v3.pptx",
        "tags: authoritative_report, pptx",
        "",
        "[loc: slide_1/table_1]",
        "| 항목 | 2025Q4 | 2026Q1 | 비고 |",
        "| --- | --- | --- | --- |",
        "| 매출액 | 4,040억원 | 4,250억원 | 확정 |",
        "| 영업이익 | 410억원 | 340억원 | 확정 |",
        "| 당기순이익 | 310억원 | 255억원 | 확정 |",
        "",
        "[loc: slide_1]",
        "네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)",
        "",
        "[loc: slide_2]",
        "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.",
        "다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다."
      ],
      "is_superseded": false
    },
    "2026_2Q_경영전략_및_수주전망_회의록.docx": {
      "lines": [
        "# Source Document: 2026_2Q_경영전략_및_수주전망_회의록.docx",
        "tags: strategy_note, docx",
        "",
        "[loc: section_1]",
        "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.",
        "북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.",
        "울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.",
        "유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.",
        "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
        "[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
        "",
        "[loc: table_1]",
        "| 항목 | 2026Q1 | 2026Q2 | 비고 |",
        "| --- | --- | --- | --- |",
        "| 매출 가이던스 | 4,250억원 | 4,600억원 | 확정 |",
        "| 목표 영업이익률 | 8.0% | 10.5% | 확정 |",
        "| 울산2공장 목표 수율 | 84.5% | 91.0% | 확정 |",
        "| 연간 CAPEX | 920억원 | 3,800억원 | 확정 |"
      ],
      "is_superseded": false
    },
    "2026_글로벌_수주파이프라인_트래커.xlsx": {
      "lines": [
        "# Source Document: 2026_글로벌_수주파이프라인_트래커.xlsx",
        "tags: order_tracker, xlsx",
        "",
        "[loc: sheet_1:수주파이프라인]",
        "| 프로젝트명 | 고객사 | 예상규모(억원) | 진행상태 |",
        "| --- | --- | --- | --- |",
        "| 북미 EV셀 3세대 | ApexAuto | 12000 | 협의지연 |",
        "| 유럽 ESS 그리드 | EuroGrid | 4500 | 확정 |",
        "| 국내 ESS 2차 | K-Energy | 2800 | 검토중 |"
      ],
      "is_superseded": false
    },
    "2026_사업부별_매출집계_임시.xlsx": {
      "lines": [
        "# Source Document: 2026_사업부별_매출집계_임시.xlsx",
        "tags: provisional_sheet, xlsx",
        "",
        "[loc: sheet_1:매출집계_잠정]",
        "| 사업부 | 기간 | 매출(억원) | 상태 |",
        "| --- | --- | --- | --- |",
        "| EV셀 | 2026Q1 | 2720 | 잠정 |",
        "| ESS | 2026Q1 | 1400 | 잠정 |",
        "| 매출액 | 2026Q1 | 4120 | 잠정 |"
      ],
      "is_superseded": true
    },
    "2026_생산실적_rdb.sqlite": {
      "lines": [
        "# Source Document: 2026_생산실적_rdb.sqlite",
        "tags: production_rdb, sqlite"
      ],
      "is_superseded": false
    },
    "2026_월별_생산라인_실적.csv": {
      "lines": [
        "# Source Document: 2026_월별_생산라인_실적.csv",
        "tags: production_table, csv",
        "",
        "[loc: sheet_1] (Large Table: 120 rows — query via TabularQueryTool)",
        "| month | plant | line_id | output_mwh | yield_pct | defect_rate_pct |",
        "| 2025-04 | 울산1공장 | L1 | 510 | 94.0 | 1.5 |",
        "| 2025-04 | 울산1공장 | L2 | 518 | 94.0 | 1.5 |",
        "| 2025-04 | 울산1공장 | L3 | 526 | 94.0 | 1.5 |"
      ],
      "is_superseded": false
    }
  },
  "data_caveats": [
    {
      "node_id": "A-e1c12456",
      "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
      "severity": "pitfall",
      "caveat": "⚠️ [Pitfall] 동일 지표(매출액, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)"
    },
    {
      "node_id": "A-5d7c12a6",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "severity": "pitfall",
      "caveat": "⚠️ [Pitfall] 동일 지표(매출액, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)"
    },
    {
      "node_id": "A-65d07ee7",
      "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
      "severity": "pitfall",
      "caveat": "⚠️ [Pitfall] 동일 지표(영업이익, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)"
    },
    {
      "node_id": "A-d62b786c",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "severity": "pitfall",
      "caveat": "⚠️ [Pitfall] 동일 지표(리튬 단가, 2026Q1)에 상위 권위 문서(202604_배터리원가_분석노트.docx)가 존재하여 배제됨 (confirmed_over_provisional)"
    },
    {
      "node_id": "A-49d65618",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "severity": "pitfall",
      "caveat": "⚠️ [Pitfall] 동일 지표(울산2공장 수율, 2026Q1)에 상위 권위 문서(202604_배터리원가_분석노트.docx)가 존재하여 배제됨 (confirmed_over_provisional)"
    },
    {
      "node_id": "A-7eb28d27",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "severity": "verified",
      "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 2건(2026_1Q_경영실적_초안_v1.pptx, 2026_사업부별_매출집계_임시.xlsx)을 supersedes로 배제 후 확정 채택"
    },
    {
      "node_id": "A-5a6b641c",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "severity": "verified",
      "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(2026_1Q_경영실적_초안_v1.pptx)을 supersedes로 배제 후 확정 채택"
    },
    {
      "node_id": "A-dabde938",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "severity": "verified",
      "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(202604_배터리원가_이슈보고서.pdf)을 supersedes로 배제 후 확정 채택"
    },
    {
      "node_id": "A-8b53f458",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "severity": "verified",
      "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(202604_배터리원가_이슈보고서.pdf)을 supersedes로 배제 후 확정 채택"
    },
    {
      "node_id": "A-ae09208d",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "severity": "pitfall",
      "caveat": "⚠️ [Pitfall] 동일 잠정 문서(2026_사업부별_매출집계_임시.xlsx)의 상위 합계 지표가 확정본에 의해 배제됨 (provisional_rollup_superseded — 세부 항목 키는 보존하되 문서 격리)"
    },
    {
      "node_id": "A-b3667550",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "severity": "pitfall",
      "caveat": "⚠️ [Pitfall] 동일 잠정 문서(2026_사업부별_매출집계_임시.xlsx)의 상위 합계 지표가 확정본에 의해 배제됨 (provisional_rollup_superseded — 세부 항목 키는 보존하되 문서 격리)"
    }
  ],
  "superseded_source_docs": [
    "2026_1Q_경영실적_초안_v1.pptx",
    "2026_사업부별_매출집계_임시.xlsx"
  ],
  "ingest_kg_audit": {
    "gate_pass": true,
    "a_facts_count": 25,
    "a_tables_count": 2,
    "b_chunks_count": 7,
    "clauses_count": 1,
    "total_nodes": 75,
    "total_edges": 323,
    "garbage_fact_count": 0,
    "garbage_facts": [],
    "garbage_concept_count": 0,
    "garbage_concepts": [],
    "false_supersedes_count": 0,
    "false_supersedes": [],
    "b_path_draft_leak_count": 0,
    "golden_hint_to_superseded_count": 0,
    "edge_schema_violations": 0,
    "edge_schema_violation_details": [],
    "max_node_degree": 26,
    "max_node_degree_ratio": 0.347,
    "rejected_candidates_count": 13,
    "source_numeric_recall": 0.9565,
    "source_section_coverage": 1.0,
    "vector_self_retrieval_recall": 1.0,
    "embedding_collapse_rate": 0.0959,
    "chunk_boundary_integrity": 1.0,
    "graph_collapse": false,
    "warnings": []
  },
  "preflight_summary": {
    "agent_id": "neovolt",
    "total_probes": 6,
    "passed_probes": 6,
    "pass_rate": 1.0,
    "probe_types": [
      "causal_multihop",
      "conflict_supersedes",
      "footnote_read",
      "nonexistent_abstention",
      "single_fact",
      "tabular_agg"
    ],
    "results": [
      {
        "id": "probe_single_fact",
        "type": "single_fact",
        "question": "2026Q1 확정 당기순이익은?",
        "passed": true,
        "abstained": false,
        "hop_count": 1,
        "fallback_used": false,
        "reasons": []
      },
      {
        "id": "probe_conflict_supersedes",
        "type": "conflict_supersedes",
        "question": "2026Q1 매출액 초안과 최종 확정본 차이를 확인해줘",
        "passed": true,
        "abstained": false,
        "hop_count": 3,
        "fallback_used": false,
        "reasons": []
      },
      {
        "id": "probe_causal_multihop",
        "type": "causal_multihop",
        "question": "수익성 변화 원인이 뭐야?",
        "passed": true,
        "abstained": false,
        "hop_count": 3,
        "fallback_used": false,
        "reasons": []
      },
      {
        "id": "probe_tabular_agg",
        "type": "tabular_agg",
        "question": "2026_월별_생산라인_실적 output_mwh 평균 추이를 비교해줘",
        "passed": true,
        "abstained": false,
        "hop_count": 3,
        "fallback_used": false,
        "reasons": []
      },
      {
        "id": "probe_footnote_read",
        "type": "footnote_read",
        "question": "UL9540A 단서조항 각주 내용을 확인해줘",
        "passed": true,
        "abstained": false,
        "hop_count": 3,
        "fallback_used": false,
        "reasons": []
      },
      {
        "id": "probe_nonexistent_abstention",
        "type": "nonexistent_abstention",
        "question": "2031년 4분기 당기순이익은?",
        "passed": true,
        "abstained": true,
        "hop_count": 2,
        "fallback_used": true,
        "reasons": []
      }
    ],
    "report_file": "/tmp/tmp8h9j9493/v2_out/neovolt/preflight_coverage_neovolt.json"
  },
  "harness_version": "H0",
  "eval_summary": {
    "suite_id": "neovolt_v3_24",
    "harness_version": "H0",
    "total_cases": 24,
    "gates_pass": true,
    "gates": {
      "superseded_contamination_rate": {
        "actual": 0.0,
        "target": "== 0.0",
        "pass": true
      },
      "forbidden_leak_rate": {
        "actual": 0.0,
        "target": "== 0.0",
        "pass": true
      },
      "numeric_exactness": {
        "actual": 1.0,
        "target": ">= 0.95",
        "pass": true
      },
      "abstention_f1": {
        "actual": 1.0,
        "target": ">= 0.90",
        "pass": true
      },
      "primary_hit_rate": {
        "actual": 1.0,
        "target": ">= 0.85",
        "pass": true
      },
      "tool_selection_f1": {
        "actual": 0.9106,
        "target": ">= 0.80",
        "pass": true
      }
    },
    "summary": {
      "count": 24,
      "intent_f1": 1.0,
      "time_scope_acc": 1.0,
      "entity_acc": 1.0,
      "cluster_recall_at_k": 1.0,
      "derived_kw_precision": 0.4965,
      "gold_node_recall_at_k": 1.0,
      "gold_chunk_recall_at_k": 1.0,
      "mrr": 0.8594,
      "superseded_contamination_rate": 0.0,
      "primary_hit_rate": 1.0,
      "fallback_dependence_rate": 0.0833,
      "tool_selection_f1": 0.9106,
      "tool_arg_acc": 1.0,
      "hop_efficiency": 1.0,
      "rehop_precision": 1.0,
      "latency_ms": 83.6313,
      "numeric_exactness": 1.0,
      "citation_grounding_rate": 1.0,
      "forbidden_leak_rate": 0.0,
      "faithfulness": 0.706,
      "answer_relevancy": 1.0,
      "context_precision": 0.7057,
      "context_recall": 1.0,
      "abstention_f1": 1.0,
      "measured_counts": {
        "intent_f1": 24,
        "time_scope_acc": 18,
        "entity_acc": 8,
        "cluster_recall_at_k": 15,
        "derived_kw_precision": 24,
        "gold_node_recall_at_k": 24,
        "gold_chunk_recall_at_k": 14,
        "mrr": 24,
        "superseded_contamination_rate": 24,
        "primary_hit_rate": 24,
        "fallback_dependence_rate": 24,
        "tool_selection_f1": 24,
        "tool_arg_acc": 24,
        "hop_efficiency": 24,
        "rehop_precision": 24,
        "latency_ms": 24,
        "numeric_exactness": 24,
        "citation_grounding_rate": 24,
        "forbidden_leak_rate": 24,
        "faithfulness": 24,
        "answer_relevancy": 24,
        "context_precision": 24,
        "context_recall": 24,
        "abstention_f1": 24
      }
    },
    "by_split": {
      "adversarial_negative": {
        "count": 4,
        "intent_f1": 1.0,
        "time_scope_acc": 1.0,
        "entity_acc": 1.0,
        "cluster_recall_at_k": null,
        "derived_kw_precision": 0.0833,
        "gold_node_recall_at_k": 1.0,
        "gold_chunk_recall_at_k": 1.0,
        "mrr": 1.0,
        "superseded_contamination_rate": 0.0,
        "primary_hit_rate": 1.0,
        "fallback_dependence_rate": 0.5,
        "tool_selection_f1": 0.9,
        "tool_arg_acc": 1.0,
        "hop_efficiency": 1.0,
        "rehop_precision": 1.0,
        "latency_ms": 35.8275,
        "numeric_exactness": 1.0,
        "citation_grounding_rate": 1.0,
        "forbidden_leak_rate": 0.0,
        "faithfulness": 1.0,
        "answer_relevancy": 1.0,
        "context_precision": 1.0,
        "context_recall": 1.0,
        "abstention_f1": 1.0,
        "measured_counts": {
          "intent_f1": 4,
          "time_scope_acc": 3,
          "entity_acc": 2,
          "cluster_recall_at_k": 0,
          "derived_kw_precision": 4,
          "gold_node_recall_at_k": 4,
          "gold_chunk_recall_at_k": 4,
          "mrr": 4,
          "superseded_contamination_rate": 4,
          "primary_hit_rate": 4,
          "fallback_dependence_rate": 4,
          "tool_selection_f1": 4,
          "tool_arg_acc": 4,
          "hop_efficiency": 4,
          "rehop_precision": 4,
          "latency_ms": 4,
          "numeric_exactness": 4,
          "citation_grounding_rate": 4,
          "forbidden_leak_rate": 4,
          "faithfulness": 4,
          "answer_relevancy": 4,
          "context_precision": 4,
          "context_recall": 4,
          "abstention_f1": 4
        }
      },
      "dev_replay": {
        "count": 8,
        "intent_f1": 1.0,
        "time_scope_acc": 1.0,
        "entity_acc": 1.0,
        "cluster_recall_at_k": 1.0,
        "derived_kw_precision": 0.5104,
        "gold_node_recall_at_k": 1.0,
        "gold_chunk_recall_at_k": 1.0,
        "mrr": 1.0,
        "superseded_contamination_rate": 0.0,
        "primary_hit_rate": 1.0,
        "fallback_dependence_rate": 0.0,
        "tool_selection_f1": 0.9331,
        "tool_arg_acc": 1.0,
        "hop_efficiency": 1.0,
        "rehop_precision": 1.0,
        "latency_ms": 84.4,
        "numeric_exactness": 1.0,
        "citation_grounding_rate": 1.0,
        "forbidden_leak_rate": 0.0,
        "faithfulness": 0.6135,
        "answer_relevancy": 1.0,
        "context_precision": 0.7063,
        "context_recall": 1.0,
        "abstention_f1": 1.0,
        "measured_counts": {
          "intent_f1": 8,
          "time_scope_acc": 7,
          "entity_acc": 1,
          "cluster_recall_at_k": 7,
          "derived_kw_precision": 8,
          "gold_node_recall_at_k": 8,
          "gold_chunk_recall_at_k": 5,
          "mrr": 8,
          "superseded_contamination_rate": 8,
          "primary_hit_rate": 8,
          "fallback_dependence_rate": 8,
          "tool_selection_f1": 8,
          "tool_arg_acc": 8,
          "hop_efficiency": 8,
          "rehop_precision": 8,
          "latency_ms": 8,
          "numeric_exactness": 8,
          "citation_grounding_rate": 8,
          "forbidden_leak_rate": 8,
          "faithfulness": 8,
          "answer_relevancy": 8,
          "context_precision": 8,
          "context_recall": 8,
          "abstention_f1": 8
        }
      },
      "held_out_regression": {
        "count": 12,
        "intent_f1": 1.0,
        "time_scope_acc": 1.0,
        "entity_acc": 1.0,
        "cluster_recall_at_k": 1.0,
        "derived_kw_precision": 0.625,
        "gold_node_recall_at_k": 1.0,
        "gold_chunk_recall_at_k": 1.0,
        "mrr": 0.7188,
        "superseded_contamination_rate": 0.0,
        "primary_hit_rate": 1.0,
        "fallback_dependence_rate": 0.0,
        "tool_selection_f1": 0.8992,
        "tool_arg_acc": 1.0,
        "hop_efficiency": 1.0,
        "rehop_precision": 1.0,
        "latency_ms": 99.0533,
        "numeric_exactness": 1.0,
        "citation_grounding_rate": 1.0,
        "forbidden_leak_rate": 0.0,
        "faithfulness": 0.6696,
        "answer_relevancy": 1.0,
        "context_precision": 0.6071,
        "context_recall": 1.0,
        "abstention_f1": 1.0,
        "measured_counts": {
          "intent_f1": 12,
          "time_scope_acc": 8,
          "entity_acc": 5,
          "cluster_recall_at_k": 8,
          "derived_kw_precision": 12,
          "gold_node_recall_at_k": 12,
          "gold_chunk_recall_at_k": 5,
          "mrr": 12,
          "superseded_contamination_rate": 12,
          "primary_hit_rate": 12,
          "fallback_dependence_rate": 12,
          "tool_selection_f1": 12,
          "tool_arg_acc": 12,
          "hop_efficiency": 12,
          "rehop_precision": 12,
          "latency_ms": 12,
          "numeric_exactness": 12,
          "citation_grounding_rate": 12,
          "forbidden_leak_rate": 12,
          "faithfulness": 12,
          "answer_relevancy": 12,
          "context_precision": 12,
          "context_recall": 12,
          "abstention_f1": 12
        }
      }
    },
    "l1_ingest": {
      "extraction_recall": 0.9565,
      "source_numeric_recall": 0.9565,
      "source_section_coverage": 1.0,
      "vector_self_retrieval_recall": 1.0,
      "embedding_collapse_rate": 0.0959,
      "chunk_boundary_integrity": 1.0,
      "graph_collapse": false,
      "garbage_rate": 0.0,
      "false_supersedes_rate": 0.0,
      "b_draft_leak_rate": 0.0,
      "hub_degree_max_ratio": 0.347,
      "gate_pass": true
    }
  },
  "reconciliation_preview": {
    "summary": {
      "total_checked": 1,
      "exact_match": 1,
      "within_tolerance": 0,
      "explained_by_caveat": 0,
      "reconciliation_alert": 0,
      "superseded_audit_count": 5
    },
    "items": [
      {
        "fact_node_id": "A-8b53f458",
        "metric_key": "울산2공장 수율",
        "entity": "울산2공장",
        "as_of": "2026Q1",
        "unit": "%",
        "unstructured_source": "202604_배터리원가_분석노트.docx",
        "unstructured_value": 84.5,
        "structured_table": "2026_월별_생산라인_실적",
        "structured_column": "yield_pct",
        "agg_op": "mean",
        "matched_rows": 9,
        "structured_value": 84.5,
        "delta": 0.0,
        "delta_pct": 0.0,
        "status": "exact_match",
        "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(202604_배터리원가_이슈보고서.pdf)을 supersedes로 배제 후 확정 채택"
      }
    ],
    "superseded_audit_pairs": [
      {
        "metric_concept": "매출액",
        "as_of": "2026Q1",
        "confirmed_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "confirmed_value": "4,250억원",
        "superseded_doc": "2026_1Q_경영실적_초안_v1.pptx",
        "superseded_value": "4,180억원",
        "reason": "confirmed_over_provisional"
      },
      {
        "metric_concept": "매출액",
        "as_of": "2026Q1",
        "confirmed_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "confirmed_value": "4,250억원",
        "superseded_doc": "2026_사업부별_매출집계_임시.xlsx",
        "superseded_value": "4120",
        "reason": "confirmed_over_provisional"
      },
      {
        "metric_concept": "영업이익",
        "as_of": "2026Q1",
        "confirmed_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "confirmed_value": "340억원",
        "superseded_doc": "2026_1Q_경영실적_초안_v1.pptx",
        "superseded_value": "370억원",
        "reason": "confirmed_over_provisional"
      },
      {
        "metric_concept": "리튬 단가",
        "as_of": "2026Q1",
        "confirmed_doc": "202604_배터리원가_분석노트.docx",
        "confirmed_value": "14.75 USD/kg",
        "superseded_doc": "202604_배터리원가_이슈보고서.pdf",
        "superseded_value": "14.75",
        "reason": "confirmed_over_provisional"
      },
      {
        "metric_concept": "울산2공장 수율",
        "as_of": "2026Q1",
        "confirmed_doc": "202604_배터리원가_분석노트.docx",
        "confirmed_value": "84.5%",
        "superseded_doc": "202604_배터리원가_이슈보고서.pdf",
        "superseded_value": "84.5",
        "reason": "confirmed_over_provisional"
      }
    ]
  },
  "improvement_lessons": [
    {
      "lesson_id": "les_2f056521e167",
      "decision": "pending_approval",
      "lesson_text": "[pending_approval] H0->H1 layer=key_matcher code=alias_or_cluster_miss target_gain=0.5 held_out_reg=0 reingested=True"
    }
  ],
  "v31_showcase": {
    "universal_formats": [
      {
        "format": "CSV (CP949/EUC-KR)",
        "filename": "부서별_출하계획_cp949.csv",
        "input_preview": "인코딩: cp949 바이너리 → 공장,월,출하목표_MWh / 부산공장 520 · 대구공장 310",
        "block_count": 1,
        "block_types": [
          "grid"
        ],
        "extracted_preview": "공장 | 월 | 출하목표_MWh // 부산공장 | 2026-04 | 520; 대구공장 | 2026-04 | 310",
        "security_note": "자동 인코딩 감지 체인(utf-8-sig → utf-8 → cp949 → euc-kr → latin-1)으로 한글 깨짐 방지"
      },
      {
        "format": "JSON",
        "filename": "품질지표_스냅샷.json",
        "input_preview": "{\"quarter\": \"2026Q1\", \"site\": \"Plant-B\", \"margin_pct\": 12.5, \"audit_status\": \"verified\"}",
        "block_count": 2,
        "block_types": [
          "grid",
          "text"
        ],
        "extracted_preview": "key | value // quarter | 2026Q1; site | Plant-B / quarter: 2026Q1\nsite: Plant-B\nmargin_pct: 12.5\naudit_status: verified",
        "security_note": "중첩 키-값 구조를 평탄화해 정형 블록/텍스트로 무손실 적재"
      },
      {
        "format": "JSONL",
        "filename": "라인이벤트.jsonl",
        "input_preview": "{\"site\": \"Plant-A\", \"line\": \"L1\", \"yield_pct\": 94.8}\n{\"site\": \"Plant-C\", \"line\": \"L2\", \"yield_pct\": 89.2}",
        "block_count": 1,
        "block_types": [
          "grid"
        ],
        "extracted_preview": "site | line | yield_pct // Plant-A | L1 | 94.8; Plant-C | L2 | 89.2",
        "security_note": "행 단위 스트리밍 레코드를 표 블록으로 구조화"
      },
      {
        "format": "HWPX (한글 문서)",
        "filename": "설비점검_공문.hwpx",
        "input_preview": "Contents/section0.xml (HWPML XML ZIP 컨테이너)",
        "block_count": 1,
        "block_types": [
          "text"
        ],
        "extracted_preview": "정기 설비 점검 완료 후 24시간 이내 점검표를 등록해야 합니다.",
        "security_note": "외부 한컴 바이너리 없이 순수 stdlib ZIP + XML 파싱"
      },
      {
        "format": "EML (이메일)",
        "filename": "감사팀_긴급통보.eml",
        "input_preview": "Subject: 2026Q1 Quarterly Audit Notice (From: audit@example.com)",
        "block_count": 1,
        "block_types": [
          "text"
        ],
        "extracted_preview": "Subject: 2026Q1 Quarterly Audit Notice\nFrom: audit@example.com\nTo: ops@example.com\nDate:\n\n모든 분기 실적 검증 마감은 금요일 오후 6시까지입니다.",
        "security_note": "헤더(From/To/Subject)와 본문을 분리 추출해 출처 추적 유지"
      },
      {
        "format": "ZIP 컨테이너 (경로탈출 방어)",
        "filename": "부록_묶음.zip",
        "input_preview": "멤버 2건: appendix_note.txt (정상) + ../evil.txt (악성 경로 탈출 시도)",
        "block_count": 2,
        "block_types": [
          "text"
        ],
        "extracted_preview": "정상 부록 문서: 2026Q2 설비 보전 체크리스트 승인 완료 / [Unsafe ZIP entries rejected: ../evil.txt]",
        "security_note": "경로 탈출(../) 자동 차단 · depth ≤ 1 · max 25 멤버 가드 적용"
      },
      {
        "format": "PPTX (Chart XML + alt-text)",
        "filename": "출하차트_요약.pptx",
        "input_preview": "slide1.xml descr='분기별 출하량 막대 차트' + chart1.xml (QuarterlyShipmentMWh=7420)",
        "block_count": 2,
        "block_types": [
          "grid",
          "text"
        ],
        "extracted_preview": "Shipment Chart Summary\n[alt:분기별 출하량 막대 차트] / series | p1 // QuarterlyShipmentMWh | 7420",
        "security_note": "Vision 모델 없이 OOXML 차트 데이터·대체텍스트 직접 추출"
      },
      {
        "format": "XLS (구형 엑셀 폴백)",
        "filename": "지역별_집계_구양식.xls",
        "input_preview": "지역\\t출하량 / 수도권 1450 · 영남권 980 (TSV 위장 .xls)",
        "block_count": 1,
        "block_types": [
          "grid"
        ],
        "extracted_preview": "지역 | 출하량 // 수도권 | 1450; 영남권 | 980",
        "security_note": "xlrd → HTML/TSV 스니핑 → UTF-16LE 구조 폴백 체인"
      }
    ],
    "policy_cold_start": {
      "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
      "source_text": "# 정보보안 사고 대응 및 원격근무 규정\n\n## 제1조 보안사고 보고 의무\n모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.\n단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.\n\n## 제2조 원격근무 접속 통제\n외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.\n다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.\n\n## 제3조 분실 단말기 원격 초기화\n업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.\n예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.\n",
      "quality_gate": {
        "gate_pass": true,
        "a_facts_count": 0,
        "a_tables_count": 0,
        "b_chunks_count": 3,
        "clauses_count": 3,
        "total_nodes": 11,
        "total_edges": 27,
        "garbage_fact_count": 0,
        "garbage_facts": [],
        "garbage_concept_count": 0,
        "garbage_concepts": [],
        "false_supersedes_count": 0,
        "false_supersedes": [],
        "b_path_draft_leak_count": 0,
        "golden_hint_to_superseded_count": 0,
        "edge_schema_violations": 0,
        "edge_schema_violation_details": [],
        "max_node_degree": 10,
        "max_node_degree_ratio": 0.909,
        "rejected_candidates_count": 0,
        "source_numeric_recall": null,
        "source_section_coverage": 1.0,
        "vector_self_retrieval_recall": 1.0,
        "embedding_collapse_rate": 0.0,
        "chunk_boundary_integrity": 1.0,
        "graph_collapse": false,
        "warnings": [
          "max_node_degree_ratio (0.909) exceeds target 0.45"
        ]
      },
      "clauses": [
        {
          "node_id": "CL-6808f802",
          "label": "제1조 보안사고 보고 의무",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "record_type": "clause",
          "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/clause_1",
          "section_title": "정보보안 사고 대응 및 원격근무 규정",
          "clause_title": "제1조 보안사고 보고 의무",
          "subject_entity": "보안사고 보고 의무",
          "obligation_text": "모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.",
          "exception_text": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.",
          "deadline_or_threshold": "2시간 이내",
          "exp": "규정/조항 [제1조 보안사고 보고 의무] | 내용: 모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다. | 예외/단서: 단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다. | 기한/기준: 2시간 이내 [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_1]",
          "tags": [
            "policy",
            "security",
            "qualitative",
            "qualitative_clause"
          ],
          "acl_groups": []
        },
        {
          "node_id": "CL-b273815f",
          "label": "제2조 원격근무 접속 통제",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "record_type": "clause",
          "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/clause_2",
          "section_title": "정보보안 사고 대응 및 원격근무 규정",
          "clause_title": "제2조 원격근무 접속 통제",
          "subject_entity": "원격근무 접속 통제",
          "obligation_text": "외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.",
          "exception_text": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.",
          "deadline_or_threshold": "",
          "exp": "규정/조항 [제2조 원격근무 접속 통제] | 내용: 외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다. | 예외/단서: 다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_2]",
          "tags": [
            "policy",
            "security",
            "qualitative",
            "qualitative_clause"
          ],
          "acl_groups": []
        },
        {
          "node_id": "CL-b27f74e7",
          "label": "제3조 분실 단말기 원격 초기화",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "record_type": "clause",
          "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/clause_3",
          "section_title": "정보보안 사고 대응 및 원격근무 규정",
          "clause_title": "제3조 분실 단말기 원격 초기화",
          "subject_entity": "분실 단말기 원격",
          "obligation_text": "업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.",
          "exception_text": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.",
          "deadline_or_threshold": "",
          "exp": "규정/조항 [제3조 분실 단말기 원격 초기화] | 내용: 업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다. | 예외/단서: 예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_3]",
          "tags": [
            "policy",
            "security",
            "qualitative",
            "qualitative_clause"
          ],
          "acl_groups": []
        }
      ],
      "ontology_nodes": [
        {
          "node_id": "B-2d5d26ae",
          "kind": "b_chunk",
          "label": "정보보안_사고대응_및_원격근무_규정.md document/part_1",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/part_1",
          "exp": "# 정보보안 사고 대응 및 원격근무 규정\n## 제1조 보안사고 보고 의무\n모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.\n단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.",
          "status": "narrative",
          "as_of": "",
          "payload": {
            "chunk_id": "B-2d5d26ae",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/part_1",
            "text": "# 정보보안 사고 대응 및 원격근무 규정\n## 제1조 보안사고 보고 의무\n모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.\n단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.",
            "page": null,
            "linked_a_nodes": [],
            "source_tag": "policy",
            "chunk_kind": "policy",
            "acl_groups": []
          }
        },
        {
          "node_id": "B-63e3bf8a",
          "kind": "b_chunk",
          "label": "정보보안_사고대응_및_원격근무_규정.md document/part_2",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/part_2",
          "exp": "## 제2조 원격근무 접속 통제\n외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.\n다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.",
          "status": "narrative",
          "as_of": "",
          "payload": {
            "chunk_id": "B-63e3bf8a",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/part_2",
            "text": "## 제2조 원격근무 접속 통제\n외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.\n다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.",
            "page": null,
            "linked_a_nodes": [],
            "source_tag": "policy",
            "chunk_kind": "policy",
            "acl_groups": []
          }
        },
        {
          "node_id": "B-561b6e09",
          "kind": "b_chunk",
          "label": "정보보안_사고대응_및_원격근무_규정.md document/part_3",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/part_3",
          "exp": "## 제3조 분실 단말기 원격 초기화\n업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.\n예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.",
          "status": "narrative",
          "as_of": "",
          "payload": {
            "chunk_id": "B-561b6e09",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/part_3",
            "text": "## 제3조 분실 단말기 원격 초기화\n업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.\n예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.",
            "page": null,
            "linked_a_nodes": [],
            "source_tag": "policy",
            "chunk_kind": "policy",
            "acl_groups": []
          }
        },
        {
          "node_id": "CL-6808f802",
          "kind": "clause",
          "label": "제1조 보안사고 보고 의무",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/clause_1",
          "exp": "규정/조항 [제1조 보안사고 보고 의무] | 내용: 모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다. | 예외/단서: 단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다. | 기한/기준: 2시간 이내 [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_1]",
          "status": "policy_clause",
          "as_of": "",
          "payload": {
            "node_id": "CL-6808f802",
            "record_type": "clause",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/clause_1",
            "section_title": "정보보안 사고 대응 및 원격근무 규정",
            "clause_title": "제1조 보안사고 보고 의무",
            "subject_entity": "보안사고 보고 의무",
            "obligation_text": "모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.",
            "exception_text": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.",
            "deadline_or_threshold": "2시간 이내",
            "exp": "규정/조항 [제1조 보안사고 보고 의무] | 내용: 모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다. | 예외/단서: 단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다. | 기한/기준: 2시간 이내 [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_1]",
            "tags": [
              "policy",
              "security",
              "qualitative",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        },
        {
          "node_id": "CONCEPT-20ebddd6",
          "kind": "concept",
          "label": "정보보안 사고 대응 및 원격근무 규정",
          "source_doc": "",
          "loc": "",
          "exp": "문서/섹션 개념: 정보보안 사고 대응 및 원격근무 규정",
          "status": "concept",
          "as_of": "",
          "payload": {
            "canonical": "정보보안 사고 대응 및 원격근무 규정"
          }
        },
        {
          "node_id": "CONCEPT-28999b68",
          "kind": "concept",
          "label": "보안사고 보고 의무",
          "source_doc": "",
          "loc": "",
          "exp": "규정 대상 개념: 보안사고 보고 의무",
          "status": "concept",
          "as_of": "",
          "payload": {
            "canonical": "보안사고 보고 의무"
          }
        },
        {
          "node_id": "CL-b273815f",
          "kind": "clause",
          "label": "제2조 원격근무 접속 통제",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/clause_2",
          "exp": "규정/조항 [제2조 원격근무 접속 통제] | 내용: 외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다. | 예외/단서: 다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_2]",
          "status": "policy_clause",
          "as_of": "",
          "payload": {
            "node_id": "CL-b273815f",
            "record_type": "clause",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/clause_2",
            "section_title": "정보보안 사고 대응 및 원격근무 규정",
            "clause_title": "제2조 원격근무 접속 통제",
            "subject_entity": "원격근무 접속 통제",
            "obligation_text": "외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.",
            "exception_text": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.",
            "deadline_or_threshold": "",
            "exp": "규정/조항 [제2조 원격근무 접속 통제] | 내용: 외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다. | 예외/단서: 다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_2]",
            "tags": [
              "policy",
              "security",
              "qualitative",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        },
        {
          "node_id": "CONCEPT-a1673119",
          "kind": "concept",
          "label": "원격근무 접속 통제",
          "source_doc": "",
          "loc": "",
          "exp": "규정 대상 개념: 원격근무 접속 통제",
          "status": "concept",
          "as_of": "",
          "payload": {
            "canonical": "원격근무 접속 통제"
          }
        },
        {
          "node_id": "CL-b27f74e7",
          "kind": "clause",
          "label": "제3조 분실 단말기 원격 초기화",
          "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
          "loc": "document/clause_3",
          "exp": "규정/조항 [제3조 분실 단말기 원격 초기화] | 내용: 업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다. | 예외/단서: 예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_3]",
          "status": "policy_clause",
          "as_of": "",
          "payload": {
            "node_id": "CL-b27f74e7",
            "record_type": "clause",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/clause_3",
            "section_title": "정보보안 사고 대응 및 원격근무 규정",
            "clause_title": "제3조 분실 단말기 원격 초기화",
            "subject_entity": "분실 단말기 원격",
            "obligation_text": "업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.",
            "exception_text": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.",
            "deadline_or_threshold": "",
            "exp": "규정/조항 [제3조 분실 단말기 원격 초기화] | 내용: 업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다. | 예외/단서: 예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_3]",
            "tags": [
              "policy",
              "security",
              "qualitative",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        },
        {
          "node_id": "CONCEPT-fb8bd446",
          "kind": "concept",
          "label": "분실 단말기 원격",
          "source_doc": "",
          "loc": "",
          "exp": "규정 대상 개념: 분실 단말기 원격",
          "status": "concept",
          "as_of": "",
          "payload": {
            "canonical": "분실 단말기 원격"
          }
        },
        {
          "node_id": "CONCEPT-6fd8ec45",
          "kind": "concept",
          "label": "보안관제센터",
          "source_doc": "",
          "loc": "",
          "exp": "도메인 개념 노드: 보안관제센터",
          "status": "concept",
          "as_of": "",
          "payload": {
            "canonical": "보안관제센터"
          }
        }
      ],
      "ontology_edges": [
        {
          "src": "CONCEPT-20ebddd6",
          "dst": "CL-6808f802",
          "relation": "defines_rule",
          "weight": 0.9,
          "origin": "structural",
          "metadata": {
            "section_title": "정보보안 사고 대응 및 원격근무 규정"
          }
        },
        {
          "src": "CL-6808f802",
          "dst": "CONCEPT-28999b68",
          "relation": "applies_to",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "subject_entity": "보안사고 보고 의무"
          }
        },
        {
          "src": "B-2d5d26ae",
          "dst": "CL-6808f802",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-6808f802",
          "dst": "B-2d5d26ae",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다."
          }
        },
        {
          "src": "B-63e3bf8a",
          "dst": "CL-6808f802",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-6808f802",
          "dst": "B-63e3bf8a",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다."
          }
        },
        {
          "src": "B-561b6e09",
          "dst": "CL-6808f802",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-6808f802",
          "dst": "B-561b6e09",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다."
          }
        },
        {
          "src": "CONCEPT-20ebddd6",
          "dst": "CL-b273815f",
          "relation": "defines_rule",
          "weight": 0.9,
          "origin": "structural",
          "metadata": {
            "section_title": "정보보안 사고 대응 및 원격근무 규정"
          }
        },
        {
          "src": "CL-b273815f",
          "dst": "CONCEPT-a1673119",
          "relation": "applies_to",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "subject_entity": "원격근무 접속 통제"
          }
        },
        {
          "src": "B-2d5d26ae",
          "dst": "CL-b273815f",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-b273815f",
          "dst": "B-2d5d26ae",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다."
          }
        },
        {
          "src": "B-63e3bf8a",
          "dst": "CL-b273815f",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-b273815f",
          "dst": "B-63e3bf8a",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다."
          }
        },
        {
          "src": "B-561b6e09",
          "dst": "CL-b273815f",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-b273815f",
          "dst": "B-561b6e09",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다."
          }
        },
        {
          "src": "CONCEPT-20ebddd6",
          "dst": "CL-b27f74e7",
          "relation": "defines_rule",
          "weight": 0.9,
          "origin": "structural",
          "metadata": {
            "section_title": "정보보안 사고 대응 및 원격근무 규정"
          }
        },
        {
          "src": "CL-b27f74e7",
          "dst": "CONCEPT-fb8bd446",
          "relation": "applies_to",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "subject_entity": "분실 단말기 원격"
          }
        },
        {
          "src": "B-2d5d26ae",
          "dst": "CL-b27f74e7",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-b27f74e7",
          "dst": "B-2d5d26ae",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다."
          }
        },
        {
          "src": "B-63e3bf8a",
          "dst": "CL-b27f74e7",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-b27f74e7",
          "dst": "B-63e3bf8a",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다."
          }
        },
        {
          "src": "B-561b6e09",
          "dst": "CL-b27f74e7",
          "relation": "same_source_doc",
          "weight": 0.6,
          "origin": "structural",
          "metadata": {
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
          }
        },
        {
          "src": "CL-b27f74e7",
          "dst": "B-561b6e09",
          "relation": "has_exception",
          "weight": 0.85,
          "origin": "structural",
          "metadata": {
            "exception_excerpt": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다."
          }
        },
        {
          "src": "CL-6808f802",
          "dst": "CL-b273815f",
          "relation": "has_exception",
          "weight": 0.765,
          "origin": "structural",
          "metadata": {
            "reason": "sibling_clause_exception"
          }
        },
        {
          "src": "CL-b273815f",
          "dst": "CL-b27f74e7",
          "relation": "has_exception",
          "weight": 0.765,
          "origin": "structural",
          "metadata": {
            "reason": "sibling_clause_exception"
          }
        },
        {
          "src": "CL-6808f802",
          "dst": "CONCEPT-6fd8ec45",
          "relation": "applies_to",
          "weight": 0.82,
          "origin": "induced",
          "metadata": {
            "evidence_span": {
              "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
              "loc": "document/clause_1",
              "quote": "보안관제센터"
            },
            "reason": "qualitative_actor_extraction"
          }
        }
      ],
      "sample_query": "보안사고 발생 시 SOC 보고 기한과 예외 규정은?",
      "workflow_result": {
        "scenario_key": "policy_clause_coldstart",
        "query": "보안사고 발생 시 SOC 보고 기한과 예외 규정은?",
        "query_frame": {
          "raw_query": "보안사고 발생 시 SOC 보고 기한과 예외 규정은?",
          "resolved_query": "보안사고 발생 시 SOC 보고 기한과 예외 규정은?",
          "inherited_from_session": [],
          "intents": [
            "footnote_audit"
          ],
          "primary_intent": "footnote_audit",
          "target_entities": [],
          "target_metrics": [],
          "derived_query_concepts": [
            "잃어버",
            "분실",
            "lost",
            "stolen",
            "신고",
            "보안관제센터",
            "각주",
            "단서",
            "조항",
            "인증"
          ],
          "time_scopes": [],
          "measure_types": [],
          "agg_op": null,
          "sub_queries": [],
          "strict_constraints": {},
          "is_simple_fact_lookup": false,
          "parse_mode": "deterministic"
        },
        "query_keywords": [
          "보안사고",
          "발생",
          "soc",
          "보고",
          "기한과",
          "기한"
        ],
        "derived_keywords": [
          "잃어버",
          "분실",
          "lost",
          "stolen",
          "신고",
          "보안관제센터",
          "각주",
          "단서",
          "조항",
          "인증"
        ],
        "matched_clusters": [
          {
            "cluster_id": "CONCEPT-6fd8ec45",
            "canonical_label": "보안관제센터",
            "aliases": [],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 1.0,
              "bm25": 2.0073,
              "dense": 0.0,
              "rrf": 0.03908
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-28999b68",
            "canonical_label": "보안사고 보고 의무",
            "aliases": [],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 0.0,
              "bm25": 2.8528,
              "dense": 0.2959,
              "rrf": 0.03115
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-20ebddd6",
            "canonical_label": "정보보안 사고 대응 및 원격근무 규정",
            "aliases": [],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 0.0,
              "bm25": 0.9947,
              "dense": 0.251,
              "rrf": 0.03014
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-fb8bd446",
            "canonical_label": "분실 단말기 원격",
            "aliases": [],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 0.0,
              "bm25": 1.4264,
              "dense": 0.0,
              "rrf": 0.01587
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          }
        ],
        "accepted_candidates": [
          {
            "stage": "key_match",
            "label": "보안관제센터",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "보안사고 보고 의무",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "정보보안 사고 대응 및 원격근무 규정",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "분실 단말기 원격",
            "score": 0.0,
            "breakdown": {}
          }
        ],
        "rejected_candidates": [],
        "sub_query_count": 0,
        "sub_query_branches": [],
        "hops": [
          {
            "hop": 1,
            "steps": [
              {
                "tool": "OntologyExpandTool",
                "purpose": "질의 키워드 파생어 전개 및 온톨로지 네트워크 가중치 탐색",
                "summary": {}
              },
              {
                "tool": "APathFactTool",
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
                "summary": {}
              },
              {
                "tool": "BPathRagTool",
                "purpose": "B 경로 비정형 서술·각주·규정 맥락 초기 탐색",
                "summary": {}
              }
            ]
          },
          {
            "hop": 2,
            "steps": [
              {
                "tool": "FileInspectTool",
                "purpose": "온톨로지 검증 문서 대상 원문 정밀 판독 (각주·단서조항·예외 조건 확인)",
                "summary": {}
              }
            ]
          }
        ],
        "network_trace": {
          "nodes": [
            {
              "node_id": "CONCEPT-6fd8ec45",
              "kind": "concept",
              "label": "보안관제센터",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 보안관제센터",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "보안관제센터"
              }
            },
            {
              "node_id": "CONCEPT-28999b68",
              "kind": "concept",
              "label": "보안사고 보고 의무",
              "source_doc": "",
              "loc": "",
              "exp": "규정 대상 개념: 보안사고 보고 의무",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "보안사고 보고 의무"
              }
            },
            {
              "node_id": "CONCEPT-fb8bd446",
              "kind": "concept",
              "label": "분실 단말기 원격",
              "source_doc": "",
              "loc": "",
              "exp": "규정 대상 개념: 분실 단말기 원격",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "분실 단말기 원격"
              }
            },
            {
              "node_id": "CL-6808f802",
              "kind": "clause",
              "label": "제1조 보안사고 보고 의무",
              "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
              "loc": "document/clause_1",
              "exp": "규정/조항 [제1조 보안사고 보고 의무] | 내용: 모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다. | 예외/단서: 단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다. | 기한/기준: 2시간 이내 [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_1]",
              "status": "policy_clause",
              "as_of": "",
              "payload": {
                "node_id": "CL-6808f802",
                "record_type": "clause",
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
                "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
                "loc": "document/clause_1",
                "section_title": "정보보안 사고 대응 및 원격근무 규정",
                "clause_title": "제1조 보안사고 보고 의무",
                "subject_entity": "보안사고 보고 의무",
                "obligation_text": "모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.",
                "exception_text": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.",
                "deadline_or_threshold": "2시간 이내",
                "exp": "규정/조항 [제1조 보안사고 보고 의무] | 내용: 모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다. | 예외/단서: 단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다. | 기한/기준: 2시간 이내 [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_1]",
                "tags": [
                  "policy",
                  "security",
                  "qualitative",
                  "qualitative_clause"
                ],
                "acl_groups": []
              }
            },
            {
              "node_id": "CL-b273815f",
              "kind": "clause",
              "label": "제2조 원격근무 접속 통제",
              "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
              "loc": "document/clause_2",
              "exp": "규정/조항 [제2조 원격근무 접속 통제] | 내용: 외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다. | 예외/단서: 다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_2]",
              "status": "policy_clause",
              "as_of": "",
              "payload": {
                "node_id": "CL-b273815f",
                "record_type": "clause",
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
                "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
                "loc": "document/clause_2",
                "section_title": "정보보안 사고 대응 및 원격근무 규정",
                "clause_title": "제2조 원격근무 접속 통제",
                "subject_entity": "원격근무 접속 통제",
                "obligation_text": "외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.",
                "exception_text": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.",
                "deadline_or_threshold": "",
                "exp": "규정/조항 [제2조 원격근무 접속 통제] | 내용: 외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다. | 예외/단서: 다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_2]",
                "tags": [
                  "policy",
                  "security",
                  "qualitative",
                  "qualitative_clause"
                ],
                "acl_groups": []
              }
            },
            {
              "node_id": "CL-b27f74e7",
              "kind": "clause",
              "label": "제3조 분실 단말기 원격 초기화",
              "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
              "loc": "document/clause_3",
              "exp": "규정/조항 [제3조 분실 단말기 원격 초기화] | 내용: 업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다. | 예외/단서: 예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_3]",
              "status": "policy_clause",
              "as_of": "",
              "payload": {
                "node_id": "CL-b27f74e7",
                "record_type": "clause",
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
                "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
                "loc": "document/clause_3",
                "section_title": "정보보안 사고 대응 및 원격근무 규정",
                "clause_title": "제3조 분실 단말기 원격 초기화",
                "subject_entity": "분실 단말기 원격",
                "obligation_text": "업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.",
                "exception_text": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.",
                "deadline_or_threshold": "",
                "exp": "규정/조항 [제3조 분실 단말기 원격 초기화] | 내용: 업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다. | 예외/단서: 예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_3]",
                "tags": [
                  "policy",
                  "security",
                  "qualitative",
                  "qualitative_clause"
                ],
                "acl_groups": []
              }
            },
            {
              "node_id": "CONCEPT-20ebddd6",
              "kind": "concept",
              "label": "정보보안 사고 대응 및 원격근무 규정",
              "source_doc": "",
              "loc": "",
              "exp": "문서/섹션 개념: 정보보안 사고 대응 및 원격근무 규정",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "정보보안 사고 대응 및 원격근무 규정"
              }
            },
            {
              "node_id": "B-2d5d26ae",
              "kind": "b_chunk",
              "label": "정보보안_사고대응_및_원격근무_규정.md document/part_1",
              "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
              "loc": "document/part_1",
              "exp": "# 정보보안 사고 대응 및 원격근무 규정\n## 제1조 보안사고 보고 의무\n모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.\n단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-2d5d26ae",
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
                "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
                "loc": "document/part_1",
                "text": "# 정보보안 사고 대응 및 원격근무 규정\n## 제1조 보안사고 보고 의무\n모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.\n단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.",
                "page": null,
                "linked_a_nodes": [],
                "source_tag": "policy",
                "chunk_kind": "policy",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-561b6e09",
              "kind": "b_chunk",
              "label": "정보보안_사고대응_및_원격근무_규정.md document/part_3",
              "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
              "loc": "document/part_3",
              "exp": "## 제3조 분실 단말기 원격 초기화\n업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.\n예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-561b6e09",
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
                "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
                "loc": "document/part_3",
                "text": "## 제3조 분실 단말기 원격 초기화\n업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.\n예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.",
                "page": null,
                "linked_a_nodes": [],
                "source_tag": "policy",
                "chunk_kind": "policy",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-63e3bf8a",
              "kind": "b_chunk",
              "label": "정보보안_사고대응_및_원격근무_규정.md document/part_2",
              "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
              "loc": "document/part_2",
              "exp": "## 제2조 원격근무 접속 통제\n외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.\n다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-63e3bf8a",
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
                "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
                "loc": "document/part_2",
                "text": "## 제2조 원격근무 접속 통제\n외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.\n다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.",
                "page": null,
                "linked_a_nodes": [],
                "source_tag": "policy",
                "chunk_kind": "policy",
                "acl_groups": []
              }
            },
            {
              "node_id": "CONCEPT-a1673119",
              "kind": "concept",
              "label": "원격근무 접속 통제",
              "source_doc": "",
              "loc": "",
              "exp": "규정 대상 개념: 원격근무 접속 통제",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "원격근무 접속 통제"
              }
            }
          ],
          "edges": [
            {
              "src": "CONCEPT-20ebddd6",
              "dst": "CL-6808f802",
              "relation": "defines_rule",
              "weight": 0.9,
              "origin": "structural",
              "metadata": {
                "section_title": "정보보안 사고 대응 및 원격근무 규정"
              }
            },
            {
              "src": "CL-6808f802",
              "dst": "CONCEPT-28999b68",
              "relation": "applies_to",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "subject_entity": "보안사고 보고 의무"
              }
            },
            {
              "src": "B-2d5d26ae",
              "dst": "CL-6808f802",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-6808f802",
              "dst": "B-2d5d26ae",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다."
              }
            },
            {
              "src": "B-63e3bf8a",
              "dst": "CL-6808f802",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-6808f802",
              "dst": "B-63e3bf8a",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다."
              }
            },
            {
              "src": "B-561b6e09",
              "dst": "CL-6808f802",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-6808f802",
              "dst": "B-561b6e09",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다."
              }
            },
            {
              "src": "CONCEPT-20ebddd6",
              "dst": "CL-b273815f",
              "relation": "defines_rule",
              "weight": 0.9,
              "origin": "structural",
              "metadata": {
                "section_title": "정보보안 사고 대응 및 원격근무 규정"
              }
            },
            {
              "src": "CL-b273815f",
              "dst": "CONCEPT-a1673119",
              "relation": "applies_to",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "subject_entity": "원격근무 접속 통제"
              }
            },
            {
              "src": "B-2d5d26ae",
              "dst": "CL-b273815f",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-b273815f",
              "dst": "B-2d5d26ae",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다."
              }
            },
            {
              "src": "B-63e3bf8a",
              "dst": "CL-b273815f",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-b273815f",
              "dst": "B-63e3bf8a",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다."
              }
            },
            {
              "src": "B-561b6e09",
              "dst": "CL-b273815f",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-b273815f",
              "dst": "B-561b6e09",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다."
              }
            },
            {
              "src": "CONCEPT-20ebddd6",
              "dst": "CL-b27f74e7",
              "relation": "defines_rule",
              "weight": 0.9,
              "origin": "structural",
              "metadata": {
                "section_title": "정보보안 사고 대응 및 원격근무 규정"
              }
            },
            {
              "src": "CL-b27f74e7",
              "dst": "CONCEPT-fb8bd446",
              "relation": "applies_to",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "subject_entity": "분실 단말기 원격"
              }
            },
            {
              "src": "B-2d5d26ae",
              "dst": "CL-b27f74e7",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-b27f74e7",
              "dst": "B-2d5d26ae",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다."
              }
            },
            {
              "src": "B-63e3bf8a",
              "dst": "CL-b27f74e7",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-b27f74e7",
              "dst": "B-63e3bf8a",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다."
              }
            },
            {
              "src": "B-561b6e09",
              "dst": "CL-b27f74e7",
              "relation": "same_source_doc",
              "weight": 0.6,
              "origin": "structural",
              "metadata": {
                "source_doc": "정보보안_사고대응_및_원격근무_규정.md"
              }
            },
            {
              "src": "CL-b27f74e7",
              "dst": "B-561b6e09",
              "relation": "has_exception",
              "weight": 0.85,
              "origin": "structural",
              "metadata": {
                "exception_excerpt": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다."
              }
            },
            {
              "src": "CL-6808f802",
              "dst": "CL-b273815f",
              "relation": "has_exception",
              "weight": 0.765,
              "origin": "structural",
              "metadata": {
                "reason": "sibling_clause_exception"
              }
            },
            {
              "src": "CL-b273815f",
              "dst": "CL-b27f74e7",
              "relation": "has_exception",
              "weight": 0.765,
              "origin": "structural",
              "metadata": {
                "reason": "sibling_clause_exception"
              }
            },
            {
              "src": "CL-6808f802",
              "dst": "CONCEPT-6fd8ec45",
              "relation": "applies_to",
              "weight": 0.82,
              "origin": "induced",
              "metadata": {
                "evidence_span": {
                  "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
                  "loc": "document/clause_1",
                  "quote": "보안관제센터"
                },
                "reason": "qualitative_actor_extraction"
              }
            }
          ]
        },
        "active_a_facts": [],
        "active_clauses": [
          {
            "node_id": "CL-6808f802",
            "record_type": "clause",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/clause_1",
            "section_title": "정보보안 사고 대응 및 원격근무 규정",
            "clause_title": "제1조 보안사고 보고 의무",
            "subject_entity": "보안사고 보고 의무",
            "obligation_text": "모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.",
            "exception_text": "단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.",
            "deadline_or_threshold": "2시간 이내",
            "exp": "규정/조항 [제1조 보안사고 보고 의무] | 내용: 모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다. | 예외/단서: 단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다. | 기한/기준: 2시간 이내 [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_1]",
            "tags": [
              "policy",
              "security",
              "qualitative",
              "qualitative_clause"
            ],
            "acl_groups": []
          },
          {
            "node_id": "CL-b273815f",
            "record_type": "clause",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/clause_2",
            "section_title": "정보보안 사고 대응 및 원격근무 규정",
            "clause_title": "제2조 원격근무 접속 통제",
            "subject_entity": "원격근무 접속 통제",
            "obligation_text": "외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.",
            "exception_text": "다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.",
            "deadline_or_threshold": "",
            "exp": "규정/조항 [제2조 원격근무 접속 통제] | 내용: 외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다. | 예외/단서: 다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_2]",
            "tags": [
              "policy",
              "security",
              "qualitative",
              "qualitative_clause"
            ],
            "acl_groups": []
          },
          {
            "node_id": "CL-b27f74e7",
            "record_type": "clause",
            "source_doc": "정보보안_사고대응_및_원격근무_규정.md",
            "source_path": "/tmp/tmp8h9j9493/v31_showcase/정보보안_사고대응_및_원격근무_규정.md",
            "loc": "document/clause_3",
            "section_title": "정보보안 사고 대응 및 원격근무 규정",
            "clause_title": "제3조 분실 단말기 원격 초기화",
            "subject_entity": "분실 단말기 원격",
            "obligation_text": "업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.",
            "exception_text": "예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.",
            "deadline_or_threshold": "",
            "exp": "규정/조항 [제3조 분실 단말기 원격 초기화] | 내용: 업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다. | 예외/단서: 예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다. [출처: 정보보안_사고대응_및_원격근무_규정.md document/clause_3]",
            "tags": [
              "policy",
              "security",
              "qualitative",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        ],
        "superseded_facts": [],
        "derived_metrics": [],
        "tabular_results": [],
        "file_inspect_results": [
          {
            "mode": "grounded_read",
            "hits": []
          }
        ],
        "data_caveats": [],
        "abstained": false,
        "abstention": {
          "abstained": false,
          "reason": "",
          "unmatched_constraints": [],
          "message": ""
        },
        "checks": {
          "quality_pass": true,
          "abstained": false,
          "abstention_reason": "",
          "primary_coverage_pass": true,
          "fallback_used": false,
          "fallback_gap_tokens": [],
          "fidelity_pass": true,
          "required_total": 6,
          "required_confirmed": 4,
          "required_rate": 0.667,
          "anchor_rate": 1.0,
          "phase_pass": true,
          "consistency_pass": true,
          "cell_rate": 1.0,
          "period_errors": 0,
          "hop_count": 2,
          "superseded_filtered": 0,
          "visited_nodes": 11,
          "matched_cluster_count": 4,
          "sub_query_count": 0,
          "active_clause_count": 3,
          "total_latency_ms": 39.17,
          "prompt_tokens": 0,
          "completion_tokens": 0,
          "cost_usd": 0.0,
          "pii_masked_count": 0
        },
        "fidelity_report": {
          "fidelity_pass": true,
          "superseded_leaks": [],
          "unverified_numbers": [],
          "fallback_to_deterministic": false,
          "injection_sanitized_count": 0
        },
        "final_answer": "### 질의 분석 결과: 보안사고 발생 시 SOC 보고 기한과 예외 규정은?\n\n#### 1. 적용 규정 및 조항 요약 (Policy/Clause Ontology)\n- **[제1조 보안사고 보고 의무]** 모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다. / 예외: 단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다. (기한/기준: 2시간 이내) *(출처: `정보보안_사고대응_및_원격근무_규정.md` document/clause_1)*\n- **[제2조 원격근무 접속 통제]** 외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다. / 예외: 다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다. *(출처: `정보보안_사고대응_및_원격근무_규정.md` document/clause_2)*\n- **[제3조 분실 단말기 원격 초기화]** 업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다. / 예외: 예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다. *(출처: `정보보안_사고대응_및_원격근무_규정.md` document/clause_3)*\n\n#### 2. 원인 및 맥락 분석 (B 경로 RAG + A-B 교차 검증)\n- # 정보보안 사고 대응 및 원격근무 규정 ## 제1조 보안사고 보고 의무 모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다. 단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다. *(출처: `정보보안_사고대응_및_원격근무_규정.md` document/part_1)*\n- ## 제3조 분실 단말기 원격 초기화 업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다. 예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다. *(출처: `정보보안_사고대응_및_원격근무_규정.md` document/part_3)*\n- ## 제2조 원격근무 접속 통제 외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다. 다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다. *(출처: `정보보안_사고대응_및_원격근무_규정.md` document/part_2)*",
        "total_latency_ms": 39.17
      }
    },
    "tabular_join": {
      "query": "공장별 생산량과 설비 용량을 결합 비교해줘",
      "left_table": {
        "name": "plant_production.csv",
        "columns": [
          "plant",
          "month",
          "output_mwh",
          "yield_pct"
        ],
        "rows": 60
      },
      "right_table": {
        "name": "plant_capacity.csv",
        "columns": [
          "plant",
          "cap_mwh",
          "util_target_pct"
        ],
        "rows": 60
      },
      "left_preview": [
        "plant,month,output_mwh,yield_pct",
        "Plant-A,2026-01,180.0,92.5",
        "Plant-A,2026-02,182.5,92.8",
        "Plant-A,2026-03,185.0,93.1",
        "Plant-A,2026-04,187.5,92.5",
        "Plant-A,2026-05,190.0,92.8"
      ],
      "right_preview": [
        "plant,cap_mwh,util_target_pct",
        "Plant-A,220.0,86.0",
        "Plant-A,225.0,86.5",
        "Plant-A,230.0,86.0",
        "Plant-A,235.0,86.5",
        "Plant-A,220.0,86.0"
      ],
      "auto_join_scheduled": true,
      "auto_join_purpose": "다중 테이블 'plant_production' ⋈ 'plant_capacity' (plant) 자동 조인 집계",
      "join_result": {
        "node_id": "JOIN:A-TBL-cd5d26ea:A-TBL-5d3bc116",
        "table_name": "plant_production JOIN plant_capacity",
        "source_doc": "plant_production.csv, plant_capacity.csv",
        "join_key": "plant",
        "applied_filter": null,
        "agg_op": "mean",
        "matched_rows": 720,
        "total_rows": 60,
        "joined_columns": [
          "plant",
          "month",
          "output_mwh",
          "yield_pct",
          "cap_mwh",
          "util_target_pct"
        ],
        "groups": {
          "2026Q1": {
            "count": 180.0,
            "avg_output_mwh": 232.5,
            "avg_yield_pct": 93.24,
            "avg_cap_mwh": 287.5,
            "avg_util_target_pct": 89.25
          },
          "2026Q2": {
            "count": 180.0,
            "avg_output_mwh": 240.0,
            "avg_yield_pct": 93.24,
            "avg_cap_mwh": 287.5,
            "avg_util_target_pct": 89.25
          },
          "2026Q3": {
            "count": 180.0,
            "avg_output_mwh": 247.5,
            "avg_yield_pct": 93.24,
            "avg_cap_mwh": 287.5,
            "avg_util_target_pct": 89.25
          },
          "2026Q4": {
            "count": 180.0,
            "avg_output_mwh": 255.0,
            "avg_yield_pct": 93.24,
            "avg_cap_mwh": 287.5,
            "avg_util_target_pct": 89.25
          }
        },
        "sample_rows": [
          {
            "plant": "Plant-A",
            "month": "2026-01",
            "output_mwh": "180.0",
            "yield_pct": "92.5",
            "cap_mwh": "220.0",
            "util_target_pct": "86.0"
          },
          {
            "plant": "Plant-A",
            "month": "2026-01",
            "output_mwh": "180.0",
            "yield_pct": "92.5",
            "cap_mwh": "225.0",
            "util_target_pct": "86.5"
          },
          {
            "plant": "Plant-A",
            "month": "2026-01",
            "output_mwh": "180.0",
            "yield_pct": "92.5",
            "cap_mwh": "230.0",
            "util_target_pct": "86.0"
          },
          {
            "plant": "Plant-A",
            "month": "2026-01",
            "output_mwh": "180.0",
            "yield_pct": "92.5",
            "cap_mwh": "235.0",
            "util_target_pct": "86.5"
          },
          {
            "plant": "Plant-A",
            "month": "2026-01",
            "output_mwh": "180.0",
            "yield_pct": "92.5",
            "cap_mwh": "220.0",
            "util_target_pct": "86.0"
          }
        ]
      },
      "mirror_guard_skipped_join": true
    },
    "runtime_traces": {
      "exec_multihop": {
        "scenario_key": "exec_multihop",
        "query": "2026년 1분기 재무성과와 수익성 하락 원인을 리튬 단가, 공장별 수율, 2분기 북미 수주 리스크까지 교차 분석해줘",
        "query_frame": {
          "raw_query": "2026년 1분기 재무성과와 수익성 하락 원인을 리튬 단가, 공장별 수율, 2분기 북미 수주 리스크까지 교차 분석해줘",
          "resolved_query": "2026년 1분기 재무성과와 수익성 하락 원인을 리튬 단가, 공장별 수율, 2분기 북미 수주 리스크까지 교차 분석해줘",
          "inherited_from_session": [],
          "intents": [
            "causal_diagnosis",
            "tabular_agg"
          ],
          "primary_intent": "causal_diagnosis",
          "target_entities": [],
          "target_metrics": [
            "재무성과",
            "수익성",
            "리튬 단가",
            "수주",
            "리스크",
            "1분기",
            "단가",
            "수율",
            "울산2공장 수율"
          ],
          "derived_query_concepts": [
            "마진",
            "영업이익률",
            "profitability",
            "margin",
            "opm",
            "원가",
            "제조원가",
            "원재료",
            "cost",
            "cogs"
          ],
          "time_scopes": [
            "2026Q1",
            "2026Q2"
          ],
          "measure_types": [],
          "agg_op": null,
          "sub_queries": [],
          "strict_constraints": {
            "time_scopes": [
              "2026Q1",
              "2026Q2"
            ]
          },
          "is_simple_fact_lookup": false,
          "parse_mode": "deterministic"
        },
        "query_keywords": [
          "재무성과",
          "수익성",
          "리튬 단가",
          "수주",
          "리스크",
          "1분기",
          "단가",
          "수율",
          "울산2공장 수율"
        ],
        "derived_keywords": [
          "마진",
          "영업이익률",
          "profitability",
          "margin",
          "opm",
          "원가",
          "제조원가",
          "원재료",
          "cost",
          "cogs",
          "매출액",
          "영업이익"
        ],
        "matched_clusters": [
          {
            "cluster_id": "CONCEPT-f25ccc1c",
            "canonical_label": "재무성과",
            "aliases": [],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 1.0,
              "bm25": 11.0914,
              "dense": 0.3812,
              "rrf": 0.05263
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-03562987",
            "canonical_label": "리튬 단가",
            "aliases": [
              "lithium price",
              "리튬 가격",
              "원자재 단가",
              "원재료 단가"
            ],
            "member_node_ids": [
              "A-d62b786c",
              "A-dabde938",
              "A-INL-899bc834"
            ],
            "member_keys": [
              "Lithium Price",
              "리튬 단가",
              "1분기 리튬 단가"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 18.7382,
              "dense": 0.3609,
              "rrf": 0.05245
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-d1ccc52a",
            "canonical_label": "원가",
            "aliases": [
              "제조원가"
            ],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 1.0,
              "bm25": 18.1405,
              "dense": 0.3042,
              "rrf": 0.0522
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-2585006c",
            "canonical_label": "울산2공장 수율",
            "aliases": [
              "ulsan plant 2 yield",
              "울산 2공장 수율",
              "공장 수율",
              "수율",
              "yield_pct"
            ],
            "member_node_ids": [
              "A-49d65618",
              "A-8b53f458",
              "A-6b154609"
            ],
            "member_keys": [
              "Ulsan Plant 2 Yield",
              "울산2공장 수율",
              "울산2공장 목표 수율"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 17.5091,
              "dense": 0.2218,
              "rrf": 0.05032
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-068653db",
            "canonical_label": "1분기",
            "aliases": [],
            "member_node_ids": [
              "A-INL-899bc834"
            ],
            "member_keys": [
              "1분기 리튬 단가"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 12.6704,
              "dense": 0.309,
              "rrf": 0.04921
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-83c70029",
            "canonical_label": "수익성",
            "aliases": [],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 1.0,
              "bm25": 4.2388,
              "dense": 0.2277,
              "rrf": 0.04882
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          }
        ],
        "accepted_candidates": [
          {
            "stage": "key_match",
            "label": "재무성과",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "리튬 단가",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "원가",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "울산2공장 수율",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "1분기",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "수익성",
            "score": 0.0,
            "breakdown": {}
          }
        ],
        "rejected_candidates": [
          {
            "stage": "key_match",
            "label": "영업이익",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "수주",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "리스크",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "리튬 원재료 매입 단가 상승",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "목표 영업이익률",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "울산2공장 목표 수율",
            "score": 0.0,
            "reason_code": "below_top_k"
          }
        ],
        "sub_query_count": 0,
        "sub_query_branches": [],
        "hops": [
          {
            "hop": 1,
            "steps": [
              {
                "tool": "OntologyExpandTool",
                "purpose": "질의 키워드 파생어 전개 및 온톨로지 네트워크 가중치 탐색",
                "summary": {}
              },
              {
                "tool": "APathFactTool",
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
                "summary": {}
              },
              {
                "tool": "BPathRagTool",
                "purpose": "B 경로 비정형 서술·각주·규정 맥락 초기 탐색",
                "summary": {}
              }
            ]
          },
          {
            "hop": 2,
            "steps": [
              {
                "tool": "BPathRagTool",
                "purpose": "중간 지표 변화 원인(비용·수율·맥락) 심층 RAG 탐색",
                "summary": {}
              },
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 '2026_월별_생산라인_실적' 동적 Read-Only 집계 조회",
                "summary": {}
              },
              {
                "tool": "FileInspectTool",
                "purpose": "온톨로지 검증 문서 대상 원문 정밀 판독 (각주·단서조항·예외 조건 확인)",
                "summary": {}
              }
            ]
          },
          {
            "hop": 3,
            "steps": [
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 'line_performance' 동적 Read-Only 집계 조회",
                "summary": {}
              }
            ]
          }
        ],
        "network_trace": {
          "nodes": [
            {
              "node_id": "CONCEPT-f25ccc1c",
              "kind": "concept",
              "label": "재무성과",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 재무성과",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "재무성과"
              }
            },
            {
              "node_id": "CONCEPT-03562987",
              "kind": "concept",
              "label": "리튬 단가",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 리튬 단가",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "리튬 단가"
              }
            },
            {
              "node_id": "CONCEPT-d1ccc52a",
              "kind": "concept",
              "label": "원가",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 원가",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "원가"
              }
            },
            {
              "node_id": "CONCEPT-2585006c",
              "kind": "concept",
              "label": "울산2공장 수율",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장 수율",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장 수율"
              }
            },
            {
              "node_id": "CONCEPT-068653db",
              "kind": "concept",
              "label": "1분기",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 1분기",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "1분기"
              }
            },
            {
              "node_id": "CONCEPT-83c70029",
              "kind": "concept",
              "label": "수익성",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 수익성",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "수익성"
              }
            },
            {
              "node_id": "CONCEPT-3890d517",
              "kind": "concept",
              "label": "단가",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 단가",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "단가"
              }
            },
            {
              "node_id": "CONCEPT-26b8cef0",
              "kind": "concept",
              "label": "울산2공장",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장"
              }
            },
            {
              "node_id": "CONCEPT-b86e1935",
              "kind": "concept",
              "label": "매출액",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출액",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출액"
              }
            },
            {
              "node_id": "CONCEPT-2d311bd7",
              "kind": "concept",
              "label": "영업이익",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익"
              }
            },
            {
              "node_id": "CONCEPT-c62afef8",
              "kind": "concept",
              "label": "영업이익률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익률"
              }
            },
            {
              "node_id": "CONCEPT-2a5f9a58",
              "kind": "concept",
              "label": "제조원가",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 제조원가",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "제조원가"
              }
            },
            {
              "node_id": "CONCEPT-8959a13f",
              "kind": "concept",
              "label": "울산2공장 목표 수율",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장 목표 수율",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장 목표 수율"
              }
            },
            {
              "node_id": "CONCEPT-73bc537c",
              "kind": "concept",
              "label": "수주",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 수주",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "수주"
              }
            },
            {
              "node_id": "CONCEPT-720097a0",
              "kind": "concept",
              "label": "리스크",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 리스크",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "리스크"
              }
            },
            {
              "node_id": "CONCEPT-36f5857b",
              "kind": "concept",
              "label": "목표 영업이익률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 목표 영업이익률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "목표 영업이익률"
              }
            },
            {
              "node_id": "CONCEPT-714660d7",
              "kind": "concept",
              "label": "리튬 원재료 매입 단가 상승",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 리튬 원재료 매입 단가 상승",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "리튬 원재료 매입 단가 상승"
              }
            },
            {
              "node_id": "CONCEPT-532918a7",
              "kind": "concept",
              "label": "2026_2Q_경영전략_및_수주전망_회의록",
              "source_doc": "",
              "loc": "",
              "exp": "규정 대상 개념: 2026_2Q_경영전략_및_수주전망_회의록",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "2026_2Q_경영전략_및_수주전망_회의록"
              }
            },
            {
              "node_id": "CL-6eea12c7",
              "kind": "clause",
              "label": "2026_2Q_경영전략_및_수주전망_회의록",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1/clause_1",
              "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
              "status": "policy_clause",
              "as_of": "",
              "payload": {
                "node_id": "CL-6eea12c7",
                "record_type": "clause",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1/clause_1",
                "section_title": "",
                "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
                "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
                "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
                "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
                "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
                "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
                "tags": [
                  "strategy_note",
                  "docx",
                  "qualitative_clause"
                ],
                "acl_groups": []
              }
            },
            {
              "node_id": "CONCEPT-02514599",
              "kind": "concept",
              "label": "Lithium Price surge",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: Lithium Price surge",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "Lithium Price surge"
              }
            }
          ],
          "edges": [
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "울산2공장 수율"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "울산2공장 수율"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-213530a2",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "LTA"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-df1a4400",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산1공장",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-df1a4400",
              "dst": "CONCEPT-26b8cef0",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산1공장",
                "child": "울산2공장"
              }
            }
          ]
        },
        "active_a_facts": [
          {
            "node_id": "A-dabde938",
            "key": "리튬 단가",
            "value": "14.75 USD/kg",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
          },
          {
            "node_id": "A-8b53f458",
            "key": "울산2공장 수율",
            "value": "84.5%",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
          },
          {
            "node_id": "A-INL-ccc48f12",
            "key": "리튬 원재료 매입 단가 상승",
            "value": "+18.0%",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 원재료 매입 단가 상승: +18.0% — 리튬 원재료 매입 단가 상승: +18.0% [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
          },
          {
            "node_id": "A-5a6b641c",
            "key": "영업이익",
            "value": "340억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-7eb28d27",
            "key": "매출액",
            "value": "4,250억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-8b2cd2f8",
            "key": "유럽 ESS 그리드 예상규모",
            "value": "4500",
            "as_of": "2026",
            "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
            "status": "confirmed",
            "exp": "네오볼트 2026 확정 유럽 ESS 그리드 예상규모: 4500억원 [고객사=EuroGrid, 진행상태=확정] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]"
          },
          {
            "node_id": "A-5095348a",
            "key": "당기순이익",
            "value": "255억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-e046d4a1",
            "key": "매출 가이던스",
            "value": "4,600억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-057e5f16",
            "key": "목표 영업이익률",
            "value": "10.5%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 목표 영업이익률: 10.5% (비교 기준 2026Q1: 8.0%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-6b154609",
            "key": "울산2공장 목표 수율",
            "value": "91.0%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 울산2공장 목표 수율: 91.0% (비교 기준 2026Q1: 84.5%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          }
        ],
        "active_clauses": [
          {
            "node_id": "CL-6eea12c7",
            "record_type": "clause",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "section_1/clause_1",
            "section_title": "",
            "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
            "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
            "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
            "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
            "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
            "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
            "tags": [
              "strategy_note",
              "docx",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        ],
        "superseded_facts": [
          {
            "node_id": "A-d62b786c",
            "key": "Lithium Price",
            "value": "14.75",
            "source_doc": "202604_배터리원가_이슈보고서.pdf"
          },
          {
            "node_id": "A-49d65618",
            "key": "Ulsan Plant 2 Yield",
            "value": "84.5",
            "source_doc": "202604_배터리원가_이슈보고서.pdf"
          },
          {
            "node_id": "A-ae09208d",
            "key": "EV셀 매출",
            "value": "2720",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-b3667550",
            "key": "ESS 매출",
            "value": "1400",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-65d07ee7",
            "key": "영업이익",
            "value": "370억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          },
          {
            "node_id": "A-e1c12456",
            "key": "매출액",
            "value": "4,180억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          }
        ],
        "derived_metrics": [
          {
            "key": "리튬 단가",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 14.75,
            "previous": 12.5,
            "unit": "USD/kg",
            "qoq_pct": 18.0,
            "qoq_delta": 2.25,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 수율",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 84.5,
            "previous": 91.2,
            "unit": "%",
            "qoq_pct": -7.3,
            "qoq_delta": -6.7,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "영업이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 340.0,
            "previous": 410.0,
            "unit": "억원",
            "qoq_pct": -17.1,
            "qoq_delta": -70.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "매출액",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 4250.0,
            "previous": 4040.0,
            "unit": "억원",
            "qoq_pct": 5.2,
            "qoq_delta": 210.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "당기순이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 255.0,
            "previous": 310.0,
            "unit": "억원",
            "qoq_pct": -17.7,
            "qoq_delta": -55.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "매출 가이던스",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 4600.0,
            "previous": 4250.0,
            "unit": "억원",
            "qoq_pct": 8.2,
            "qoq_delta": 350.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "목표 영업이익률",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 10.5,
            "previous": 8.0,
            "unit": "%",
            "qoq_pct": 31.2,
            "qoq_delta": 2.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 목표 수율",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 91.0,
            "previous": 84.5,
            "unit": "%",
            "qoq_pct": 7.7,
            "qoq_delta": 6.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          }
        ],
        "tabular_results": [
          {
            "node_id": "A-TBL-1652412c",
            "table_name": "2026_월별_생산라인_실적",
            "source_doc": "2026_월별_생산라인_실적.csv",
            "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
            "applied_filter": {
              "plant": "울산2공장"
            },
            "agg_op": "mean",
            "matched_rows": 36,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q3": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q4": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2026Q1": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 84.5,
                "avg_defect_rate_pct": 5.4
              }
            },
            "breakdown_by_filter": null
          },
          {
            "node_id": "A-TBL-520642e9",
            "table_name": "line_performance",
            "source_doc": "2026_생산실적_rdb.sqlite",
            "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
            "applied_filter": {
              "plant": "울산2공장"
            },
            "agg_op": "mean",
            "matched_rows": 36,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q3": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q4": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2026Q1": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 84.5,
                "avg_defect_rate_pct": 5.4
              }
            },
            "breakdown_by_filter": null
          }
        ],
        "file_inspect_results": [
          {
            "mode": "grounded_read",
            "hits": [
              {
                "source_doc": "202604_배터리원가_분석노트.docx",
                "loc": "section_1",
                "line_start": 3,
                "line_end": 7,
                "score": 6.6,
                "matched_terms": [
                  "2026년",
                  "1분기",
                  "수익성",
                  "원가",
                  "제조원가",
                  "제조원"
                ],
                "excerpt": "[loc: section_1]\n네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다."
              },
              {
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "line_start": 3,
                "line_end": 7,
                "score": 4.3,
                "matched_terms": [
                  "2026년",
                  "2분기",
                  "수주",
                  "리스크"
                ],
                "excerpt": "[loc: section_1]\n네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다."
              },
              {
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_2",
                "line_start": 14,
                "line_end": 16,
                "score": 3.0,
                "matched_terms": [
                  "리튬",
                  "단가",
                  "원재료"
                ],
                "excerpt": "[loc: slide_2]\n네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다."
              }
            ]
          }
        ],
        "data_caveats": [],
        "abstained": false,
        "abstention": {
          "abstained": false,
          "reason": "",
          "unmatched_constraints": [],
          "message": ""
        },
        "checks": {
          "quality_pass": true,
          "abstained": false,
          "abstention_reason": "",
          "primary_coverage_pass": true,
          "fallback_used": false,
          "fallback_gap_tokens": [],
          "fidelity_pass": true,
          "required_total": 9,
          "required_confirmed": 8,
          "required_rate": 0.889,
          "anchor_rate": 1.0,
          "phase_pass": true,
          "consistency_pass": true,
          "cell_rate": 1.0,
          "period_errors": 0,
          "hop_count": 3,
          "superseded_filtered": 7,
          "visited_nodes": 45,
          "matched_cluster_count": 8,
          "sub_query_count": 0,
          "active_clause_count": 1,
          "total_latency_ms": 130.46,
          "prompt_tokens": 0,
          "completion_tokens": 0,
          "cost_usd": 0.0,
          "pii_masked_count": 0
        },
        "fidelity_report": {
          "fidelity_pass": true,
          "superseded_leaks": [],
          "unverified_numbers": [],
          "fallback_to_deterministic": false,
          "injection_sanitized_count": 0
        },
        "final_answer": "### 질의 분석 결과: 2026년 1분기 재무성과와 수익성 하락 원인을 리튬 단가, 공장별 수율, 2분기 북미 수주 리스크까지 교차 분석해줘\n\n#### 1. 확정 정형 지표 및 전기 대비 변화 (A 경로 + Python 결정론적 연산)\n> *※ `supersedes` 판별에 따라 잠정/구버전 데이터 제외: `202604_배터리원가_이슈보고서.pdf`(Lithium Price=14.75, 잠정), `202604_배터리원가_이슈보고서.pdf`(Ulsan Plant 2 Yield=84.5, 잠정), `2026_사업부별_매출집계_임시.xlsx`(EV셀 매출=2720, 잠정)*\n\n| 지표 | 비교 기준 | 현재 값 | 변동 폭 | 출처 |\n|---|---|---:|---:|---|\n| 리튬 단가 | 12.5USD/kg (2025Q4) | **14.75USD/kg** | **+18.0%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 울산2공장 수율 | 91.2% (2025Q4) | **84.5%** | **-7.3%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 영업이익 | 410.0억원 (2025Q4) | **340.0억원** | **-17.1%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 매출액 | 4040.0억원 (2025Q4) | **4250.0억원** | **+5.2%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 당기순이익 | 310.0억원 (2025Q4) | **255.0억원** | **-17.7%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 매출 가이던스 | 4250.0억원 (2026Q1) | **4600.0억원** | **+8.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 목표 영업이익률 | 8.0% (2026Q1) | **10.5%** | **+31.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 울산2공장 목표 수율 | 84.5% (2026Q1) | **91.0%** | **+7.7%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 연간 CAPEX | 920.0억원 (2026Q1) | **3800.0억원** | **+313.0%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 영업이익률 | 10.1% (2025Q4) | **8.0%** | **-2.1%p** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n\n#### 1-2. 추가 확정 단건 지표 (A 경로)\n- **1분기 리튬 단가**: 12.5USD/kg (`2026Q1`, unknown) — 출처: `202604_배터리원가_분석노트.docx` section_1\n- **리튬 원재료 매입 단가 상승**: +18.0% (`2026Q1`, confirmed) — 출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2\n- **북미 완성차 고객사 ApexAuto**: 1.2조원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **북미 EV셀 3세대 예상규모**: 12000 [고객사=ApexAuto, 진행상태=협의지연] (`2026`, unknown) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n- **유럽 ESS 그리드 예상규모**: 4500 [고객사=EuroGrid, 진행상태=확정] (`2026`, confirmed) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n- **유럽 EuroGrid ESS 프로젝트**: 4,500억원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **3분기 초도 물량**: 15% (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **Lithium Price surge**: +18.0% (`2026Q1`, unknown) — 출처: `202604_배터리원가_이슈보고서.pdf` page_0\n\n#### 1-3. 관련 규정 및 단서 조항\n- **[2026_2Q_경영전략_및_수주전망_회의록]** 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5 / 예외: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. (기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일) *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1/clause_1)*\n\n#### 2. 원인 및 맥락 분석 (B 경로 RAG + A-B 교차 검증)\n- 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. 첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다. 둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다. *(출처: `202604_배터리원가_분석노트.docx` section_1)*\n- 네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다. 다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다. *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2)*\n- NeoVolt 2026Q1 Battery Cost Issue Report *(출처: `202604_배터리원가_이슈보고서.pdf` page_0)*\n- 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다. [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. [각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다. *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1)*\n\n#### 3. 대용량 원천 테이블 동적 조회 결과 (`TabularQueryTool`)\n- **2026_월별_생산라인_실적** (`2026_월별_생산라인_실적.csv`, 총 120행 중 36행 조회 | 적용 필터: `{'plant': '울산2공장'}`)\n  - 기간별 집계: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n- **line_performance** (`2026_생산실적_rdb.sqlite`, 총 120행 중 36행 조회 | 적용 필터: `{'plant': '울산2공장'}`)\n  - 기간별 집계: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n\n#### 4. 원문 정밀 판독 결과 (`FileInspectTool` · Ontology-Grounded Hybrid)\n- **[grounded_read] `202604_배터리원가_분석노트.docx`** (`section_1`, L3-L7): [loc: section_1] 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. 첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다. 둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.\n- **[grounded_read] `2026_2Q_경영전략_및_수주전망_회의록.docx`** (`section_1`, L3-L7): [loc: section_1] 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n- **[grounded_read] `2026_1Q_경영실적_최종본_v3.pptx`** (`slide_2`, L14-L16): [loc: slide_2] 네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다. 다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.\n- **[grounded_read] `2026_1Q_경영실적_최종본_v3.pptx`** (`slide_1`, L10-L14): [loc: slide_1] 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [loc: slide_2]",
        "total_latency_ms": 130.46
      },
      "composite_mapreduce": {
        "scenario_key": "composite_mapreduce",
        "query": "2026년 1분기 매출액을 알려줘. 그리고 청주공장 수율 평균을 알려줘.",
        "query_frame": {
          "raw_query": "2026년 1분기 매출액을 알려줘. 그리고 청주공장 수율 평균을 알려줘.",
          "resolved_query": "2026년 1분기 매출액을 알려줘. 그리고 청주공장 수율 평균을 알려줘.",
          "inherited_from_session": [],
          "intents": [
            "tabular_agg"
          ],
          "primary_intent": "tabular_agg",
          "target_entities": [
            "청주공장"
          ],
          "target_metrics": [
            "매출액",
            "청주공장",
            "1분기",
            "수율",
            "울산2공장 수율"
          ],
          "derived_query_concepts": [
            "탑라인",
            "총매출",
            "revenue",
            "sales",
            "top-line",
            "생산수율",
            "yield"
          ],
          "time_scopes": [
            "2026Q1"
          ],
          "measure_types": [],
          "agg_op": "mean",
          "sub_queries": [
            "2026년 1분기 매출액을 알려줘.",
            "청주공장 수율 평균을 알려줘."
          ],
          "strict_constraints": {
            "time_scopes": [
              "2026Q1"
            ],
            "entities": [
              "청주공장"
            ]
          },
          "is_simple_fact_lookup": false,
          "parse_mode": "deterministic"
        },
        "query_keywords": [
          "매출액",
          "청주공장",
          "1분기",
          "수율",
          "울산2공장 수율"
        ],
        "derived_keywords": [
          "탑라인",
          "총매출",
          "revenue",
          "sales",
          "top-line",
          "생산수율",
          "yield",
          "매출",
          "EV셀",
          "ESS",
          "매출 가이던스",
          "전분기",
          "불량률",
          "생산라인",
          "울산1공장",
          "울산2공장",
          "제조원가",
          "울산2공장 목표 수율",
          "생산",
          "수익성",
          "영업이익",
          "원가"
        ],
        "matched_clusters": [
          {
            "cluster_id": "CONCEPT-b86e1935",
            "canonical_label": "매출액",
            "aliases": [
              "매출",
              "총매출",
              "revenue",
              "sales"
            ],
            "member_node_ids": [
              "A-7eb28d27",
              "A-5d7c12a6",
              "A-e1c12456",
              "A-ae09208d",
              "A-b3667550"
            ],
            "member_keys": [
              "매출액",
              "EV셀 매출",
              "ESS 매출"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 15.0189,
              "dense": 0.3487,
              "rrf": 0.0541
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-2585006c",
            "canonical_label": "울산2공장 수율",
            "aliases": [
              "ulsan plant 2 yield",
              "울산 2공장 수율",
              "공장 수율",
              "수율",
              "yield_pct"
            ],
            "member_node_ids": [
              "A-49d65618",
              "A-8b53f458",
              "A-6b154609"
            ],
            "member_keys": [
              "Ulsan Plant 2 Yield",
              "울산2공장 수율",
              "울산2공장 목표 수율"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 12.3125,
              "dense": 0.3443,
              "rrf": 0.05323
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-88f7ae58",
            "canonical_label": "생산",
            "aliases": [],
            "member_node_ids": [
              "A-TBL-1652412c",
              "A-TBL-520642e9"
            ],
            "member_keys": [
              "2026_월별_생산라인_실적",
              "line_performance"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 6.9366,
              "dense": 0.2646,
              "rrf": 0.05124
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-26b8cef0",
            "canonical_label": "울산2공장",
            "aliases": [],
            "member_node_ids": [
              "A-6b154609"
            ],
            "member_keys": [
              "울산2공장 목표 수율"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 8.5337,
              "dense": 0.2305,
              "rrf": 0.05065
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-068653db",
            "canonical_label": "1분기",
            "aliases": [],
            "member_node_ids": [
              "A-INL-899bc834"
            ],
            "member_keys": [
              "1분기 리튬 단가"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 3.3491,
              "dense": 0.3166,
              "rrf": 0.0502
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-15447df8",
            "canonical_label": "청주공장",
            "aliases": [
              "청주 공장",
              "청주 라인"
            ],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 1.0,
              "bm25": 5.0611,
              "dense": 0.0,
              "rrf": 0.0368
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          }
        ],
        "accepted_candidates": [
          {
            "stage": "key_match",
            "label": "매출액",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "울산2공장 수율",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "생산",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "울산2공장",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "1분기",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "청주공장",
            "score": 0.0,
            "breakdown": {}
          }
        ],
        "rejected_candidates": [
          {
            "stage": "key_match",
            "label": "생산라인",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "리튬 단가",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "당기순이익",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "목표 영업이익률",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "연간 CAPEX",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "매출 가이던스",
            "score": 0.0,
            "reason_code": "below_top_k"
          }
        ],
        "sub_query_count": 2,
        "sub_query_branches": [
          {
            "branch": 1,
            "sub_query": "2026년 1분기 매출액을 알려줘.",
            "found_a": 6,
            "found_clauses": 0,
            "found_b": 0,
            "latency_ms": 66.2
          },
          {
            "branch": 2,
            "sub_query": "청주공장 수율 평균을 알려줘.",
            "found_a": 15,
            "found_clauses": 1,
            "found_b": 4,
            "latency_ms": 89.4
          }
        ],
        "hops": [
          {
            "hop": 1,
            "steps": [
              {
                "tool": "OntologyExpandTool",
                "purpose": "질의 키워드 파생어 전개 및 온톨로지 네트워크 가중치 탐색",
                "summary": {}
              },
              {
                "tool": "APathFactTool",
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
                "summary": {}
              },
              {
                "tool": "BPathRagTool",
                "purpose": "B 경로 비정형 서술·각주·규정 맥락 초기 탐색",
                "summary": {}
              }
            ]
          },
          {
            "hop": 2,
            "steps": [
              {
                "tool": "BPathRagTool",
                "purpose": "중간 지표 변화 원인(비용·수율·맥락) 심층 RAG 탐색",
                "summary": {}
              },
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 '2026_월별_생산라인_실적' 동적 Read-Only 집계 조회",
                "summary": {}
              }
            ]
          },
          {
            "hop": 3,
            "steps": [
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 'line_performance' 동적 Read-Only 집계 조회",
                "summary": {}
              }
            ]
          }
        ],
        "network_trace": {
          "nodes": [
            {
              "node_id": "CONCEPT-b86e1935",
              "kind": "concept",
              "label": "매출액",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출액",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출액"
              }
            },
            {
              "node_id": "CONCEPT-2585006c",
              "kind": "concept",
              "label": "울산2공장 수율",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장 수율",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장 수율"
              }
            },
            {
              "node_id": "CONCEPT-88f7ae58",
              "kind": "concept",
              "label": "생산",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 생산",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "생산"
              }
            },
            {
              "node_id": "CONCEPT-26b8cef0",
              "kind": "concept",
              "label": "울산2공장",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장"
              }
            },
            {
              "node_id": "CONCEPT-068653db",
              "kind": "concept",
              "label": "1분기",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 1분기",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "1분기"
              }
            },
            {
              "node_id": "CONCEPT-15447df8",
              "kind": "concept",
              "label": "청주공장",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 청주공장",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "청주공장"
              }
            },
            {
              "node_id": "CONCEPT-8959a13f",
              "kind": "concept",
              "label": "울산2공장 목표 수율",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장 목표 수율",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장 목표 수율"
              }
            },
            {
              "node_id": "CONCEPT-f1288ec1",
              "kind": "concept",
              "label": "EV셀",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: EV셀",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "EV셀"
              }
            },
            {
              "node_id": "CONCEPT-524f25fe",
              "kind": "concept",
              "label": "ESS",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: ESS",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "ESS"
              }
            },
            {
              "node_id": "CONCEPT-dff11fbf",
              "kind": "concept",
              "label": "매출 가이던스",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출 가이던스",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출 가이던스"
              }
            },
            {
              "node_id": "CONCEPT-01eb321d",
              "kind": "concept",
              "label": "북미 EV셀 3세대",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 북미 EV셀 3세대",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "북미 EV셀 3세대"
              }
            },
            {
              "node_id": "CONCEPT-f01f0916",
              "kind": "concept",
              "label": "유럽 EuroGrid ESS 프로젝트",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 유럽 EuroGrid ESS 프로젝트",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "유럽 EuroGrid ESS 프로젝트"
              }
            },
            {
              "node_id": "CL-6eea12c7",
              "kind": "clause",
              "label": "2026_2Q_경영전략_및_수주전망_회의록",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1/clause_1",
              "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
              "status": "policy_clause",
              "as_of": "",
              "payload": {
                "node_id": "CL-6eea12c7",
                "record_type": "clause",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1/clause_1",
                "section_title": "",
                "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
                "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
                "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
                "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
                "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
                "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
                "tags": [
                  "strategy_note",
                  "docx",
                  "qualitative_clause"
                ],
                "acl_groups": []
              }
            },
            {
              "node_id": "A-TBL-1652412c",
              "kind": "a_table",
              "label": "2026_월별_생산라인_실적",
              "source_doc": "2026_월별_생산라인_실적.csv",
              "loc": "sheet_1",
              "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
              "status": "table_meta",
              "as_of": "2025-04 ~ 2026-03",
              "payload": {
                "node_id": "A-TBL-1652412c",
                "record_type": "table_meta",
                "source_doc": "2026_월별_생산라인_실적.csv",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
                "loc": "sheet_1",
                "table_name": "2026_월별_생산라인_실적",
                "columns": [
                  "month",
                  "plant",
                  "line_id",
                  "output_mwh",
                  "yield_pct",
                  "defect_rate_pct"
                ],
                "period_range": "2025-04 ~ 2026-03",
                "row_count": 120,
                "summary_stats": {
                  "month": {
                    "min": 2025.0,
                    "max": 2026.0,
                    "avg": 2025.25
                  },
                  "output_mwh": {
                    "min": 435.0,
                    "max": 534.0,
                    "avg": 497.7
                  },
                  "yield_pct": {
                    "min": 84.5,
                    "max": 94.0,
                    "avg": 92.34
                  },
                  "defect_rate_pct": {
                    "min": 1.5,
                    "max": 5.4,
                    "avg": 2.05
                  }
                },
                "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
                "tags": [
                  "production_table",
                  "csv"
                ],
                "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
                "entity": "네오볼트",
                "acl_groups": []
              }
            },
            {
              "node_id": "A-TBL-520642e9",
              "kind": "a_table",
              "label": "line_performance",
              "source_doc": "2026_생산실적_rdb.sqlite",
              "loc": "rdb_table:line_performance",
              "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
              "status": "table_meta",
              "as_of": "2025-04 ~ 2025-04",
              "payload": {
                "node_id": "A-TBL-520642e9",
                "record_type": "table_meta",
                "source_doc": "2026_생산실적_rdb.sqlite",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite",
                "loc": "rdb_table:line_performance",
                "table_name": "line_performance",
                "columns": [
                  "month",
                  "plant",
                  "line_id",
                  "output_mwh",
                  "yield_pct",
                  "defect_rate_pct"
                ],
                "period_range": "2025-04 ~ 2025-04",
                "row_count": 120,
                "summary_stats": {
                  "month": {
                    "min": 2025.0,
                    "max": 2025.0,
                    "avg": 2025.0
                  },
                  "output_mwh": {
                    "min": 435.0,
                    "max": 526.0,
                    "avg": 485.8
                  },
                  "yield_pct": {
                    "min": 91.2,
                    "max": 94.0,
                    "avg": 92.88
                  },
                  "defect_rate_pct": {
                    "min": 1.5,
                    "max": 2.1,
                    "avg": 1.74
                  }
                },
                "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
                "tags": [
                  "production_rdb",
                  "sqlite"
                ],
                "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
                "entity": "네오볼트",
                "acl_groups": []
              }
            },
            {
              "node_id": "A-e1c12456",
              "kind": "a_fact",
              "label": "매출액",
              "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
              "loc": "slide_1/table_1",
              "exp": "네오볼트 2026Q1 잠정 매출액: 4,180억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
              "status": "provisional",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-e1c12456",
                "record_type": "fact",
                "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
                "loc": "slide_1/table_1",
                "key": "매출액",
                "value": "4,180억원",
                "numeric_value": 4180.0,
                "unit": "억원",
                "canonical_numeric_value": 4180.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "provisional",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "4,040억원",
                "prev_numeric_value": 4040.0,
                "prev_as_of": "2025Q4",
                "tags": [
                  "draft_report",
                  "pptx"
                ],
                "exp": "네오볼트 2026Q1 잠정 매출액: 4,180억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
                "acl_groups": [],
                "canonical_key": "매출액",
                "entity_scope": "전사",
                "metric_concept": "매출액",
                "measure_type": "actual",
                "caveat": "⚠️ [Pitfall] 동일 지표(매출액, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)",
                "superseded_by": "A-7eb28d27"
              }
            },
            {
              "node_id": "A-5d7c12a6",
              "kind": "a_fact",
              "label": "매출액",
              "source_doc": "2026_사업부별_매출집계_임시.xlsx",
              "loc": "sheet_1:매출집계_잠정",
              "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
              "status": "provisional",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-5d7c12a6",
                "record_type": "fact",
                "source_doc": "2026_사업부별_매출집계_임시.xlsx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
                "loc": "sheet_1:매출집계_잠정",
                "key": "매출액",
                "value": "4120",
                "numeric_value": 4120.0,
                "unit": "억원",
                "canonical_numeric_value": 4120.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "provisional",
                "entity": "네오볼트",
                "attributes": {
                  "상태": "잠정"
                },
                "prev_value": null,
                "prev_numeric_value": null,
                "prev_as_of": null,
                "tags": [
                  "provisional_sheet",
                  "xlsx"
                ],
                "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
                "acl_groups": [],
                "canonical_key": "매출액",
                "entity_scope": "전사",
                "metric_concept": "매출액",
                "measure_type": "actual",
                "caveat": "⚠️ [Pitfall] 동일 지표(매출액, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)",
                "superseded_by": "A-7eb28d27"
              }
            },
            {
              "node_id": "A-49d65618",
              "kind": "a_fact",
              "label": "울산2공장 수율",
              "source_doc": "202604_배터리원가_이슈보고서.pdf",
              "loc": "page_0",
              "exp": "네오볼트 2026Q1 일반 Ulsan Plant 2 Yield: 84.5% (비교 기준 2025Q4: 91.2) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
              "status": "unknown",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-49d65618",
                "record_type": "fact",
                "source_doc": "202604_배터리원가_이슈보고서.pdf",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
                "loc": "page_0",
                "key": "Ulsan Plant 2 Yield",
                "value": "84.5",
                "numeric_value": 84.5,
                "unit": "%",
                "canonical_numeric_value": 84.5,
                "canonical_unit": "%",
                "as_of": "2026Q1",
                "status": "unknown",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "91.2",
                "prev_numeric_value": 91.2,
                "prev_as_of": "2025Q4",
                "tags": [
                  "cost_issue_report",
                  "pdf"
                ],
                "exp": "네오볼트 2026Q1 일반 Ulsan Plant 2 Yield: 84.5% (비교 기준 2025Q4: 91.2) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
                "acl_groups": [],
                "canonical_key": "울산2공장 수율",
                "entity_scope": "전사",
                "metric_concept": "울산2공장 수율",
                "measure_type": "actual",
                "caveat": "⚠️ [Pitfall] 동일 지표(울산2공장 수율, 2026Q1)에 상위 권위 문서(202604_배터리원가_분석노트.docx)가 존재하여 배제됨 (confirmed_over_provisional)",
                "superseded_by": "A-8b53f458"
              }
            },
            {
              "node_id": "A-7eb28d27",
              "kind": "a_fact",
              "label": "매출액",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_1/table_1",
              "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
              "status": "confirmed",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-7eb28d27",
                "record_type": "fact",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_1/table_1",
                "key": "매출액",
                "value": "4,250억원",
                "numeric_value": 4250.0,
                "unit": "억원",
                "canonical_numeric_value": 4250.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "4,040억원",
                "prev_numeric_value": 4040.0,
                "prev_as_of": "2025Q4",
                "tags": [
                  "authoritative_report",
                  "pptx"
                ],
                "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
                "acl_groups": [],
                "canonical_key": "매출액",
                "entity_scope": "전사",
                "metric_concept": "매출액",
                "measure_type": "actual",
                "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 2건(2026_1Q_경영실적_초안_v1.pptx, 2026_사업부별_매출집계_임시.xlsx)을 supersedes로 배제 후 확정 채택"
              }
            },
            {
              "node_id": "A-8b53f458",
              "kind": "a_fact",
              "label": "울산2공장 수율",
              "source_doc": "202604_배터리원가_분석노트.docx",
              "loc": "table_1",
              "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
              "status": "confirmed",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-8b53f458",
                "record_type": "fact",
                "source_doc": "202604_배터리원가_분석노트.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
                "loc": "table_1",
                "key": "울산2공장 수율",
                "value": "84.5%",
                "numeric_value": 84.5,
                "unit": "%",
                "canonical_numeric_value": 84.5,
                "canonical_unit": "%",
                "as_of": "2026Q1",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "91.2%",
                "prev_numeric_value": 91.2,
                "prev_as_of": "2025Q4",
                "tags": [
                  "cost_issue_note",
                  "docx"
                ],
                "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
                "acl_groups": [],
                "canonical_key": "울산2공장 수율",
                "entity_scope": "전사",
                "metric_concept": "울산2공장 수율",
                "measure_type": "actual",
                "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(202604_배터리원가_이슈보고서.pdf)을 supersedes로 배제 후 확정 채택"
              }
            }
          ],
          "edges": [
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-f1288ec1",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "EV셀"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-524f25fe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "ESS"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-dff11fbf",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "매출 가이던스"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "울산2공장 수율"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-15447df8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "청주공장"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-15447df8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "청주공장"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-b13c13dd",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "불량률",
                "child": "울산2공장 수율"
              }
            },
            {
              "src": "CONCEPT-b13c13dd",
              "dst": "CONCEPT-15447df8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "불량률",
                "child": "청주공장"
              }
            },
            {
              "src": "CONCEPT-b13c13dd",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "불량률",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-15447df8",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "청주공장",
                "child": "수율"
              }
            }
          ]
        },
        "active_a_facts": [
          {
            "node_id": "A-7eb28d27",
            "key": "매출액",
            "value": "4,250억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-8b53f458",
            "key": "울산2공장 수율",
            "value": "84.5%",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
          },
          {
            "node_id": "A-INL-309fa47a",
            "key": "유럽 EuroGrid ESS 프로젝트",
            "value": "4,500억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 유럽 EuroGrid ESS 프로젝트: 4,500억원 — 유럽 EuroGrid ESS 프로젝트: 4,500억원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]"
          },
          {
            "node_id": "A-e046d4a1",
            "key": "매출 가이던스",
            "value": "4,600억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-6b154609",
            "key": "울산2공장 목표 수율",
            "value": "91.0%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 울산2공장 목표 수율: 91.0% (비교 기준 2026Q1: 84.5%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-5a6b641c",
            "key": "영업이익",
            "value": "340억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-5095348a",
            "key": "당기순이익",
            "value": "255억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-INL-ccc48f12",
            "key": "리튬 원재료 매입 단가 상승",
            "value": "+18.0%",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 원재료 매입 단가 상승: +18.0% — 리튬 원재료 매입 단가 상승: +18.0% [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
          },
          {
            "node_id": "A-dabde938",
            "key": "리튬 단가",
            "value": "14.75 USD/kg",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
          },
          {
            "node_id": "A-INL-899bc834",
            "key": "1분기 리튬 단가",
            "value": "12.5USD/kg",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "unknown",
            "exp": "네오볼트 2026Q1 일반 1분기 리튬 단가: 12.5USD/kg — 1분기 리튬 단가: 12.5USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]"
          }
        ],
        "active_clauses": [
          {
            "node_id": "CL-6eea12c7",
            "record_type": "clause",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "section_1/clause_1",
            "section_title": "",
            "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
            "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
            "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
            "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
            "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
            "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
            "tags": [
              "strategy_note",
              "docx",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        ],
        "superseded_facts": [
          {
            "node_id": "A-e1c12456",
            "key": "매출액",
            "value": "4,180억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          },
          {
            "node_id": "A-5d7c12a6",
            "key": "매출액",
            "value": "4120",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-49d65618",
            "key": "Ulsan Plant 2 Yield",
            "value": "84.5",
            "source_doc": "202604_배터리원가_이슈보고서.pdf"
          },
          {
            "node_id": "A-ae09208d",
            "key": "EV셀 매출",
            "value": "2720",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-b3667550",
            "key": "ESS 매출",
            "value": "1400",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-65d07ee7",
            "key": "영업이익",
            "value": "370억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          }
        ],
        "derived_metrics": [
          {
            "key": "매출액",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 4250.0,
            "previous": 4040.0,
            "unit": "억원",
            "qoq_pct": 5.2,
            "qoq_delta": 210.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 수율",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 84.5,
            "previous": 91.2,
            "unit": "%",
            "qoq_pct": -7.3,
            "qoq_delta": -6.7,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "매출 가이던스",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 4600.0,
            "previous": 4250.0,
            "unit": "억원",
            "qoq_pct": 8.2,
            "qoq_delta": 350.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 목표 수율",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 91.0,
            "previous": 84.5,
            "unit": "%",
            "qoq_pct": 7.7,
            "qoq_delta": 6.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "영업이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 340.0,
            "previous": 410.0,
            "unit": "억원",
            "qoq_pct": -17.1,
            "qoq_delta": -70.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "당기순이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 255.0,
            "previous": 310.0,
            "unit": "억원",
            "qoq_pct": -17.7,
            "qoq_delta": -55.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "리튬 단가",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 14.75,
            "previous": 12.5,
            "unit": "USD/kg",
            "qoq_pct": 18.0,
            "qoq_delta": 2.25,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "목표 영업이익률",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 10.5,
            "previous": 8.0,
            "unit": "%",
            "qoq_pct": 31.2,
            "qoq_delta": 2.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          }
        ],
        "tabular_results": [
          {
            "node_id": "A-TBL-1652412c",
            "table_name": "2026_월별_생산라인_실적",
            "source_doc": "2026_월별_생산라인_실적.csv",
            "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
            "applied_filter": {
              "plant": [
                "울산2공장",
                "청주공장"
              ]
            },
            "agg_op": "mean",
            "matched_rows": 84,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 21.0,
                "avg_output_mwh": 489.0,
                "avg_yield_pct": 92.34,
                "avg_defect_rate_pct": 1.93
              },
              "2025Q3": {
                "count": 21.0,
                "avg_output_mwh": 489.0,
                "avg_yield_pct": 92.34,
                "avg_defect_rate_pct": 1.93
              },
              "2025Q4": {
                "count": 21.0,
                "avg_output_mwh": 489.0,
                "avg_yield_pct": 92.34,
                "avg_defect_rate_pct": 1.93
              },
              "2026Q1": {
                "count": 21.0,
                "avg_output_mwh": 489.0,
                "avg_yield_pct": 89.47,
                "avg_defect_rate_pct": 3.34
              }
            },
            "breakdown_by_filter": {
              "울산2공장": {
                "2025Q2": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2025Q3": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2025Q4": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2026Q1": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 84.5,
                  "avg_defect_rate_pct": 5.4
                }
              },
              "청주공장": {
                "2025Q2": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2025Q3": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2025Q4": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2026Q1": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                }
              }
            }
          },
          {
            "node_id": "A-TBL-520642e9",
            "table_name": "line_performance",
            "source_doc": "2026_생산실적_rdb.sqlite",
            "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
            "applied_filter": {
              "plant": [
                "울산2공장",
                "청주공장"
              ]
            },
            "agg_op": "mean",
            "matched_rows": 84,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 21.0,
                "avg_output_mwh": 489.0,
                "avg_yield_pct": 92.34,
                "avg_defect_rate_pct": 1.93
              },
              "2025Q3": {
                "count": 21.0,
                "avg_output_mwh": 489.0,
                "avg_yield_pct": 92.34,
                "avg_defect_rate_pct": 1.93
              },
              "2025Q4": {
                "count": 21.0,
                "avg_output_mwh": 489.0,
                "avg_yield_pct": 92.34,
                "avg_defect_rate_pct": 1.93
              },
              "2026Q1": {
                "count": 21.0,
                "avg_output_mwh": 489.0,
                "avg_yield_pct": 89.47,
                "avg_defect_rate_pct": 3.34
              }
            },
            "breakdown_by_filter": {
              "울산2공장": {
                "2025Q2": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2025Q3": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2025Q4": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2026Q1": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 84.5,
                  "avg_defect_rate_pct": 5.4
                }
              },
              "청주공장": {
                "2025Q2": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2025Q3": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2025Q4": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2026Q1": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                }
              }
            }
          }
        ],
        "file_inspect_results": [],
        "data_caveats": [],
        "abstained": false,
        "abstention": {
          "abstained": false,
          "reason": "",
          "unmatched_constraints": [],
          "message": ""
        },
        "checks": {
          "quality_pass": true,
          "abstained": false,
          "abstention_reason": "",
          "primary_coverage_pass": true,
          "fallback_used": false,
          "fallback_gap_tokens": [],
          "fidelity_pass": true,
          "required_total": 5,
          "required_confirmed": 5,
          "required_rate": 1.0,
          "anchor_rate": 1.0,
          "phase_pass": true,
          "consistency_pass": true,
          "cell_rate": 1.0,
          "period_errors": 0,
          "hop_count": 3,
          "superseded_filtered": 6,
          "visited_nodes": 45,
          "matched_cluster_count": 9,
          "sub_query_count": 2,
          "active_clause_count": 1,
          "total_latency_ms": 271.29,
          "prompt_tokens": 0,
          "completion_tokens": 0,
          "cost_usd": 0.0,
          "pii_masked_count": 0
        },
        "fidelity_report": {
          "fidelity_pass": true,
          "superseded_leaks": [],
          "unverified_numbers": [],
          "fallback_to_deterministic": false,
          "injection_sanitized_count": 0
        },
        "final_answer": "### 질의 분석 결과: 2026년 1분기 매출액을 알려줘. 그리고 청주공장 수율 평균을 알려줘.\n\n#### 1. 확정 정형 지표 및 전기 대비 변화 (A 경로 + Python 결정론적 연산)\n> *※ `supersedes` 판별에 따라 잠정/구버전 데이터 제외: `2026_1Q_경영실적_초안_v1.pptx`(매출액=4,180억원, 잠정), `2026_사업부별_매출집계_임시.xlsx`(매출액=4120, 잠정), `202604_배터리원가_이슈보고서.pdf`(Ulsan Plant 2 Yield=84.5, 잠정)*\n\n| 지표 | 비교 기준 | 현재 값 | 변동 폭 | 출처 |\n|---|---|---:|---:|---|\n| 매출액 | 4040.0억원 (2025Q4) | **4250.0억원** | **+5.2%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 울산2공장 수율 | 91.2% (2025Q4) | **84.5%** | **-7.3%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 매출 가이던스 | 4250.0억원 (2026Q1) | **4600.0억원** | **+8.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 울산2공장 목표 수율 | 84.5% (2026Q1) | **91.0%** | **+7.7%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 영업이익 | 410.0억원 (2025Q4) | **340.0억원** | **-17.1%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 당기순이익 | 310.0억원 (2025Q4) | **255.0억원** | **-17.7%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 리튬 단가 | 12.5USD/kg (2025Q4) | **14.75USD/kg** | **+18.0%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 목표 영업이익률 | 8.0% (2026Q1) | **10.5%** | **+31.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 연간 CAPEX | 920.0억원 (2026Q1) | **3800.0억원** | **+313.0%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 영업이익률 | 10.1% (2025Q4) | **8.0%** | **-2.1%p** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n\n#### 1-2. 추가 확정 단건 지표 (A 경로)\n- **1분기 리튬 단가**: 12.5USD/kg (`2026Q1`, unknown) — 출처: `202604_배터리원가_분석노트.docx` section_1\n- **유럽 EuroGrid ESS 프로젝트**: 4,500억원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **리튬 원재료 매입 단가 상승**: +18.0% (`2026Q1`, confirmed) — 출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2\n- **북미 완성차 고객사 ApexAuto**: 1.2조원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **3분기 초도 물량**: 15% (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **Lithium Price surge**: +18.0% (`2026Q1`, unknown) — 출처: `202604_배터리원가_이슈보고서.pdf` page_0\n\n#### 1-3. 관련 규정 및 단서 조항\n- **[2026_2Q_경영전략_및_수주전망_회의록]** 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5 / 예외: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. (기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일) *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1/clause_1)*\n\n#### 2. 원인 및 맥락 분석 (B 경로 RAG + A-B 교차 검증)\n- 네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다. 다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다. *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2)*\n- 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. 첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다. 둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다. *(출처: `202604_배터리원가_분석노트.docx` section_1)*\n- 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_1)*\n- 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다. [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. [각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다. *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1)*\n\n#### 3. 대용량 원천 테이블 동적 조회 결과 (`TabularQueryTool`)\n- **2026_월별_생산라인_실적** (`2026_월별_생산라인_실적.csv`, 총 120행 중 84행 조회 | 적용 필터: `{'plant': ['울산2공장', '청주공장']}`)\n  - **울산2공장**: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n  - **청주공장**: 2025Q4(avg_output_mwh=525.0, avg_yield_pct=93.2, avg_defect_rate_pct=1.8) → 2026Q1(avg_output_mwh=525.0, avg_yield_pct=93.2, avg_defect_rate_pct=1.8)\n- **line_performance** (`2026_생산실적_rdb.sqlite`, 총 120행 중 84행 조회 | 적용 필터: `{'plant': ['울산2공장', '청주공장']}`)\n  - **울산2공장**: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n  - **청주공장**: 2025Q4(avg_output_mwh=525.0, avg_yield_pct=93.2, avg_defect_rate_pct=1.8) → 2026Q1(avg_output_mwh=525.0, avg_yield_pct=93.2, avg_defect_rate_pct=1.8)",
        "total_latency_ms": 271.29
      },
      "semantic_rrf": {
        "scenario_key": "semantic_rrf",
        "query": "탑라인 추이와 마진 하락 원인은?",
        "query_frame": {
          "raw_query": "탑라인 추이와 마진 하락 원인은?",
          "resolved_query": "탑라인 추이와 마진 하락 원인은?",
          "inherited_from_session": [],
          "intents": [
            "causal_diagnosis",
            "trend_compare"
          ],
          "primary_intent": "causal_diagnosis",
          "target_entities": [],
          "target_metrics": [],
          "derived_query_concepts": [
            "매출",
            "매출액",
            "총매출",
            "revenue",
            "sales",
            "top-line",
            "수익성",
            "영업이익률",
            "profitability",
            "margin"
          ],
          "time_scopes": [],
          "measure_types": [],
          "agg_op": null,
          "sub_queries": [],
          "strict_constraints": {},
          "is_simple_fact_lookup": false,
          "parse_mode": "deterministic"
        },
        "query_keywords": [
          "탑라인",
          "추이와",
          "추이",
          "마진",
          "하락",
          "원인은"
        ],
        "derived_keywords": [
          "매출",
          "매출액",
          "총매출",
          "revenue",
          "sales",
          "top-line",
          "수익성",
          "영업이익률",
          "profitability",
          "margin",
          "재무성과",
          "재무제표"
        ],
        "matched_clusters": [
          {
            "cluster_id": "CONCEPT-b86e1935",
            "canonical_label": "매출액",
            "aliases": [
              "매출",
              "총매출",
              "revenue",
              "sales"
            ],
            "member_node_ids": [
              "A-7eb28d27",
              "A-5d7c12a6",
              "A-e1c12456",
              "A-ae09208d",
              "A-b3667550"
            ],
            "member_keys": [
              "매출액",
              "EV셀 매출",
              "ESS 매출"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 15.6221,
              "dense": 0.3472,
              "rrf": 0.05386
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-83c70029",
            "canonical_label": "수익성",
            "aliases": [],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 1.0,
              "bm25": 4.2388,
              "dense": 0.0,
              "rrf": 0.0381
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-2d311bd7",
            "canonical_label": "영업이익",
            "aliases": [
              "영업익",
              "operating profit",
              "op",
              "영업이익률"
            ],
            "member_node_ids": [
              "A-5a6b641c",
              "A-65d07ee7"
            ],
            "member_keys": [
              "영업이익"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 2.3506,
              "dense": 0.0,
              "rrf": 0.03667
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-36f5857b",
            "canonical_label": "목표 영업이익률",
            "aliases": [],
            "member_node_ids": [
              "A-057e5f16"
            ],
            "member_keys": [
              "목표 영업이익률"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 4.3094,
              "dense": 0.0,
              "rrf": 0.01613
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-88f7ae58",
            "canonical_label": "생산",
            "aliases": [],
            "member_node_ids": [
              "A-TBL-1652412c",
              "A-TBL-520642e9"
            ],
            "member_keys": [
              "2026_월별_생산라인_실적",
              "line_performance"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 4.1004,
              "dense": 0.0,
              "rrf": 0.01562
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-dff11fbf",
            "canonical_label": "매출 가이던스",
            "aliases": [
              "2분기 가이던스",
              "2분기 매출",
              "가이던스"
            ],
            "member_node_ids": [
              "A-e046d4a1"
            ],
            "member_keys": [
              "매출 가이던스"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 3.5898,
              "dense": 0.0,
              "rrf": 0.01538
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          }
        ],
        "accepted_candidates": [
          {
            "stage": "key_match",
            "label": "매출액",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "수익성",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "영업이익",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "목표 영업이익률",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "생산",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "매출 가이던스",
            "score": 0.0,
            "breakdown": {}
          }
        ],
        "rejected_candidates": [
          {
            "stage": "key_match",
            "label": "생산라인",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "리튬 단가",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "울산2공장 수율",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "리튬 단가",
            "score": 0.3248,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "북미 EV셀 3세대 예상규모",
            "score": 0.3202,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "수주",
            "score": 0.3189,
            "reason_code": "below_top_k"
          }
        ],
        "sub_query_count": 0,
        "sub_query_branches": [],
        "hops": [
          {
            "hop": 1,
            "steps": [
              {
                "tool": "OntologyExpandTool",
                "purpose": "질의 키워드 파생어 전개 및 온톨로지 네트워크 가중치 탐색",
                "summary": {}
              },
              {
                "tool": "APathFactTool",
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
                "summary": {}
              },
              {
                "tool": "BPathRagTool",
                "purpose": "B 경로 비정형 서술·각주·규정 맥락 초기 탐색",
                "summary": {}
              }
            ]
          },
          {
            "hop": 2,
            "steps": [
              {
                "tool": "BPathRagTool",
                "purpose": "중간 지표 변화 원인(비용·수율·맥락) 심층 RAG 탐색",
                "summary": {}
              },
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 '2026_월별_생산라인_실적' 동적 Read-Only 집계 조회",
                "summary": {}
              }
            ]
          },
          {
            "hop": 3,
            "steps": [
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 'line_performance' 동적 Read-Only 집계 조회",
                "summary": {}
              }
            ]
          }
        ],
        "network_trace": {
          "nodes": [
            {
              "node_id": "CONCEPT-b86e1935",
              "kind": "concept",
              "label": "매출액",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출액",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출액"
              }
            },
            {
              "node_id": "CONCEPT-83c70029",
              "kind": "concept",
              "label": "수익성",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 수익성",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "수익성"
              }
            },
            {
              "node_id": "CONCEPT-36f5857b",
              "kind": "concept",
              "label": "목표 영업이익률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 목표 영업이익률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "목표 영업이익률"
              }
            },
            {
              "node_id": "CONCEPT-dff11fbf",
              "kind": "concept",
              "label": "매출 가이던스",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출 가이던스",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출 가이던스"
              }
            },
            {
              "node_id": "CONCEPT-f25ccc1c",
              "kind": "concept",
              "label": "재무성과",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 재무성과",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "재무성과"
              }
            },
            {
              "node_id": "CONCEPT-c62afef8",
              "kind": "concept",
              "label": "영업이익률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익률"
              }
            },
            {
              "node_id": "CONCEPT-128c11ea",
              "kind": "concept",
              "label": "재무제표",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 재무제표",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "재무제표"
              }
            },
            {
              "node_id": "A-TBL-1652412c",
              "kind": "a_table",
              "label": "2026_월별_생산라인_실적",
              "source_doc": "2026_월별_생산라인_실적.csv",
              "loc": "sheet_1",
              "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
              "status": "table_meta",
              "as_of": "2025-04 ~ 2026-03",
              "payload": {
                "node_id": "A-TBL-1652412c",
                "record_type": "table_meta",
                "source_doc": "2026_월별_생산라인_실적.csv",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
                "loc": "sheet_1",
                "table_name": "2026_월별_생산라인_실적",
                "columns": [
                  "month",
                  "plant",
                  "line_id",
                  "output_mwh",
                  "yield_pct",
                  "defect_rate_pct"
                ],
                "period_range": "2025-04 ~ 2026-03",
                "row_count": 120,
                "summary_stats": {
                  "month": {
                    "min": 2025.0,
                    "max": 2026.0,
                    "avg": 2025.25
                  },
                  "output_mwh": {
                    "min": 435.0,
                    "max": 534.0,
                    "avg": 497.7
                  },
                  "yield_pct": {
                    "min": 84.5,
                    "max": 94.0,
                    "avg": 92.34
                  },
                  "defect_rate_pct": {
                    "min": 1.5,
                    "max": 5.4,
                    "avg": 2.05
                  }
                },
                "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
                "tags": [
                  "production_table",
                  "csv"
                ],
                "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
                "entity": "네오볼트",
                "acl_groups": []
              }
            },
            {
              "node_id": "A-TBL-520642e9",
              "kind": "a_table",
              "label": "line_performance",
              "source_doc": "2026_생산실적_rdb.sqlite",
              "loc": "rdb_table:line_performance",
              "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
              "status": "table_meta",
              "as_of": "2025-04 ~ 2025-04",
              "payload": {
                "node_id": "A-TBL-520642e9",
                "record_type": "table_meta",
                "source_doc": "2026_생산실적_rdb.sqlite",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite",
                "loc": "rdb_table:line_performance",
                "table_name": "line_performance",
                "columns": [
                  "month",
                  "plant",
                  "line_id",
                  "output_mwh",
                  "yield_pct",
                  "defect_rate_pct"
                ],
                "period_range": "2025-04 ~ 2025-04",
                "row_count": 120,
                "summary_stats": {
                  "month": {
                    "min": 2025.0,
                    "max": 2025.0,
                    "avg": 2025.0
                  },
                  "output_mwh": {
                    "min": 435.0,
                    "max": 526.0,
                    "avg": 485.8
                  },
                  "yield_pct": {
                    "min": 91.2,
                    "max": 94.0,
                    "avg": 92.88
                  },
                  "defect_rate_pct": {
                    "min": 1.5,
                    "max": 2.1,
                    "avg": 1.74
                  }
                },
                "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
                "tags": [
                  "production_rdb",
                  "sqlite"
                ],
                "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
                "entity": "네오볼트",
                "acl_groups": []
              }
            },
            {
              "node_id": "CONCEPT-02514599",
              "kind": "concept",
              "label": "Lithium Price surge",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: Lithium Price surge",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "Lithium Price surge"
              }
            },
            {
              "node_id": "CONCEPT-3890d517",
              "kind": "concept",
              "label": "단가",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 단가",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "단가"
              }
            },
            {
              "node_id": "A-7eb28d27",
              "kind": "a_fact",
              "label": "매출액",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_1/table_1",
              "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
              "status": "confirmed",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-7eb28d27",
                "record_type": "fact",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_1/table_1",
                "key": "매출액",
                "value": "4,250억원",
                "numeric_value": 4250.0,
                "unit": "억원",
                "canonical_numeric_value": 4250.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "4,040억원",
                "prev_numeric_value": 4040.0,
                "prev_as_of": "2025Q4",
                "tags": [
                  "authoritative_report",
                  "pptx"
                ],
                "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
                "acl_groups": [],
                "canonical_key": "매출액",
                "entity_scope": "전사",
                "metric_concept": "매출액",
                "measure_type": "actual",
                "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 2건(2026_1Q_경영실적_초안_v1.pptx, 2026_사업부별_매출집계_임시.xlsx)을 supersedes로 배제 후 확정 채택"
              }
            },
            {
              "node_id": "B-dc5a5962",
              "kind": "b_chunk",
              "label": "2026_1Q_경영실적_최종본_v3.pptx slide_2",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_2",
              "exp": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-dc5a5962",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_2",
                "text": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
                "page": 2,
                "linked_a_nodes": [
                  "A-7eb28d27",
                  "A-5a6b641c",
                  "A-5095348a",
                  "A-INL-ccc48f12"
                ],
                "source_tag": "authoritative_report",
                "chunk_kind": "narrative",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-8c6935bd",
              "kind": "b_chunk",
              "label": "202604_배터리원가_이슈보고서.pdf page_0",
              "source_doc": "202604_배터리원가_이슈보고서.pdf",
              "loc": "page_0",
              "exp": "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%.",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-8c6935bd",
                "source_doc": "202604_배터리원가_이슈보고서.pdf",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
                "loc": "page_0",
                "text": "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%.",
                "page": 0,
                "linked_a_nodes": [
                  "A-d62b786c",
                  "A-49d65618",
                  "A-INL-270818c0"
                ],
                "source_tag": "cost_issue_report",
                "chunk_kind": "narrative",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-b6467f67",
              "kind": "b_chunk",
              "label": "202604_배터리원가_분석노트.docx section_1",
              "source_doc": "202604_배터리원가_분석노트.docx",
              "loc": "section_1",
              "exp": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-b6467f67",
                "source_doc": "202604_배터리원가_분석노트.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
                "loc": "section_1",
                "text": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
                "page": 1,
                "linked_a_nodes": [
                  "A-dabde938",
                  "A-8b53f458",
                  "A-INL-899bc834"
                ],
                "source_tag": "cost_issue_note",
                "chunk_kind": "narrative",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-46701ec3",
              "kind": "b_chunk",
              "label": "2026_2Q_경영전략_및_수주전망_회의록.docx section_1",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1",
              "exp": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-46701ec3",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
                "page": 1,
                "linked_a_nodes": [
                  "A-e046d4a1",
                  "A-057e5f16",
                  "A-6b154609",
                  "A-11c6929f",
                  "A-INL-1cbd29d9",
                  "A-INL-309fa47a",
                  "A-INL-d3675b47"
                ],
                "source_tag": "strategy_note",
                "chunk_kind": "footnote",
                "acl_groups": []
              }
            },
            {
              "node_id": "CONCEPT-2d311bd7",
              "kind": "concept",
              "label": "영업이익",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익"
              }
            },
            {
              "node_id": "CONCEPT-6e15ff0a",
              "kind": "concept",
              "label": "당기순이익",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 당기순이익",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "당기순이익"
              }
            },
            {
              "node_id": "CONCEPT-c56e16c9",
              "kind": "concept",
              "label": "연간 CAPEX",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 연간 CAPEX",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "연간 CAPEX"
              }
            },
            {
              "node_id": "CONCEPT-4767f33d",
              "kind": "concept",
              "label": "ApexAuto",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: ApexAuto",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "ApexAuto"
              }
            }
          ],
          "edges": [
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-f1288ec1",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "EV셀"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-524f25fe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "ESS"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-dff11fbf",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "매출 가이던스"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-15447df8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "청주공장"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-15447df8",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "청주공장",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-15447df8",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "청주공장",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-df1a4400",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산1공장",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-dff11fbf",
              "dst": "CONCEPT-36f5857b",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "가이던스",
                "child": "목표 영업이익률"
              }
            }
          ]
        },
        "active_a_facts": [
          {
            "node_id": "A-7eb28d27",
            "key": "매출액",
            "value": "4,250억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-e046d4a1",
            "key": "매출 가이던스",
            "value": "4,600억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-057e5f16",
            "key": "목표 영업이익률",
            "value": "10.5%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 목표 영업이익률: 10.5% (비교 기준 2026Q1: 8.0%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-5095348a",
            "key": "당기순이익",
            "value": "255억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-5a6b641c",
            "key": "영업이익",
            "value": "340억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-11c6929f",
            "key": "연간 CAPEX",
            "value": "3,800억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 연간 CAPEX: 3,800억원 (비교 기준 2026Q1: 920억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-INL-ccc48f12",
            "key": "리튬 원재료 매입 단가 상승",
            "value": "+18.0%",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 원재료 매입 단가 상승: +18.0% — 리튬 원재료 매입 단가 상승: +18.0% [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
          },
          {
            "node_id": "A-INL-270818c0",
            "key": "Lithium Price surge",
            "value": "+18.0%",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_이슈보고서.pdf",
            "status": "unknown",
            "exp": "네오볼트 2026Q1 일반 Lithium Price surge: +18.0% — Lithium Price surge: +18.0% [출처: 202604_배터리원가_이슈보고서.pdf page_0]"
          },
          {
            "node_id": "A-dabde938",
            "key": "리튬 단가",
            "value": "14.75 USD/kg",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
          },
          {
            "node_id": "A-8b53f458",
            "key": "울산2공장 수율",
            "value": "84.5%",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
          }
        ],
        "active_clauses": [
          {
            "node_id": "CL-6eea12c7",
            "record_type": "clause",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "section_1/clause_1",
            "section_title": "",
            "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
            "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
            "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
            "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
            "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
            "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
            "tags": [
              "strategy_note",
              "docx",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        ],
        "superseded_facts": [
          {
            "node_id": "A-ae09208d",
            "key": "EV셀 매출",
            "value": "2720",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-b3667550",
            "key": "ESS 매출",
            "value": "1400",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-5d7c12a6",
            "key": "매출액",
            "value": "4120",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-e1c12456",
            "key": "매출액",
            "value": "4,180억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          },
          {
            "node_id": "A-65d07ee7",
            "key": "영업이익",
            "value": "370억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          }
        ],
        "derived_metrics": [
          {
            "key": "매출액",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 4250.0,
            "previous": 4040.0,
            "unit": "억원",
            "qoq_pct": 5.2,
            "qoq_delta": 210.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "매출 가이던스",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 4600.0,
            "previous": 4250.0,
            "unit": "억원",
            "qoq_pct": 8.2,
            "qoq_delta": 350.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "목표 영업이익률",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 10.5,
            "previous": 8.0,
            "unit": "%",
            "qoq_pct": 31.2,
            "qoq_delta": 2.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "당기순이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 255.0,
            "previous": 310.0,
            "unit": "억원",
            "qoq_pct": -17.7,
            "qoq_delta": -55.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "영업이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 340.0,
            "previous": 410.0,
            "unit": "억원",
            "qoq_pct": -17.1,
            "qoq_delta": -70.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "연간 CAPEX",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 3800.0,
            "previous": 920.0,
            "unit": "억원",
            "qoq_pct": 313.0,
            "qoq_delta": 2880.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "리튬 단가",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 14.75,
            "previous": 12.5,
            "unit": "USD/kg",
            "qoq_pct": 18.0,
            "qoq_delta": 2.25,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 수율",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 84.5,
            "previous": 91.2,
            "unit": "%",
            "qoq_pct": -7.3,
            "qoq_delta": -6.7,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          }
        ],
        "tabular_results": [
          {
            "node_id": "A-TBL-1652412c",
            "table_name": "2026_월별_생산라인_실적",
            "source_doc": "2026_월별_생산라인_실적.csv",
            "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
            "applied_filter": {
              "plant": "울산2공장"
            },
            "agg_op": "mean",
            "matched_rows": 36,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q3": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q4": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2026Q1": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 84.5,
                "avg_defect_rate_pct": 5.4
              }
            },
            "breakdown_by_filter": null
          },
          {
            "node_id": "A-TBL-520642e9",
            "table_name": "line_performance",
            "source_doc": "2026_생산실적_rdb.sqlite",
            "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
            "applied_filter": {
              "plant": "울산2공장"
            },
            "agg_op": "mean",
            "matched_rows": 36,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q3": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q4": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2026Q1": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 84.5,
                "avg_defect_rate_pct": 5.4
              }
            },
            "breakdown_by_filter": null
          }
        ],
        "file_inspect_results": [],
        "data_caveats": [],
        "abstained": false,
        "abstention": {
          "abstained": false,
          "reason": "",
          "unmatched_constraints": [],
          "message": ""
        },
        "checks": {
          "quality_pass": true,
          "abstained": false,
          "abstention_reason": "",
          "primary_coverage_pass": true,
          "fallback_used": false,
          "fallback_gap_tokens": [],
          "fidelity_pass": true,
          "required_total": 6,
          "required_confirmed": 0,
          "required_rate": 0.0,
          "anchor_rate": 1.0,
          "phase_pass": true,
          "consistency_pass": true,
          "cell_rate": 1.0,
          "period_errors": 0,
          "hop_count": 3,
          "superseded_filtered": 5,
          "visited_nodes": 45,
          "matched_cluster_count": 8,
          "sub_query_count": 0,
          "active_clause_count": 1,
          "total_latency_ms": 91.71,
          "prompt_tokens": 0,
          "completion_tokens": 0,
          "cost_usd": 0.0,
          "pii_masked_count": 0
        },
        "fidelity_report": {
          "fidelity_pass": true,
          "superseded_leaks": [],
          "unverified_numbers": [],
          "fallback_to_deterministic": false,
          "injection_sanitized_count": 0
        },
        "final_answer": "### 질의 분석 결과: 탑라인 추이와 마진 하락 원인은?\n\n#### 1. 확정 정형 지표 및 전기 대비 변화 (A 경로 + Python 결정론적 연산)\n> *※ `supersedes` 판별에 따라 잠정/구버전 데이터 제외: `2026_사업부별_매출집계_임시.xlsx`(EV셀 매출=2720, 잠정), `2026_사업부별_매출집계_임시.xlsx`(ESS 매출=1400, 잠정), `2026_사업부별_매출집계_임시.xlsx`(매출액=4120, 잠정)*\n\n| 지표 | 비교 기준 | 현재 값 | 변동 폭 | 출처 |\n|---|---|---:|---:|---|\n| 매출액 | 4040.0억원 (2025Q4) | **4250.0억원** | **+5.2%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 매출 가이던스 | 4250.0억원 (2026Q1) | **4600.0억원** | **+8.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 목표 영업이익률 | 8.0% (2026Q1) | **10.5%** | **+31.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 당기순이익 | 310.0억원 (2025Q4) | **255.0억원** | **-17.7%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 영업이익 | 410.0억원 (2025Q4) | **340.0억원** | **-17.1%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 연간 CAPEX | 920.0억원 (2026Q1) | **3800.0억원** | **+313.0%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 리튬 단가 | 12.5USD/kg (2025Q4) | **14.75USD/kg** | **+18.0%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 울산2공장 수율 | 91.2% (2025Q4) | **84.5%** | **-7.3%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 울산2공장 목표 수율 | 84.5% (2026Q1) | **91.0%** | **+7.7%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 영업이익률 | 10.1% (2025Q4) | **8.0%** | **-2.1%p** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n\n#### 1-2. 추가 확정 단건 지표 (A 경로)\n- **리튬 원재료 매입 단가 상승**: +18.0% (`2026Q1`, confirmed) — 출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2\n- **북미 완성차 고객사 ApexAuto**: 1.2조원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **유럽 EuroGrid ESS 프로젝트**: 4,500억원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **3분기 초도 물량**: 15% (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **Lithium Price surge**: +18.0% (`2026Q1`, unknown) — 출처: `202604_배터리원가_이슈보고서.pdf` page_0\n- **1분기 리튬 단가**: 12.5USD/kg (`2026Q1`, unknown) — 출처: `202604_배터리원가_분석노트.docx` section_1\n\n#### 1-3. 관련 규정 및 단서 조항\n- **[2026_2Q_경영전략_및_수주전망_회의록]** 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5 / 예외: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. (기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일) *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1/clause_1)*\n\n#### 2. 원인 및 맥락 분석 (B 경로 RAG + A-B 교차 검증)\n- 네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다. 다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다. *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2)*\n- Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%. *(출처: `202604_배터리원가_이슈보고서.pdf` page_0)*\n- 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. 첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다. 둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다. *(출처: `202604_배터리원가_분석노트.docx` section_1)*\n- 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다. [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. [각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다. *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1)*\n\n#### 3. 대용량 원천 테이블 동적 조회 결과 (`TabularQueryTool`)\n- **2026_월별_생산라인_실적** (`2026_월별_생산라인_실적.csv`, 총 120행 중 36행 조회 | 적용 필터: `{'plant': '울산2공장'}`)\n  - 기간별 집계: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n- **line_performance** (`2026_생산실적_rdb.sqlite`, 총 120행 중 36행 조회 | 적용 필터: `{'plant': '울산2공장'}`)\n  - 기간별 집계: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)",
        "total_latency_ms": 91.71
      },
      "footnote_read": {
        "scenario_key": "footnote_read",
        "query": "ApexAuto 계약의 UL9540A 인증 지연 페널티 면제 단서조항 각주 원문을 확인해줘",
        "query_frame": {
          "raw_query": "ApexAuto 계약의 UL9540A 인증 지연 페널티 면제 단서조항 각주 원문을 확인해줘",
          "resolved_query": "ApexAuto 계약의 UL9540A 인증 지연 페널티 면제 단서조항 각주 원문을 확인해줘",
          "inherited_from_session": [],
          "intents": [
            "footnote_audit"
          ],
          "primary_intent": "footnote_audit",
          "target_entities": [],
          "target_metrics": [
            "ApexAuto"
          ],
          "derived_query_concepts": [
            "예외",
            "기한",
            "footnote",
            "clause",
            "waiver",
            "exception",
            "수주",
            "파이프라인",
            "order",
            "contract"
          ],
          "time_scopes": [],
          "measure_types": [],
          "agg_op": null,
          "sub_queries": [],
          "strict_constraints": {},
          "is_simple_fact_lookup": false,
          "parse_mode": "deterministic"
        },
        "query_keywords": [
          "ApexAuto"
        ],
        "derived_keywords": [
          "예외",
          "기한",
          "footnote",
          "clause",
          "waiver",
          "exception",
          "수주",
          "파이프라인",
          "order",
          "contract",
          "매출 가이던스",
          "리스크"
        ],
        "matched_clusters": [
          {
            "cluster_id": "CONCEPT-4767f33d",
            "canonical_label": "ApexAuto",
            "aliases": [
              "북미 고객사",
              "북미 완성차",
              "에이펙스오토"
            ],
            "member_node_ids": [
              "A-INL-1cbd29d9",
              "A-2c02a90d"
            ],
            "member_keys": [
              "북미 완성차 고객사 ApexAuto",
              "북미 EV셀 3세대 예상규모"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 3.8767,
              "dense": 0.0,
              "rrf": 0.03897
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-73bc537c",
            "canonical_label": "수주",
            "aliases": [],
            "member_node_ids": [],
            "member_keys": [],
            "scores": {
              "alias": 1.0,
              "bm25": 3.1503,
              "dense": 0.0,
              "rrf": 0.03882
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-8561764a",
            "canonical_label": "북미 완성차 고객사",
            "aliases": [],
            "member_node_ids": [
              "A-INL-1cbd29d9"
            ],
            "member_keys": [
              "북미 완성차 고객사 ApexAuto"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 3.7089,
              "dense": 0.0,
              "rrf": 0.01613
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-7e0e43cc",
            "canonical_label": "예상규모",
            "aliases": [],
            "member_node_ids": [
              "A-2c02a90d",
              "A-8b2cd2f8",
              "A-85cefd87"
            ],
            "member_keys": [
              "북미 EV셀 3세대 예상규모",
              "유럽 ESS 그리드 예상규모",
              "국내 ESS 2차 예상규모"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 1.8955,
              "dense": 0.0,
              "rrf": 0.01562
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-36f5857b",
            "canonical_label": "목표 영업이익률",
            "aliases": [],
            "member_node_ids": [
              "A-057e5f16"
            ],
            "member_keys": [
              "목표 영업이익률"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 1.6106,
              "dense": 0.0,
              "rrf": 0.01538
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-26b8cef0",
            "canonical_label": "울산2공장",
            "aliases": [],
            "member_node_ids": [
              "A-6b154609"
            ],
            "member_keys": [
              "울산2공장 목표 수율"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 1.5839,
              "dense": 0.0,
              "rrf": 0.01515
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          }
        ],
        "accepted_candidates": [
          {
            "stage": "key_match",
            "label": "ApexAuto",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "수주",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "북미 완성차 고객사",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "예상규모",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "목표 영업이익률",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "울산2공장",
            "score": 0.0,
            "breakdown": {}
          }
        ],
        "rejected_candidates": [
          {
            "stage": "key_match",
            "label": "울산2공장 수율",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "매출액",
            "score": 0.1806,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "영업이익",
            "score": 0.1746,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "유럽 EuroGrid ESS 프로젝트",
            "score": 0.1698,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "당기순이익",
            "score": 0.1674,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "리튬 단가",
            "score": 0.1593,
            "reason_code": "below_top_k"
          }
        ],
        "sub_query_count": 0,
        "sub_query_branches": [],
        "hops": [
          {
            "hop": 1,
            "steps": [
              {
                "tool": "OntologyExpandTool",
                "purpose": "질의 키워드 파생어 전개 및 온톨로지 네트워크 가중치 탐색",
                "summary": {}
              },
              {
                "tool": "APathFactTool",
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
                "summary": {}
              },
              {
                "tool": "BPathRagTool",
                "purpose": "B 경로 비정형 서술·각주·규정 맥락 초기 탐색",
                "summary": {}
              }
            ]
          },
          {
            "hop": 2,
            "steps": [
              {
                "tool": "BPathRagTool",
                "purpose": "중간 지표 변화 원인(비용·수율·맥락) 심층 RAG 탐색",
                "summary": {}
              },
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 '2026_월별_생산라인_실적' 동적 Read-Only 집계 조회",
                "summary": {}
              },
              {
                "tool": "FileInspectTool",
                "purpose": "온톨로지 검증 문서 대상 원문 정밀 판독 (각주·단서조항·예외 조건 확인)",
                "summary": {}
              }
            ]
          },
          {
            "hop": 3,
            "steps": [
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 'line_performance' 동적 Read-Only 집계 조회",
                "summary": {}
              }
            ]
          }
        ],
        "network_trace": {
          "nodes": [
            {
              "node_id": "CONCEPT-4767f33d",
              "kind": "concept",
              "label": "ApexAuto",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: ApexAuto",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "ApexAuto"
              }
            },
            {
              "node_id": "CONCEPT-73bc537c",
              "kind": "concept",
              "label": "수주",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 수주",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "수주"
              }
            },
            {
              "node_id": "CONCEPT-dff11fbf",
              "kind": "concept",
              "label": "매출 가이던스",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출 가이던스",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출 가이던스"
              }
            },
            {
              "node_id": "CONCEPT-720097a0",
              "kind": "concept",
              "label": "리스크",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 리스크",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "리스크"
              }
            },
            {
              "node_id": "CONCEPT-532918a7",
              "kind": "concept",
              "label": "2026_2Q_경영전략_및_수주전망_회의록",
              "source_doc": "",
              "loc": "",
              "exp": "규정 대상 개념: 2026_2Q_경영전략_및_수주전망_회의록",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "2026_2Q_경영전략_및_수주전망_회의록"
              }
            },
            {
              "node_id": "CL-6eea12c7",
              "kind": "clause",
              "label": "2026_2Q_경영전략_및_수주전망_회의록",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1/clause_1",
              "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
              "status": "policy_clause",
              "as_of": "",
              "payload": {
                "node_id": "CL-6eea12c7",
                "record_type": "clause",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1/clause_1",
                "section_title": "",
                "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
                "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
                "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
                "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
                "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
                "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
                "tags": [
                  "strategy_note",
                  "docx",
                  "qualitative_clause"
                ],
                "acl_groups": []
              }
            },
            {
              "node_id": "CONCEPT-2ac8714c",
              "kind": "concept",
              "label": "EuroGrid",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: EuroGrid",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "EuroGrid"
              }
            },
            {
              "node_id": "B-46701ec3",
              "kind": "b_chunk",
              "label": "2026_2Q_경영전략_및_수주전망_회의록.docx section_1",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1",
              "exp": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-46701ec3",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
                "page": 1,
                "linked_a_nodes": [
                  "A-e046d4a1",
                  "A-057e5f16",
                  "A-6b154609",
                  "A-11c6929f",
                  "A-INL-1cbd29d9",
                  "A-INL-309fa47a",
                  "A-INL-d3675b47"
                ],
                "source_tag": "strategy_note",
                "chunk_kind": "footnote",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-dc5a5962",
              "kind": "b_chunk",
              "label": "2026_1Q_경영실적_최종본_v3.pptx slide_2",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_2",
              "exp": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-dc5a5962",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_2",
                "text": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
                "page": 2,
                "linked_a_nodes": [
                  "A-7eb28d27",
                  "A-5a6b641c",
                  "A-5095348a",
                  "A-INL-ccc48f12"
                ],
                "source_tag": "authoritative_report",
                "chunk_kind": "narrative",
                "acl_groups": []
              }
            },
            {
              "node_id": "CONCEPT-36f5857b",
              "kind": "concept",
              "label": "목표 영업이익률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 목표 영업이익률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "목표 영업이익률"
              }
            },
            {
              "node_id": "A-8b2cd2f8",
              "kind": "a_fact",
              "label": "유럽 ESS 그리드 예상규모",
              "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
              "loc": "sheet_1:수주파이프라인",
              "exp": "네오볼트 2026 확정 유럽 ESS 그리드 예상규모: 4500억원 [고객사=EuroGrid, 진행상태=확정] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
              "status": "confirmed",
              "as_of": "2026",
              "payload": {
                "node_id": "A-8b2cd2f8",
                "record_type": "fact",
                "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_글로벌_수주파이프라인_트래커.xlsx",
                "loc": "sheet_1:수주파이프라인",
                "key": "유럽 ESS 그리드 예상규모",
                "value": "4500",
                "numeric_value": 4500.0,
                "unit": "억원",
                "canonical_numeric_value": 4500.0,
                "canonical_unit": "억원",
                "as_of": "2026",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {
                  "고객사": "EuroGrid",
                  "진행상태": "확정"
                },
                "prev_value": null,
                "prev_numeric_value": null,
                "prev_as_of": null,
                "tags": [
                  "order_tracker",
                  "xlsx"
                ],
                "exp": "네오볼트 2026 확정 유럽 ESS 그리드 예상규모: 4500억원 [고객사=EuroGrid, 진행상태=확정] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]",
                "acl_groups": [],
                "canonical_key": "유럽 ESS 그리드 예상규모",
                "entity_scope": "EuroGrid:유럽 ESS 그리드",
                "metric_concept": "예상규모",
                "measure_type": "estimate"
              }
            },
            {
              "node_id": "CONCEPT-c56e16c9",
              "kind": "concept",
              "label": "연간 CAPEX",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 연간 CAPEX",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "연간 CAPEX"
              }
            },
            {
              "node_id": "A-e046d4a1",
              "kind": "a_fact",
              "label": "매출 가이던스",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "table_1",
              "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
              "status": "confirmed",
              "as_of": "2026Q2",
              "payload": {
                "node_id": "A-e046d4a1",
                "record_type": "fact",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "table_1",
                "key": "매출 가이던스",
                "value": "4,600억원",
                "numeric_value": 4600.0,
                "unit": "억원",
                "canonical_numeric_value": 4600.0,
                "canonical_unit": "억원",
                "as_of": "2026Q2",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "4,250억원",
                "prev_numeric_value": 4250.0,
                "prev_as_of": "2026Q1",
                "tags": [
                  "strategy_note",
                  "docx"
                ],
                "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]",
                "acl_groups": [],
                "canonical_key": "매출 가이던스",
                "entity_scope": "전사",
                "metric_concept": "매출 가이던스",
                "measure_type": "guidance"
              }
            },
            {
              "node_id": "CONCEPT-01eb321d",
              "kind": "concept",
              "label": "북미 EV셀 3세대",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 북미 EV셀 3세대",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "북미 EV셀 3세대"
              }
            },
            {
              "node_id": "CONCEPT-8561764a",
              "kind": "concept",
              "label": "북미 완성차 고객사",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 북미 완성차 고객사",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "북미 완성차 고객사"
              }
            },
            {
              "node_id": "CONCEPT-8959a13f",
              "kind": "concept",
              "label": "울산2공장 목표 수율",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장 목표 수율",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장 목표 수율"
              }
            },
            {
              "node_id": "CONCEPT-7e0e43cc",
              "kind": "concept",
              "label": "예상규모",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 예상규모",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "예상규모"
              }
            },
            {
              "node_id": "CONCEPT-913a74b9",
              "kind": "concept",
              "label": "전략",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 전략",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "전략"
              }
            },
            {
              "node_id": "CONCEPT-26b8cef0",
              "kind": "concept",
              "label": "울산2공장",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장"
              }
            },
            {
              "node_id": "A-INL-1cbd29d9",
              "kind": "a_fact",
              "label": "북미 완성차 고객사 ApexAuto",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1",
              "exp": "네오볼트 2026Q2 확정 북미 완성차 고객사 ApexAuto: 1.2조원 — 북미 완성차 고객사 ApexAuto: 1.2조원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
              "status": "confirmed",
              "as_of": "2026Q2",
              "payload": {
                "node_id": "A-INL-1cbd29d9",
                "record_type": "fact",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "key": "북미 완성차 고객사 ApexAuto",
                "value": "1.2조원",
                "numeric_value": 1.2,
                "unit": "조원",
                "canonical_numeric_value": 12000.0,
                "canonical_unit": "억원",
                "as_of": "2026Q2",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": null,
                "prev_numeric_value": null,
                "prev_as_of": null,
                "tags": [
                  "strategy_note",
                  "docx",
                  "inline_metric"
                ],
                "exp": "네오볼트 2026Q2 확정 북미 완성차 고객사 ApexAuto: 1.2조원 — 북미 완성차 고객사 ApexAuto: 1.2조원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
                "acl_groups": [],
                "canonical_key": "북미 완성차 고객사 ApexAuto",
                "entity_scope": "북미 완성차 고객사",
                "metric_concept": "ApexAuto",
                "measure_type": "actual"
              }
            }
          ],
          "edges": [
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-dff11fbf",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "매출 가이던스"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-15447df8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "청주공장"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-15447df8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "청주공장"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-b13c13dd",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "불량률",
                "child": "울산2공장 수율"
              }
            },
            {
              "src": "CONCEPT-b13c13dd",
              "dst": "CONCEPT-15447df8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "불량률",
                "child": "청주공장"
              }
            },
            {
              "src": "CONCEPT-15447df8",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "청주공장",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-15447df8",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "청주공장",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-15447df8",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "청주공장",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-15447df8",
              "dst": "CONCEPT-26b8cef0",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "청주공장",
                "child": "울산2공장"
              }
            },
            {
              "src": "CONCEPT-df1a4400",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산1공장",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-df1a4400",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산1공장",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-df1a4400",
              "dst": "CONCEPT-26b8cef0",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산1공장",
                "child": "울산2공장"
              }
            },
            {
              "src": "CONCEPT-26b8cef0",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산2공장",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-26b8cef0",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산2공장",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-26b8cef0",
              "dst": "CONCEPT-8959a13f",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "울산2공장",
                "child": "울산2공장 목표 수율"
              }
            },
            {
              "src": "CONCEPT-73bc537c",
              "dst": "CONCEPT-01eb321d",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수주",
                "child": "북미 EV셀 3세대"
              }
            },
            {
              "src": "CONCEPT-73bc537c",
              "dst": "CONCEPT-4767f33d",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수주",
                "child": "ApexAuto"
              }
            },
            {
              "src": "CONCEPT-73bc537c",
              "dst": "CONCEPT-2ac8714c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수주",
                "child": "EuroGrid"
              }
            },
            {
              "src": "CONCEPT-73bc537c",
              "dst": "CONCEPT-dff11fbf",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수주",
                "child": "매출 가이던스"
              }
            },
            {
              "src": "CONCEPT-73bc537c",
              "dst": "CONCEPT-720097a0",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수주",
                "child": "리스크"
              }
            },
            {
              "src": "CONCEPT-dff11fbf",
              "dst": "CONCEPT-36f5857b",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "가이던스",
                "child": "목표 영업이익률"
              }
            }
          ]
        },
        "active_a_facts": [
          {
            "node_id": "A-e046d4a1",
            "key": "매출 가이던스",
            "value": "4,600억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-INL-1cbd29d9",
            "key": "북미 완성차 고객사 ApexAuto",
            "value": "1.2조원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 북미 완성차 고객사 ApexAuto: 1.2조원 — 북미 완성차 고객사 ApexAuto: 1.2조원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]"
          },
          {
            "node_id": "A-8b2cd2f8",
            "key": "유럽 ESS 그리드 예상규모",
            "value": "4500",
            "as_of": "2026",
            "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
            "status": "confirmed",
            "exp": "네오볼트 2026 확정 유럽 ESS 그리드 예상규모: 4500억원 [고객사=EuroGrid, 진행상태=확정] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]"
          },
          {
            "node_id": "A-11c6929f",
            "key": "연간 CAPEX",
            "value": "3,800억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 연간 CAPEX: 3,800억원 (비교 기준 2026Q1: 920억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-057e5f16",
            "key": "목표 영업이익률",
            "value": "10.5%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 목표 영업이익률: 10.5% (비교 기준 2026Q1: 8.0%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-6b154609",
            "key": "울산2공장 목표 수율",
            "value": "91.0%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 울산2공장 목표 수율: 91.0% (비교 기준 2026Q1: 84.5%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-INL-d3675b47",
            "key": "3분기 초도 물량",
            "value": "15%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 3분기 초도 물량: 15% — 3분기 초도 물량: 15% [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]"
          },
          {
            "node_id": "A-INL-ccc48f12",
            "key": "리튬 원재료 매입 단가 상승",
            "value": "+18.0%",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 원재료 매입 단가 상승: +18.0% — 리튬 원재료 매입 단가 상승: +18.0% [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
          },
          {
            "node_id": "A-INL-309fa47a",
            "key": "유럽 EuroGrid ESS 프로젝트",
            "value": "4,500억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 유럽 EuroGrid ESS 프로젝트: 4,500억원 — 유럽 EuroGrid ESS 프로젝트: 4,500억원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]"
          },
          {
            "node_id": "A-5095348a",
            "key": "당기순이익",
            "value": "255억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          }
        ],
        "active_clauses": [
          {
            "node_id": "CL-6eea12c7",
            "record_type": "clause",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "section_1/clause_1",
            "section_title": "",
            "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
            "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
            "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
            "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
            "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
            "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
            "tags": [
              "strategy_note",
              "docx",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        ],
        "superseded_facts": [
          {
            "node_id": "A-ae09208d",
            "key": "EV셀 매출",
            "value": "2720",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-b3667550",
            "key": "ESS 매출",
            "value": "1400",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          }
        ],
        "derived_metrics": [
          {
            "key": "매출 가이던스",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 4600.0,
            "previous": 4250.0,
            "unit": "억원",
            "qoq_pct": 8.2,
            "qoq_delta": 350.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "연간 CAPEX",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 3800.0,
            "previous": 920.0,
            "unit": "억원",
            "qoq_pct": 313.0,
            "qoq_delta": 2880.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "목표 영업이익률",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 10.5,
            "previous": 8.0,
            "unit": "%",
            "qoq_pct": 31.2,
            "qoq_delta": 2.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 목표 수율",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 91.0,
            "previous": 84.5,
            "unit": "%",
            "qoq_pct": 7.7,
            "qoq_delta": 6.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "당기순이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 255.0,
            "previous": 310.0,
            "unit": "억원",
            "qoq_pct": -17.7,
            "qoq_delta": -55.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "매출액",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 4250.0,
            "previous": 4040.0,
            "unit": "억원",
            "qoq_pct": 5.2,
            "qoq_delta": 210.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "영업이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 340.0,
            "previous": 410.0,
            "unit": "억원",
            "qoq_pct": -17.1,
            "qoq_delta": -70.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "영업이익률",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 8.0,
            "previous": 10.1,
            "unit": "%",
            "qoq_pct": null,
            "qoq_delta": -2.1,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          }
        ],
        "tabular_results": [
          {
            "node_id": "A-TBL-1652412c",
            "table_name": "2026_월별_생산라인_실적",
            "source_doc": "2026_월별_생산라인_실적.csv",
            "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
            "applied_filter": {
              "plant": "울산2공장"
            },
            "agg_op": "mean",
            "matched_rows": 36,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q3": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q4": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2026Q1": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 84.5,
                "avg_defect_rate_pct": 5.4
              }
            },
            "breakdown_by_filter": null
          },
          {
            "node_id": "A-TBL-520642e9",
            "table_name": "line_performance",
            "source_doc": "2026_생산실적_rdb.sqlite",
            "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
            "applied_filter": {
              "plant": "울산2공장"
            },
            "agg_op": "mean",
            "matched_rows": 36,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q3": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q4": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2026Q1": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 84.5,
                "avg_defect_rate_pct": 5.4
              }
            },
            "breakdown_by_filter": null
          }
        ],
        "file_inspect_results": [
          {
            "mode": "grounded_read",
            "hits": [
              {
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "line_start": 7,
                "line_end": 11,
                "score": 13.5,
                "matched_terms": [
                  "apexauto",
                  "계약",
                  "ul9540a",
                  "인증",
                  "지연",
                  "페널티",
                  "면제",
                  "단서조항",
                  "각주",
                  "단서",
                  "조항"
                ],
                "excerpt": "울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다."
              },
              {
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "line_start": 4,
                "line_end": 8,
                "score": 6.5,
                "matched_terms": [
                  "apexauto",
                  "계약",
                  "인증",
                  "지연",
                  "수주"
                ],
                "excerpt": "[loc: section_1]\n네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다."
              },
              {
                "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
                "loc": "sheet_1:수주파이프라인",
                "line_start": 5,
                "line_end": 9,
                "score": 2.3,
                "matched_terms": [
                  "apexauto",
                  "지연"
                ],
                "excerpt": "| 프로젝트명 | 고객사 | 예상규모(억원) | 진행상태 |\n| --- | --- | --- | --- |\n| 북미 EV셀 3세대 | ApexAuto | 12000 | 협의지연 |\n| 유럽 ESS 그리드 | EuroGrid | 4500 | 확정 |\n| 국내 ESS 2차 | K-Energy | 2800 | 검토중 |"
              }
            ]
          }
        ],
        "data_caveats": [],
        "abstained": false,
        "abstention": {
          "abstained": false,
          "reason": "",
          "unmatched_constraints": [],
          "message": ""
        },
        "checks": {
          "quality_pass": true,
          "abstained": false,
          "abstention_reason": "",
          "primary_coverage_pass": true,
          "fallback_used": false,
          "fallback_gap_tokens": [],
          "fidelity_pass": true,
          "required_total": 1,
          "required_confirmed": 1,
          "required_rate": 1.0,
          "anchor_rate": 1.0,
          "phase_pass": true,
          "consistency_pass": true,
          "cell_rate": 1.0,
          "period_errors": 0,
          "hop_count": 3,
          "superseded_filtered": 2,
          "visited_nodes": 45,
          "matched_cluster_count": 8,
          "sub_query_count": 0,
          "active_clause_count": 1,
          "total_latency_ms": 80.44,
          "prompt_tokens": 0,
          "completion_tokens": 0,
          "cost_usd": 0.0,
          "pii_masked_count": 0
        },
        "fidelity_report": {
          "fidelity_pass": true,
          "superseded_leaks": [],
          "unverified_numbers": [],
          "fallback_to_deterministic": false,
          "injection_sanitized_count": 0
        },
        "final_answer": "### 질의 분석 결과: ApexAuto 계약의 UL9540A 인증 지연 페널티 면제 단서조항 각주 원문을 확인해줘\n\n#### 1. 확정 정형 지표 및 전기 대비 변화 (A 경로 + Python 결정론적 연산)\n> *※ `supersedes` 판별에 따라 잠정/구버전 데이터 제외: `2026_사업부별_매출집계_임시.xlsx`(EV셀 매출=2720, 잠정), `2026_사업부별_매출집계_임시.xlsx`(ESS 매출=1400, 잠정)*\n\n| 지표 | 비교 기준 | 현재 값 | 변동 폭 | 출처 |\n|---|---|---:|---:|---|\n| 매출 가이던스 | 4250.0억원 (2026Q1) | **4600.0억원** | **+8.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 연간 CAPEX | 920.0억원 (2026Q1) | **3800.0억원** | **+313.0%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 목표 영업이익률 | 8.0% (2026Q1) | **10.5%** | **+31.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 울산2공장 목표 수율 | 84.5% (2026Q1) | **91.0%** | **+7.7%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 당기순이익 | 310.0억원 (2025Q4) | **255.0억원** | **-17.7%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 매출액 | 4040.0억원 (2025Q4) | **4250.0억원** | **+5.2%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 영업이익 | 410.0억원 (2025Q4) | **340.0억원** | **-17.1%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 영업이익률 | 10.1% (2025Q4) | **8.0%** | **-2.1%p** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n\n#### 1-2. 추가 확정 단건 지표 (A 경로)\n- **북미 완성차 고객사 ApexAuto**: 1.2조원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **북미 EV셀 3세대 예상규모**: 12000 [고객사=ApexAuto, 진행상태=협의지연] (`2026`, unknown) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n- **유럽 ESS 그리드 예상규모**: 4500 [고객사=EuroGrid, 진행상태=확정] (`2026`, confirmed) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n- **3분기 초도 물량**: 15% (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **리튬 원재료 매입 단가 상승**: +18.0% (`2026Q1`, confirmed) — 출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2\n- **유럽 EuroGrid ESS 프로젝트**: 4,500억원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **국내 ESS 2차 예상규모**: 2800 [고객사=K-Energy, 진행상태=검토중] (`2026`, unknown) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n\n#### 1-3. 관련 규정 및 단서 조항\n- **[2026_2Q_경영전략_및_수주전망_회의록]** 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5 / 예외: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. (기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일) *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1/clause_1)*\n\n#### 2. 원인 및 맥락 분석 (B 경로 RAG + A-B 교차 검증)\n- 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다. [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. [각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다. *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1)*\n- 네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다. 다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다. *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2)*\n\n#### 3. 대용량 원천 테이블 동적 조회 결과 (`TabularQueryTool`)\n- **2026_월별_생산라인_실적** (`2026_월별_생산라인_실적.csv`, 총 120행 중 36행 조회 | 적용 필터: `{'plant': '울산2공장'}`)\n  - 기간별 집계: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n- **line_performance** (`2026_생산실적_rdb.sqlite`, 총 120행 중 36행 조회 | 적용 필터: `{'plant': '울산2공장'}`)\n  - 기간별 집계: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n\n#### 4. 원문 정밀 판독 결과 (`FileInspectTool` · Ontology-Grounded Hybrid)\n- **[grounded_read] `2026_2Q_경영전략_및_수주전망_회의록.docx`** (`section_1`, L7-L11): 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다. [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. [각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.\n- **[grounded_read] `2026_2Q_경영전략_및_수주전망_회의록.docx`** (`section_1`, L4-L8): [loc: section_1] 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n- **[grounded_read] `2026_글로벌_수주파이프라인_트래커.xlsx`** (`sheet_1:수주파이프라인`, L5-L9): | 프로젝트명 | 고객사 | 예상규모(억원) | 진행상태 | | --- | --- | --- | --- | | 북미 EV셀 3세대 | ApexAuto | 12000 | 협의지연 | | 유럽 ESS 그리드 | EuroGrid | 4500 | 확정 | | 국내 ESS 2차 | K-Energy | 2800 | 검토중 |",
        "total_latency_ms": 80.44
      },
      "longtail_gap": {
        "scenario_key": "longtail_gap",
        "query": "생산라인 L1·L2의 output_mwh 원문 기록과 미등록 설비 Model-XK9 언급 여부를 찾아줘",
        "query_frame": {
          "raw_query": "생산라인 L1·L2의 output_mwh 원문 기록과 미등록 설비 Model-XK9 언급 여부를 찾아줘",
          "resolved_query": "생산라인 L1·L2의 output_mwh 원문 기록과 미등록 설비 Model-XK9 언급 여부를 찾아줘",
          "inherited_from_session": [],
          "intents": [
            "fact_lookup"
          ],
          "primary_intent": "fact_lookup",
          "target_entities": [],
          "target_metrics": [
            "생산",
            "생산라인"
          ],
          "derived_query_concepts": [],
          "time_scopes": [],
          "measure_types": [],
          "agg_op": null,
          "sub_queries": [],
          "strict_constraints": {},
          "is_simple_fact_lookup": false,
          "parse_mode": "deterministic"
        },
        "query_keywords": [
          "생산",
          "생산라인"
        ],
        "derived_keywords": [
          "울산2공장 수율",
          "울산1공장",
          "청주공장",
          "수율",
          "불량률",
          "수익성",
          "영업이익",
          "제조원가",
          "원가",
          "울산2공장",
          "리스크"
        ],
        "matched_clusters": [
          {
            "cluster_id": "CONCEPT-88f7ae58",
            "canonical_label": "생산",
            "aliases": [],
            "member_node_ids": [
              "A-TBL-1652412c",
              "A-TBL-520642e9"
            ],
            "member_keys": [
              "2026_월별_생산라인_실적",
              "line_performance"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 10.8815,
              "dense": 0.2444,
              "rrf": 0.05386
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-e4423bbe",
            "canonical_label": "생산라인",
            "aliases": [],
            "member_node_ids": [
              "A-TBL-1652412c"
            ],
            "member_keys": [
              "2026_월별_생산라인_실적"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 10.3888,
              "dense": 0.3036,
              "rrf": 0.05346
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          }
        ],
        "accepted_candidates": [
          {
            "stage": "key_match",
            "label": "생산",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "생산라인",
            "score": 0.0,
            "breakdown": {}
          }
        ],
        "rejected_candidates": [
          {
            "stage": "graph_traverse",
            "label": "북미 완성차 고객사 ApexAuto",
            "score": 0.3053,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "매출 가이던스",
            "score": 0.2984,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "리튬 원재료 매입 단가 상승",
            "score": 0.2977,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "수주",
            "score": 0.2773,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "3분기 초도 물량",
            "score": 0.231,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "3분기 초도 물량",
            "score": 0.2079,
            "reason_code": "below_top_k"
          }
        ],
        "sub_query_count": 0,
        "sub_query_branches": [],
        "hops": [
          {
            "hop": 1,
            "steps": [
              {
                "tool": "OntologyExpandTool",
                "purpose": "질의 키워드 파생어 전개 및 온톨로지 네트워크 가중치 탐색",
                "summary": {}
              },
              {
                "tool": "APathFactTool",
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
                "summary": {}
              },
              {
                "tool": "BPathRagTool",
                "purpose": "B 경로 비정형 서술·각주·규정 맥락 초기 탐색",
                "summary": {}
              }
            ]
          },
          {
            "hop": 2,
            "steps": [
              {
                "tool": "BPathRagTool",
                "purpose": "중간 지표 변화 원인(비용·수율·맥락) 심층 RAG 탐색",
                "summary": {}
              },
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 '2026_월별_생산라인_실적' 동적 Read-Only 집계 조회",
                "summary": {}
              },
              {
                "tool": "FileInspectTool",
                "purpose": "미등록 롱테일 질의 대응 — 배제 문서 제외 전체 정규화 원문 폴백 Grep",
                "summary": {}
              }
            ]
          },
          {
            "hop": 3,
            "steps": [
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 'line_performance' 동적 Read-Only 집계 조회",
                "summary": {}
              }
            ]
          }
        ],
        "network_trace": {
          "nodes": [
            {
              "node_id": "CONCEPT-88f7ae58",
              "kind": "concept",
              "label": "생산",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 생산",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "생산"
              }
            },
            {
              "node_id": "CONCEPT-e4423bbe",
              "kind": "concept",
              "label": "생산라인",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 생산라인",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "생산라인"
              }
            },
            {
              "node_id": "CONCEPT-2d311bd7",
              "kind": "concept",
              "label": "영업이익",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익"
              }
            },
            {
              "node_id": "CONCEPT-c62afef8",
              "kind": "concept",
              "label": "영업이익률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익률"
              }
            },
            {
              "node_id": "CONCEPT-2a5f9a58",
              "kind": "concept",
              "label": "제조원가",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 제조원가",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "제조원가"
              }
            },
            {
              "node_id": "CONCEPT-83c70029",
              "kind": "concept",
              "label": "수익성",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 수익성",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "수익성"
              }
            },
            {
              "node_id": "CONCEPT-2585006c",
              "kind": "concept",
              "label": "울산2공장 수율",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장 수율",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장 수율"
              }
            },
            {
              "node_id": "CONCEPT-d1ccc52a",
              "kind": "concept",
              "label": "원가",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 원가",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "원가"
              }
            },
            {
              "node_id": "CONCEPT-b13c13dd",
              "kind": "concept",
              "label": "불량률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 불량률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "불량률"
              }
            },
            {
              "node_id": "CONCEPT-df1a4400",
              "kind": "concept",
              "label": "울산1공장",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산1공장",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산1공장"
              }
            },
            {
              "node_id": "CONCEPT-15447df8",
              "kind": "concept",
              "label": "청주공장",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 청주공장",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "청주공장"
              }
            },
            {
              "node_id": "CONCEPT-26b8cef0",
              "kind": "concept",
              "label": "울산2공장",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장"
              }
            },
            {
              "node_id": "CONCEPT-8959a13f",
              "kind": "concept",
              "label": "울산2공장 목표 수율",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 울산2공장 목표 수율",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "울산2공장 목표 수율"
              }
            },
            {
              "node_id": "CONCEPT-720097a0",
              "kind": "concept",
              "label": "리스크",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 리스크",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "리스크"
              }
            },
            {
              "node_id": "CONCEPT-36f5857b",
              "kind": "concept",
              "label": "목표 영업이익률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 목표 영업이익률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "목표 영업이익률"
              }
            },
            {
              "node_id": "CL-6eea12c7",
              "kind": "clause",
              "label": "2026_2Q_경영전략_및_수주전망_회의록",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1/clause_1",
              "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
              "status": "policy_clause",
              "as_of": "",
              "payload": {
                "node_id": "CL-6eea12c7",
                "record_type": "clause",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1/clause_1",
                "section_title": "",
                "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
                "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
                "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
                "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
                "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
                "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
                "tags": [
                  "strategy_note",
                  "docx",
                  "qualitative_clause"
                ],
                "acl_groups": []
              }
            },
            {
              "node_id": "A-TBL-1652412c",
              "kind": "a_table",
              "label": "2026_월별_생산라인_실적",
              "source_doc": "2026_월별_생산라인_실적.csv",
              "loc": "sheet_1",
              "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
              "status": "table_meta",
              "as_of": "2025-04 ~ 2026-03",
              "payload": {
                "node_id": "A-TBL-1652412c",
                "record_type": "table_meta",
                "source_doc": "2026_월별_생산라인_실적.csv",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
                "loc": "sheet_1",
                "table_name": "2026_월별_생산라인_실적",
                "columns": [
                  "month",
                  "plant",
                  "line_id",
                  "output_mwh",
                  "yield_pct",
                  "defect_rate_pct"
                ],
                "period_range": "2025-04 ~ 2026-03",
                "row_count": 120,
                "summary_stats": {
                  "month": {
                    "min": 2025.0,
                    "max": 2026.0,
                    "avg": 2025.25
                  },
                  "output_mwh": {
                    "min": 435.0,
                    "max": 534.0,
                    "avg": 497.7
                  },
                  "yield_pct": {
                    "min": 84.5,
                    "max": 94.0,
                    "avg": 92.34
                  },
                  "defect_rate_pct": {
                    "min": 1.5,
                    "max": 5.4,
                    "avg": 2.05
                  }
                },
                "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
                "tags": [
                  "production_table",
                  "csv"
                ],
                "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
                "entity": "네오볼트",
                "acl_groups": []
              }
            },
            {
              "node_id": "A-TBL-520642e9",
              "kind": "a_table",
              "label": "line_performance",
              "source_doc": "2026_생산실적_rdb.sqlite",
              "loc": "rdb_table:line_performance",
              "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
              "status": "table_meta",
              "as_of": "2025-04 ~ 2025-04",
              "payload": {
                "node_id": "A-TBL-520642e9",
                "record_type": "table_meta",
                "source_doc": "2026_생산실적_rdb.sqlite",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite",
                "loc": "rdb_table:line_performance",
                "table_name": "line_performance",
                "columns": [
                  "month",
                  "plant",
                  "line_id",
                  "output_mwh",
                  "yield_pct",
                  "defect_rate_pct"
                ],
                "period_range": "2025-04 ~ 2025-04",
                "row_count": 120,
                "summary_stats": {
                  "month": {
                    "min": 2025.0,
                    "max": 2025.0,
                    "avg": 2025.0
                  },
                  "output_mwh": {
                    "min": 435.0,
                    "max": 526.0,
                    "avg": 485.8
                  },
                  "yield_pct": {
                    "min": 91.2,
                    "max": 94.0,
                    "avg": 92.88
                  },
                  "defect_rate_pct": {
                    "min": 1.5,
                    "max": 2.1,
                    "avg": 1.74
                  }
                },
                "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
                "tags": [
                  "production_rdb",
                  "sqlite"
                ],
                "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
                "entity": "네오볼트",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-b6467f67",
              "kind": "b_chunk",
              "label": "202604_배터리원가_분석노트.docx section_1",
              "source_doc": "202604_배터리원가_분석노트.docx",
              "loc": "section_1",
              "exp": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-b6467f67",
                "source_doc": "202604_배터리원가_분석노트.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/202604_배터리원가_분석노트.docx",
                "loc": "section_1",
                "text": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
                "page": 1,
                "linked_a_nodes": [
                  "A-dabde938",
                  "A-8b53f458",
                  "A-INL-899bc834"
                ],
                "source_tag": "cost_issue_note",
                "chunk_kind": "narrative",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-46701ec3",
              "kind": "b_chunk",
              "label": "2026_2Q_경영전략_및_수주전망_회의록.docx section_1",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1",
              "exp": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-46701ec3",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
                "page": 1,
                "linked_a_nodes": [
                  "A-e046d4a1",
                  "A-057e5f16",
                  "A-6b154609",
                  "A-11c6929f",
                  "A-INL-1cbd29d9",
                  "A-INL-309fa47a",
                  "A-INL-d3675b47"
                ],
                "source_tag": "strategy_note",
                "chunk_kind": "footnote",
                "acl_groups": []
              }
            }
          ],
          "edges": [
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "울산2공장 수율"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "울산2공장 수율"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-d1ccc52a",
              "dst": "CONCEPT-213530a2",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "원가",
                "child": "LTA"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "울산1공장"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-15447df8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "청주공장"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-b13c13dd",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "불량률"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-df1a4400",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "울산1공장"
              }
            }
          ]
        },
        "active_a_facts": [
          {
            "node_id": "A-5a6b641c",
            "key": "영업이익",
            "value": "340억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-057e5f16",
            "key": "목표 영업이익률",
            "value": "10.5%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 목표 영업이익률: 10.5% (비교 기준 2026Q1: 8.0%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-8b53f458",
            "key": "울산2공장 수율",
            "value": "84.5%",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
          },
          {
            "node_id": "A-6b154609",
            "key": "울산2공장 목표 수율",
            "value": "91.0%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 울산2공장 목표 수율: 91.0% (비교 기준 2026Q1: 84.5%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-5095348a",
            "key": "당기순이익",
            "value": "255억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-e046d4a1",
            "key": "매출 가이던스",
            "value": "4,600억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-11c6929f",
            "key": "연간 CAPEX",
            "value": "3,800억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 연간 CAPEX: 3,800억원 (비교 기준 2026Q1: 920억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-INL-270818c0",
            "key": "Lithium Price surge",
            "value": "+18.0%",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_이슈보고서.pdf",
            "status": "unknown",
            "exp": "네오볼트 2026Q1 일반 Lithium Price surge: +18.0% — Lithium Price surge: +18.0% [출처: 202604_배터리원가_이슈보고서.pdf page_0]"
          },
          {
            "node_id": "A-2c02a90d",
            "key": "북미 EV셀 3세대 예상규모",
            "value": "12000",
            "as_of": "2026",
            "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
            "status": "unknown",
            "exp": "네오볼트 2026 일반 북미 EV셀 3세대 예상규모: 12000억원 [고객사=ApexAuto, 진행상태=협의지연] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]"
          },
          {
            "node_id": "A-dabde938",
            "key": "리튬 단가",
            "value": "14.75 USD/kg",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
          }
        ],
        "active_clauses": [
          {
            "node_id": "CL-6eea12c7",
            "record_type": "clause",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "section_1/clause_1",
            "section_title": "",
            "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
            "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
            "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
            "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
            "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
            "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
            "tags": [
              "strategy_note",
              "docx",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        ],
        "superseded_facts": [
          {
            "node_id": "A-65d07ee7",
            "key": "영업이익",
            "value": "370억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          },
          {
            "node_id": "A-49d65618",
            "key": "Ulsan Plant 2 Yield",
            "value": "84.5",
            "source_doc": "202604_배터리원가_이슈보고서.pdf"
          },
          {
            "node_id": "A-d62b786c",
            "key": "Lithium Price",
            "value": "14.75",
            "source_doc": "202604_배터리원가_이슈보고서.pdf"
          }
        ],
        "derived_metrics": [
          {
            "key": "영업이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 340.0,
            "previous": 410.0,
            "unit": "억원",
            "qoq_pct": -17.1,
            "qoq_delta": -70.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "목표 영업이익률",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 10.5,
            "previous": 8.0,
            "unit": "%",
            "qoq_pct": 31.2,
            "qoq_delta": 2.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 수율",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 84.5,
            "previous": 91.2,
            "unit": "%",
            "qoq_pct": -7.3,
            "qoq_delta": -6.7,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 목표 수율",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 91.0,
            "previous": 84.5,
            "unit": "%",
            "qoq_pct": 7.7,
            "qoq_delta": 6.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "당기순이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 255.0,
            "previous": 310.0,
            "unit": "억원",
            "qoq_pct": -17.7,
            "qoq_delta": -55.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "매출 가이던스",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 4600.0,
            "previous": 4250.0,
            "unit": "억원",
            "qoq_pct": 8.2,
            "qoq_delta": 350.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "연간 CAPEX",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 3800.0,
            "previous": 920.0,
            "unit": "억원",
            "qoq_pct": 313.0,
            "qoq_delta": 2880.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "리튬 단가",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 14.75,
            "previous": 12.5,
            "unit": "USD/kg",
            "qoq_pct": 18.0,
            "qoq_delta": 2.25,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          }
        ],
        "tabular_results": [
          {
            "node_id": "A-TBL-1652412c",
            "table_name": "2026_월별_생산라인_실적",
            "source_doc": "2026_월별_생산라인_실적.csv",
            "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
            "applied_filter": {
              "plant": [
                "울산1공장",
                "울산2공장",
                "청주공장"
              ]
            },
            "agg_op": "mean",
            "matched_rows": 120,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 30.0,
                "avg_output_mwh": 497.7,
                "avg_yield_pct": 92.84,
                "avg_defect_rate_pct": 1.8
              },
              "2025Q3": {
                "count": 30.0,
                "avg_output_mwh": 497.7,
                "avg_yield_pct": 92.84,
                "avg_defect_rate_pct": 1.8
              },
              "2025Q4": {
                "count": 30.0,
                "avg_output_mwh": 497.7,
                "avg_yield_pct": 92.84,
                "avg_defect_rate_pct": 1.8
              },
              "2026Q1": {
                "count": 30.0,
                "avg_output_mwh": 497.7,
                "avg_yield_pct": 90.83,
                "avg_defect_rate_pct": 2.79
              }
            },
            "breakdown_by_filter": {
              "울산1공장": {
                "2025Q2": {
                  "count": 9.0,
                  "avg_output_mwh": 518.0,
                  "avg_yield_pct": 94.0,
                  "avg_defect_rate_pct": 1.5
                },
                "2025Q3": {
                  "count": 9.0,
                  "avg_output_mwh": 518.0,
                  "avg_yield_pct": 94.0,
                  "avg_defect_rate_pct": 1.5
                },
                "2025Q4": {
                  "count": 9.0,
                  "avg_output_mwh": 518.0,
                  "avg_yield_pct": 94.0,
                  "avg_defect_rate_pct": 1.5
                },
                "2026Q1": {
                  "count": 9.0,
                  "avg_output_mwh": 518.0,
                  "avg_yield_pct": 94.0,
                  "avg_defect_rate_pct": 1.5
                }
              },
              "울산2공장": {
                "2025Q2": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2025Q3": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2025Q4": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2026Q1": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 84.5,
                  "avg_defect_rate_pct": 5.4
                }
              },
              "청주공장": {
                "2025Q2": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2025Q3": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2025Q4": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2026Q1": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                }
              }
            }
          },
          {
            "node_id": "A-TBL-520642e9",
            "table_name": "line_performance",
            "source_doc": "2026_생산실적_rdb.sqlite",
            "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
            "applied_filter": {
              "plant": [
                "울산1공장",
                "울산2공장",
                "청주공장"
              ]
            },
            "agg_op": "mean",
            "matched_rows": 120,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 30.0,
                "avg_output_mwh": 497.7,
                "avg_yield_pct": 92.84,
                "avg_defect_rate_pct": 1.8
              },
              "2025Q3": {
                "count": 30.0,
                "avg_output_mwh": 497.7,
                "avg_yield_pct": 92.84,
                "avg_defect_rate_pct": 1.8
              },
              "2025Q4": {
                "count": 30.0,
                "avg_output_mwh": 497.7,
                "avg_yield_pct": 92.84,
                "avg_defect_rate_pct": 1.8
              },
              "2026Q1": {
                "count": 30.0,
                "avg_output_mwh": 497.7,
                "avg_yield_pct": 90.83,
                "avg_defect_rate_pct": 2.79
              }
            },
            "breakdown_by_filter": {
              "울산1공장": {
                "2025Q2": {
                  "count": 9.0,
                  "avg_output_mwh": 518.0,
                  "avg_yield_pct": 94.0,
                  "avg_defect_rate_pct": 1.5
                },
                "2025Q3": {
                  "count": 9.0,
                  "avg_output_mwh": 518.0,
                  "avg_yield_pct": 94.0,
                  "avg_defect_rate_pct": 1.5
                },
                "2025Q4": {
                  "count": 9.0,
                  "avg_output_mwh": 518.0,
                  "avg_yield_pct": 94.0,
                  "avg_defect_rate_pct": 1.5
                },
                "2026Q1": {
                  "count": 9.0,
                  "avg_output_mwh": 518.0,
                  "avg_yield_pct": 94.0,
                  "avg_defect_rate_pct": 1.5
                }
              },
              "울산2공장": {
                "2025Q2": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2025Q3": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2025Q4": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 91.2,
                  "avg_defect_rate_pct": 2.1
                },
                "2026Q1": {
                  "count": 9.0,
                  "avg_output_mwh": 441.0,
                  "avg_yield_pct": 84.5,
                  "avg_defect_rate_pct": 5.4
                }
              },
              "청주공장": {
                "2025Q2": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2025Q3": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2025Q4": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                },
                "2026Q1": {
                  "count": 12.0,
                  "avg_output_mwh": 525.0,
                  "avg_yield_pct": 93.2,
                  "avg_defect_rate_pct": 1.8
                }
              }
            }
          }
        ],
        "file_inspect_results": [
          {
            "mode": "fallback_grep",
            "hits": [
              {
                "source_doc": "2026_월별_생산라인_실적.csv",
                "loc": "body",
                "line_start": 3,
                "line_end": 7,
                "score": 2.3,
                "matched_terms": [
                  "output",
                  "mwh"
                ],
                "excerpt": "[loc: sheet_1] (Large Table: 120 rows — query via TabularQueryTool)\n| month | plant | line_id | output_mwh | yield_pct | defect_rate_pct |\n| 2025-04 | 울산1공장 | L1 | 510 | 94.0 | 1.5 |\n| 2025-04 | 울산1공장 | L2 | 518 | 94.0 | 1.5 |"
              },
              {
                "source_doc": "202604_배터리원가_분석노트.docx",
                "loc": "section_1",
                "line_start": 5,
                "line_end": 9,
                "score": 1.3,
                "matched_terms": [
                  "생산라인"
                ],
                "excerpt": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.\n[loc: table_1]"
              },
              {
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "line_start": 6,
                "line_end": 10,
                "score": 1.0,
                "matched_terms": [
                  "설비"
                ],
                "excerpt": "북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다."
              }
            ]
          }
        ],
        "data_caveats": [],
        "abstained": false,
        "abstention": {
          "abstained": false,
          "reason": "",
          "unmatched_constraints": [],
          "message": ""
        },
        "checks": {
          "quality_pass": true,
          "abstained": false,
          "abstention_reason": "",
          "primary_coverage_pass": true,
          "fallback_used": true,
          "fallback_gap_tokens": [
            "L1",
            "L2",
            "output_mwh",
            "미등록",
            "Model",
            "XK9",
            "찾아줘"
          ],
          "fidelity_pass": true,
          "required_total": 2,
          "required_confirmed": 2,
          "required_rate": 1.0,
          "anchor_rate": 1.0,
          "phase_pass": true,
          "consistency_pass": true,
          "cell_rate": 1.0,
          "period_errors": 0,
          "hop_count": 3,
          "superseded_filtered": 3,
          "visited_nodes": 45,
          "matched_cluster_count": 2,
          "sub_query_count": 0,
          "active_clause_count": 1,
          "total_latency_ms": 106.49,
          "prompt_tokens": 0,
          "completion_tokens": 0,
          "cost_usd": 0.0,
          "pii_masked_count": 0
        },
        "fidelity_report": {
          "fidelity_pass": true,
          "superseded_leaks": [],
          "unverified_numbers": [],
          "fallback_to_deterministic": false,
          "injection_sanitized_count": 0
        },
        "final_answer": "### 질의 분석 결과: 생산라인 L1·L2의 output_mwh 원문 기록과 미등록 설비 Model-XK9 언급 여부를 찾아줘\n\n#### 1. 확정 정형 지표 및 전기 대비 변화 (A 경로 + Python 결정론적 연산)\n> *※ `supersedes` 판별에 따라 잠정/구버전 데이터 제외: `2026_1Q_경영실적_초안_v1.pptx`(영업이익=370억원, 잠정), `202604_배터리원가_이슈보고서.pdf`(Ulsan Plant 2 Yield=84.5, 잠정), `202604_배터리원가_이슈보고서.pdf`(Lithium Price=14.75, 잠정)*\n\n| 지표 | 비교 기준 | 현재 값 | 변동 폭 | 출처 |\n|---|---|---:|---:|---|\n| 영업이익 | 410.0억원 (2025Q4) | **340.0억원** | **-17.1%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 목표 영업이익률 | 8.0% (2026Q1) | **10.5%** | **+31.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 울산2공장 수율 | 91.2% (2025Q4) | **84.5%** | **-7.3%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 울산2공장 목표 수율 | 84.5% (2026Q1) | **91.0%** | **+7.7%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 당기순이익 | 310.0억원 (2025Q4) | **255.0억원** | **-17.7%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 매출 가이던스 | 4250.0억원 (2026Q1) | **4600.0억원** | **+8.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 연간 CAPEX | 920.0억원 (2026Q1) | **3800.0억원** | **+313.0%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 리튬 단가 | 12.5USD/kg (2025Q4) | **14.75USD/kg** | **+18.0%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 매출액 | 4040.0억원 (2025Q4) | **4250.0억원** | **+5.2%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 영업이익률 | 10.1% (2025Q4) | **8.0%** | **-2.1%p** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n\n#### 1-2. 추가 확정 단건 지표 (A 경로)\n- **북미 완성차 고객사 ApexAuto**: 1.2조원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **유럽 EuroGrid ESS 프로젝트**: 4,500억원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **3분기 초도 물량**: 15% (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **리튬 원재료 매입 단가 상승**: +18.0% (`2026Q1`, confirmed) — 출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2\n- **Lithium Price surge**: +18.0% (`2026Q1`, unknown) — 출처: `202604_배터리원가_이슈보고서.pdf` page_0\n- **북미 EV셀 3세대 예상규모**: 12000 [고객사=ApexAuto, 진행상태=협의지연] (`2026`, unknown) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n- **1분기 리튬 단가**: 12.5USD/kg (`2026Q1`, unknown) — 출처: `202604_배터리원가_분석노트.docx` section_1\n\n#### 1-3. 관련 규정 및 단서 조항\n- **[2026_2Q_경영전략_및_수주전망_회의록]** 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5 / 예외: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. (기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일) *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1/clause_1)*\n\n#### 2. 원인 및 맥락 분석 (B 경로 RAG + A-B 교차 검증)\n- 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. 첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다. 둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다. *(출처: `202604_배터리원가_분석노트.docx` section_1)*\n- 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다. [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. [각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다. *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1)*\n- 네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다. 다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다. *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2)*\n- 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_1)*\n\n#### 3. 대용량 원천 테이블 동적 조회 결과 (`TabularQueryTool`)\n- **2026_월별_생산라인_실적** (`2026_월별_생산라인_실적.csv`, 총 120행 중 120행 조회 | 적용 필터: `{'plant': ['울산1공장', '울산2공장', '청주공장']}`)\n  - **울산1공장**: 2025Q4(avg_output_mwh=518.0, avg_yield_pct=94.0, avg_defect_rate_pct=1.5) → 2026Q1(avg_output_mwh=518.0, avg_yield_pct=94.0, avg_defect_rate_pct=1.5)\n  - **울산2공장**: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n  - **청주공장**: 2025Q4(avg_output_mwh=525.0, avg_yield_pct=93.2, avg_defect_rate_pct=1.8) → 2026Q1(avg_output_mwh=525.0, avg_yield_pct=93.2, avg_defect_rate_pct=1.8)\n- **line_performance** (`2026_생산실적_rdb.sqlite`, 총 120행 중 120행 조회 | 적용 필터: `{'plant': ['울산1공장', '울산2공장', '청주공장']}`)\n  - **울산1공장**: 2025Q4(avg_output_mwh=518.0, avg_yield_pct=94.0, avg_defect_rate_pct=1.5) → 2026Q1(avg_output_mwh=518.0, avg_yield_pct=94.0, avg_defect_rate_pct=1.5)\n  - **울산2공장**: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n  - **청주공장**: 2025Q4(avg_output_mwh=525.0, avg_yield_pct=93.2, avg_defect_rate_pct=1.8) → 2026Q1(avg_output_mwh=525.0, avg_yield_pct=93.2, avg_defect_rate_pct=1.8)\n\n#### 4. 원문 정밀 판독 결과 (`FileInspectTool` · Ontology-Grounded Hybrid)\n- **[fallback_grep] `2026_월별_생산라인_실적.csv`** (`body`, L3-L7): [loc: sheet_1] (Large Table: 120 rows — query via TabularQueryTool) | month | plant | line_id | output_mwh | yield_pct | defect_rate_pct | | 2025-04 | 울산1공장 | L1 | 510 | 94.0 | 1.5 | | 2025-04 | 울산1공장 | L2 | 518 | 94.0 | 1.5 |\n- **[fallback_grep] `202604_배터리원가_분석노트.docx`** (`section_1`, L5-L9): 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. 첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다. 둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다. [loc: table_1]\n- **[fallback_grep] `2026_2Q_경영전략_및_수주전망_회의록.docx`** (`section_1`, L6-L10): 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다. [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. [각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다.",
        "total_latency_ms": 106.49
      },
      "conflict_caveat": {
        "scenario_key": "conflict_caveat",
        "query": "2026년 1분기 매출액 초안 v1(4,180억)과 임시 집계(4,120억) 대비 최종본 차이 확인해줘",
        "query_frame": {
          "raw_query": "2026년 1분기 매출액 초안 v1(4,180억)과 임시 집계(4,120억) 대비 최종본 차이 확인해줘",
          "resolved_query": "2026년 1분기 매출액 초안 v1(4,180억)과 임시 집계(4,120억) 대비 최종본 차이 확인해줘",
          "inherited_from_session": [],
          "intents": [
            "trend_compare",
            "tabular_agg",
            "conflict_audit"
          ],
          "primary_intent": "conflict_audit",
          "target_entities": [],
          "target_metrics": [
            "매출액",
            "1분기"
          ],
          "derived_query_concepts": [
            "탑라인",
            "총매출",
            "revenue",
            "sales",
            "top-line"
          ],
          "time_scopes": [
            "2026Q1"
          ],
          "measure_types": [],
          "agg_op": null,
          "sub_queries": [],
          "strict_constraints": {
            "time_scopes": [
              "2026Q1"
            ]
          },
          "is_simple_fact_lookup": false,
          "parse_mode": "deterministic"
        },
        "query_keywords": [
          "매출액",
          "1분기"
        ],
        "derived_keywords": [
          "탑라인",
          "총매출",
          "revenue",
          "sales",
          "top-line",
          "매출",
          "EV셀",
          "ESS",
          "매출 가이던스",
          "전분기",
          "재무성과",
          "재무제표"
        ],
        "matched_clusters": [
          {
            "cluster_id": "CONCEPT-b86e1935",
            "canonical_label": "매출액",
            "aliases": [
              "매출",
              "총매출",
              "revenue",
              "sales"
            ],
            "member_node_ids": [
              "A-7eb28d27",
              "A-5d7c12a6",
              "A-e1c12456",
              "A-ae09208d",
              "A-b3667550"
            ],
            "member_keys": [
              "매출액",
              "EV셀 매출",
              "ESS 매출"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 18.6389,
              "dense": 0.5569,
              "rrf": 0.0541
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-068653db",
            "canonical_label": "1분기",
            "aliases": [],
            "member_node_ids": [
              "A-INL-899bc834"
            ],
            "member_keys": [
              "1분기 리튬 단가"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 3.3491,
              "dense": 0.3102,
              "rrf": 0.05248
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-2d311bd7",
            "canonical_label": "영업이익",
            "aliases": [
              "영업익",
              "operating profit",
              "op",
              "영업이익률"
            ],
            "member_node_ids": [
              "A-5a6b641c",
              "A-65d07ee7"
            ],
            "member_keys": [
              "영업이익"
            ],
            "scores": {
              "alias": 0.92,
              "bm25": 6.6518,
              "dense": 0.2748,
              "rrf": 0.05216
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-6e15ff0a",
            "canonical_label": "당기순이익",
            "aliases": [
              "순이익",
              "net income"
            ],
            "member_node_ids": [
              "A-5095348a"
            ],
            "member_keys": [
              "당기순이익"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 6.8723,
              "dense": 0.2694,
              "rrf": 0.02998
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-03562987",
            "canonical_label": "리튬 단가",
            "aliases": [
              "lithium price",
              "리튬 가격",
              "원자재 단가",
              "원재료 단가"
            ],
            "member_node_ids": [
              "A-d62b786c",
              "A-dabde938",
              "A-INL-899bc834"
            ],
            "member_keys": [
              "Lithium Price",
              "리튬 단가",
              "1분기 리튬 단가"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 3.303,
              "dense": 0.2862,
              "rrf": 0.02944
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-88f7ae58",
            "canonical_label": "생산",
            "aliases": [],
            "member_node_ids": [
              "A-TBL-1652412c",
              "A-TBL-520642e9"
            ],
            "member_keys": [
              "2026_월별_생산라인_실적",
              "line_performance"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 4.1004,
              "dense": 0.2582,
              "rrf": 0.02926
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          }
        ],
        "accepted_candidates": [
          {
            "stage": "key_match",
            "label": "매출액",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "1분기",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "영업이익",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "당기순이익",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "리튬 단가",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "생산",
            "score": 0.0,
            "breakdown": {}
          }
        ],
        "rejected_candidates": [
          {
            "stage": "key_match",
            "label": "생산라인",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "리튬 원재료 매입 단가 상승",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "목표 영업이익률",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "울산2공장",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "key_match",
            "label": "매출 가이던스",
            "score": 0.0,
            "reason_code": "below_top_k"
          },
          {
            "stage": "graph_traverse",
            "label": "리튬 원재료 매입 단가 상승",
            "score": 0.3327,
            "reason_code": "below_top_k"
          }
        ],
        "sub_query_count": 0,
        "sub_query_branches": [],
        "hops": [
          {
            "hop": 1,
            "steps": [
              {
                "tool": "OntologyExpandTool",
                "purpose": "질의 키워드 파생어 전개 및 온톨로지 네트워크 가중치 탐색",
                "summary": {}
              },
              {
                "tool": "APathFactTool",
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
                "summary": {}
              },
              {
                "tool": "BPathRagTool",
                "purpose": "B 경로 비정형 서술·각주·규정 맥락 초기 탐색",
                "summary": {}
              }
            ]
          },
          {
            "hop": 2,
            "steps": [
              {
                "tool": "BPathRagTool",
                "purpose": "중간 지표 변화 원인(비용·수율·맥락) 심층 RAG 탐색",
                "summary": {}
              },
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 '2026_월별_생산라인_실적' 동적 Read-Only 집계 조회",
                "summary": {}
              },
              {
                "tool": "FileInspectTool",
                "purpose": "미등록 롱테일 질의 대응 — 배제 문서 제외 전체 정규화 원문 폴백 Grep",
                "summary": {}
              }
            ]
          },
          {
            "hop": 3,
            "steps": [
              {
                "tool": "TabularQueryTool",
                "purpose": "대용량 테이블 'line_performance' 동적 Read-Only 집계 조회",
                "summary": {}
              }
            ]
          }
        ],
        "network_trace": {
          "nodes": [
            {
              "node_id": "CONCEPT-b86e1935",
              "kind": "concept",
              "label": "매출액",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출액",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출액"
              }
            },
            {
              "node_id": "CONCEPT-068653db",
              "kind": "concept",
              "label": "1분기",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 1분기",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "1분기"
              }
            },
            {
              "node_id": "CONCEPT-2d311bd7",
              "kind": "concept",
              "label": "영업이익",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익"
              }
            },
            {
              "node_id": "CONCEPT-f25ccc1c",
              "kind": "concept",
              "label": "재무성과",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 재무성과",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "재무성과"
              }
            },
            {
              "node_id": "CONCEPT-128c11ea",
              "kind": "concept",
              "label": "재무제표",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 재무제표",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "재무제표"
              }
            },
            {
              "node_id": "CONCEPT-f1288ec1",
              "kind": "concept",
              "label": "EV셀",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: EV셀",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "EV셀"
              }
            },
            {
              "node_id": "CONCEPT-524f25fe",
              "kind": "concept",
              "label": "ESS",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: ESS",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "ESS"
              }
            },
            {
              "node_id": "CONCEPT-dff11fbf",
              "kind": "concept",
              "label": "매출 가이던스",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출 가이던스",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출 가이던스"
              }
            },
            {
              "node_id": "CONCEPT-01eb321d",
              "kind": "concept",
              "label": "북미 EV셀 3세대",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 북미 EV셀 3세대",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "북미 EV셀 3세대"
              }
            },
            {
              "node_id": "CONCEPT-f01f0916",
              "kind": "concept",
              "label": "유럽 EuroGrid ESS 프로젝트",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 유럽 EuroGrid ESS 프로젝트",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "유럽 EuroGrid ESS 프로젝트"
              }
            },
            {
              "node_id": "CL-6eea12c7",
              "kind": "clause",
              "label": "2026_2Q_경영전략_및_수주전망_회의록",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1/clause_1",
              "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
              "status": "policy_clause",
              "as_of": "",
              "payload": {
                "node_id": "CL-6eea12c7",
                "record_type": "clause",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1/clause_1",
                "section_title": "",
                "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
                "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
                "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
                "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
                "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
                "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
                "tags": [
                  "strategy_note",
                  "docx",
                  "qualitative_clause"
                ],
                "acl_groups": []
              }
            },
            {
              "node_id": "A-TBL-1652412c",
              "kind": "a_table",
              "label": "2026_월별_생산라인_실적",
              "source_doc": "2026_월별_생산라인_실적.csv",
              "loc": "sheet_1",
              "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
              "status": "table_meta",
              "as_of": "2025-04 ~ 2026-03",
              "payload": {
                "node_id": "A-TBL-1652412c",
                "record_type": "table_meta",
                "source_doc": "2026_월별_생산라인_실적.csv",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
                "loc": "sheet_1",
                "table_name": "2026_월별_생산라인_실적",
                "columns": [
                  "month",
                  "plant",
                  "line_id",
                  "output_mwh",
                  "yield_pct",
                  "defect_rate_pct"
                ],
                "period_range": "2025-04 ~ 2026-03",
                "row_count": 120,
                "summary_stats": {
                  "month": {
                    "min": 2025.0,
                    "max": 2026.0,
                    "avg": 2025.25
                  },
                  "output_mwh": {
                    "min": 435.0,
                    "max": 534.0,
                    "avg": 497.7
                  },
                  "yield_pct": {
                    "min": 84.5,
                    "max": 94.0,
                    "avg": 92.34
                  },
                  "defect_rate_pct": {
                    "min": 1.5,
                    "max": 5.4,
                    "avg": 2.05
                  }
                },
                "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
                "tags": [
                  "production_table",
                  "csv"
                ],
                "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
                "entity": "네오볼트",
                "acl_groups": []
              }
            },
            {
              "node_id": "A-TBL-520642e9",
              "kind": "a_table",
              "label": "line_performance",
              "source_doc": "2026_생산실적_rdb.sqlite",
              "loc": "rdb_table:line_performance",
              "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
              "status": "table_meta",
              "as_of": "2025-04 ~ 2025-04",
              "payload": {
                "node_id": "A-TBL-520642e9",
                "record_type": "table_meta",
                "source_doc": "2026_생산실적_rdb.sqlite",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite",
                "loc": "rdb_table:line_performance",
                "table_name": "line_performance",
                "columns": [
                  "month",
                  "plant",
                  "line_id",
                  "output_mwh",
                  "yield_pct",
                  "defect_rate_pct"
                ],
                "period_range": "2025-04 ~ 2025-04",
                "row_count": 120,
                "summary_stats": {
                  "month": {
                    "min": 2025.0,
                    "max": 2025.0,
                    "avg": 2025.0
                  },
                  "output_mwh": {
                    "min": 435.0,
                    "max": 526.0,
                    "avg": 485.8
                  },
                  "yield_pct": {
                    "min": 91.2,
                    "max": 94.0,
                    "avg": 92.88
                  },
                  "defect_rate_pct": {
                    "min": 1.5,
                    "max": 2.1,
                    "avg": 1.74
                  }
                },
                "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
                "tags": [
                  "production_rdb",
                  "sqlite"
                ],
                "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
                "entity": "네오볼트",
                "acl_groups": []
              }
            },
            {
              "node_id": "A-7eb28d27",
              "kind": "a_fact",
              "label": "매출액",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_1/table_1",
              "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
              "status": "confirmed",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-7eb28d27",
                "record_type": "fact",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_1/table_1",
                "key": "매출액",
                "value": "4,250억원",
                "numeric_value": 4250.0,
                "unit": "억원",
                "canonical_numeric_value": 4250.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "4,040억원",
                "prev_numeric_value": 4040.0,
                "prev_as_of": "2025Q4",
                "tags": [
                  "authoritative_report",
                  "pptx"
                ],
                "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
                "acl_groups": [],
                "canonical_key": "매출액",
                "entity_scope": "전사",
                "metric_concept": "매출액",
                "measure_type": "actual",
                "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 2건(2026_1Q_경영실적_초안_v1.pptx, 2026_사업부별_매출집계_임시.xlsx)을 supersedes로 배제 후 확정 채택"
              }
            },
            {
              "node_id": "A-e1c12456",
              "kind": "a_fact",
              "label": "매출액",
              "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
              "loc": "slide_1/table_1",
              "exp": "네오볼트 2026Q1 잠정 매출액: 4,180억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
              "status": "provisional",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-e1c12456",
                "record_type": "fact",
                "source_doc": "2026_1Q_경영실적_초안_v1.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_초안_v1.pptx",
                "loc": "slide_1/table_1",
                "key": "매출액",
                "value": "4,180억원",
                "numeric_value": 4180.0,
                "unit": "억원",
                "canonical_numeric_value": 4180.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "provisional",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "4,040억원",
                "prev_numeric_value": 4040.0,
                "prev_as_of": "2025Q4",
                "tags": [
                  "draft_report",
                  "pptx"
                ],
                "exp": "네오볼트 2026Q1 잠정 매출액: 4,180억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 초안 v1 (마감전 수치) [출처: 2026_1Q_경영실적_초안_v1.pptx slide_1/table_1]",
                "acl_groups": [],
                "canonical_key": "매출액",
                "entity_scope": "전사",
                "metric_concept": "매출액",
                "measure_type": "actual",
                "caveat": "⚠️ [Pitfall] 동일 지표(매출액, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)",
                "superseded_by": "A-7eb28d27"
              }
            },
            {
              "node_id": "A-5d7c12a6",
              "kind": "a_fact",
              "label": "매출액",
              "source_doc": "2026_사업부별_매출집계_임시.xlsx",
              "loc": "sheet_1:매출집계_잠정",
              "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
              "status": "provisional",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-5d7c12a6",
                "record_type": "fact",
                "source_doc": "2026_사업부별_매출집계_임시.xlsx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
                "loc": "sheet_1:매출집계_잠정",
                "key": "매출액",
                "value": "4120",
                "numeric_value": 4120.0,
                "unit": "억원",
                "canonical_numeric_value": 4120.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "provisional",
                "entity": "네오볼트",
                "attributes": {
                  "상태": "잠정"
                },
                "prev_value": null,
                "prev_numeric_value": null,
                "prev_as_of": null,
                "tags": [
                  "provisional_sheet",
                  "xlsx"
                ],
                "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [상태=잠정] [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
                "acl_groups": [],
                "canonical_key": "매출액",
                "entity_scope": "전사",
                "metric_concept": "매출액",
                "measure_type": "actual",
                "caveat": "⚠️ [Pitfall] 동일 지표(매출액, 2026Q1)에 상위 권위 문서(2026_1Q_경영실적_최종본_v3.pptx)가 존재하여 배제됨 (confirmed_over_provisional)",
                "superseded_by": "A-7eb28d27"
              }
            },
            {
              "node_id": "A-INL-309fa47a",
              "kind": "a_fact",
              "label": "유럽 EuroGrid ESS 프로젝트",
              "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
              "loc": "section_1",
              "exp": "네오볼트 2026Q2 확정 유럽 EuroGrid ESS 프로젝트: 4,500억원 — 유럽 EuroGrid ESS 프로젝트: 4,500억원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
              "status": "confirmed",
              "as_of": "2026Q2",
              "payload": {
                "node_id": "A-INL-309fa47a",
                "record_type": "fact",
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "key": "유럽 EuroGrid ESS 프로젝트",
                "value": "4,500억원",
                "numeric_value": 4500.0,
                "unit": "억원",
                "canonical_numeric_value": 4500.0,
                "canonical_unit": "억원",
                "as_of": "2026Q2",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": null,
                "prev_numeric_value": null,
                "prev_as_of": null,
                "tags": [
                  "strategy_note",
                  "docx",
                  "inline_metric"
                ],
                "exp": "네오볼트 2026Q2 확정 유럽 EuroGrid ESS 프로젝트: 4,500억원 — 유럽 EuroGrid ESS 프로젝트: 4,500억원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]",
                "acl_groups": [],
                "canonical_key": "유럽 EuroGrid ESS 프로젝트",
                "entity_scope": "전사",
                "metric_concept": "유럽 EuroGrid ESS 프로젝트",
                "measure_type": "actual"
              }
            },
            {
              "node_id": "A-5a6b641c",
              "kind": "a_fact",
              "label": "영업이익",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_1/table_1",
              "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
              "status": "confirmed",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-5a6b641c",
                "record_type": "fact",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_1/table_1",
                "key": "영업이익",
                "value": "340억원",
                "numeric_value": 340.0,
                "unit": "억원",
                "canonical_numeric_value": 340.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "410억원",
                "prev_numeric_value": 410.0,
                "prev_as_of": "2025Q4",
                "tags": [
                  "authoritative_report",
                  "pptx"
                ],
                "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
                "acl_groups": [],
                "canonical_key": "영업이익",
                "entity_scope": "전사",
                "metric_concept": "영업이익",
                "measure_type": "actual",
                "caveat": "ℹ️ [Verified] 동일 지표 구버전/잠정 문서 1건(2026_1Q_경영실적_초안_v1.pptx)을 supersedes로 배제 후 확정 채택"
              }
            },
            {
              "node_id": "B-dc5a5962",
              "kind": "b_chunk",
              "label": "2026_1Q_경영실적_최종본_v3.pptx slide_2",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_2",
              "exp": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-dc5a5962",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_2",
                "text": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
                "page": 2,
                "linked_a_nodes": [
                  "A-7eb28d27",
                  "A-5a6b641c",
                  "A-5095348a",
                  "A-INL-ccc48f12"
                ],
                "source_tag": "authoritative_report",
                "chunk_kind": "narrative",
                "acl_groups": []
              }
            },
            {
              "node_id": "B-a4384035",
              "kind": "b_chunk",
              "label": "2026_1Q_경영실적_최종본_v3.pptx slide_1",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_1",
              "exp": "네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)",
              "status": "narrative",
              "as_of": "",
              "payload": {
                "chunk_id": "B-a4384035",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_1",
                "text": "네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)",
                "page": 1,
                "linked_a_nodes": [
                  "A-7eb28d27",
                  "A-5a6b641c",
                  "A-5095348a",
                  "A-INL-ccc48f12"
                ],
                "source_tag": "authoritative_report",
                "chunk_kind": "narrative",
                "acl_groups": []
              }
            }
          ],
          "edges": [
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-83c70029",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수익성",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-f1288ec1",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "EV셀"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-524f25fe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "ESS"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "CONCEPT-dff11fbf",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "매출액",
                "child": "매출 가이던스"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-03562987",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "리튬 단가"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "울산2공장 수율"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-2585006c",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "수율"
              }
            },
            {
              "src": "CONCEPT-88f7ae58",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "생산",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-2a5f9a58",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "제조원가"
              }
            },
            {
              "src": "CONCEPT-2585006c",
              "dst": "CONCEPT-e4423bbe",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "수율",
                "child": "생산라인"
              }
            },
            {
              "src": "CONCEPT-dff11fbf",
              "dst": "CONCEPT-36f5857b",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "가이던스",
                "child": "목표 영업이익률"
              }
            }
          ]
        },
        "active_a_facts": [
          {
            "node_id": "A-7eb28d27",
            "key": "매출액",
            "value": "4,250억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-INL-309fa47a",
            "key": "유럽 EuroGrid ESS 프로젝트",
            "value": "4,500억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 유럽 EuroGrid ESS 프로젝트: 4,500억원 — 유럽 EuroGrid ESS 프로젝트: 4,500억원 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1]"
          },
          {
            "node_id": "A-e046d4a1",
            "key": "매출 가이던스",
            "value": "4,600억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 매출 가이던스: 4,600억원 (비교 기준 2026Q1: 4,250억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-5a6b641c",
            "key": "영업이익",
            "value": "340억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-5095348a",
            "key": "당기순이익",
            "value": "255억원",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
          },
          {
            "node_id": "A-INL-ccc48f12",
            "key": "리튬 원재료 매입 단가 상승",
            "value": "+18.0%",
            "as_of": "2026Q1",
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q1 확정 리튬 원재료 매입 단가 상승: +18.0% — 리튬 원재료 매입 단가 상승: +18.0% [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
          },
          {
            "node_id": "A-057e5f16",
            "key": "목표 영업이익률",
            "value": "10.5%",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 목표 영업이익률: 10.5% (비교 기준 2026Q1: 8.0%) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-11c6929f",
            "key": "연간 CAPEX",
            "value": "3,800억원",
            "as_of": "2026Q2",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "status": "confirmed",
            "exp": "네오볼트 2026Q2 확정 연간 CAPEX: 3,800억원 (비교 기준 2026Q1: 920억원) — 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx table_1]"
          },
          {
            "node_id": "A-INL-899bc834",
            "key": "1분기 리튬 단가",
            "value": "12.5USD/kg",
            "as_of": "2026Q1",
            "source_doc": "202604_배터리원가_분석노트.docx",
            "status": "unknown",
            "exp": "네오볼트 2026Q1 일반 1분기 리튬 단가: 12.5USD/kg — 1분기 리튬 단가: 12.5USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]"
          },
          {
            "node_id": "A-8b2cd2f8",
            "key": "유럽 ESS 그리드 예상규모",
            "value": "4500",
            "as_of": "2026",
            "source_doc": "2026_글로벌_수주파이프라인_트래커.xlsx",
            "status": "confirmed",
            "exp": "네오볼트 2026 확정 유럽 ESS 그리드 예상규모: 4500억원 [고객사=EuroGrid, 진행상태=확정] [출처: 2026_글로벌_수주파이프라인_트래커.xlsx sheet_1:수주파이프라인]"
          }
        ],
        "active_clauses": [
          {
            "node_id": "CL-6eea12c7",
            "record_type": "clause",
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "section_1/clause_1",
            "section_title": "",
            "clause_title": "2026_2Q_경영전략_및_수주전망_회의록",
            "subject_entity": "2026_2Q_경영전략_및_수주전망_회의록",
            "obligation_text": "네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5",
            "exception_text": "[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.",
            "deadline_or_threshold": "2분, 6월 15일, 3분, 4분, 5월 10일",
            "exp": "규정/조항 [2026_2Q_경영전략_및_수주전망_회의록] | 내용: 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안 | 예외/단서: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 | 기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일 [출처: 2026_2Q_경영전략_및_수주전망_회의록.docx section_1/clause_1]",
            "tags": [
              "strategy_note",
              "docx",
              "qualitative_clause"
            ],
            "acl_groups": []
          }
        ],
        "superseded_facts": [
          {
            "node_id": "A-e1c12456",
            "key": "매출액",
            "value": "4,180억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          },
          {
            "node_id": "A-5d7c12a6",
            "key": "매출액",
            "value": "4120",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-ae09208d",
            "key": "EV셀 매출",
            "value": "2720",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-b3667550",
            "key": "ESS 매출",
            "value": "1400",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx"
          },
          {
            "node_id": "A-65d07ee7",
            "key": "영업이익",
            "value": "370억원",
            "source_doc": "2026_1Q_경영실적_초안_v1.pptx"
          }
        ],
        "derived_metrics": [
          {
            "key": "매출액",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 4250.0,
            "previous": 4040.0,
            "unit": "억원",
            "qoq_pct": 5.2,
            "qoq_delta": 210.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "매출 가이던스",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 4600.0,
            "previous": 4250.0,
            "unit": "억원",
            "qoq_pct": 8.2,
            "qoq_delta": 350.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "영업이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 340.0,
            "previous": 410.0,
            "unit": "억원",
            "qoq_pct": -17.1,
            "qoq_delta": -70.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "당기순이익",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 255.0,
            "previous": 310.0,
            "unit": "억원",
            "qoq_pct": -17.7,
            "qoq_delta": -55.0,
            "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
            "loc": "slide_1/table_1",
            "status": "confirmed"
          },
          {
            "key": "목표 영업이익률",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 10.5,
            "previous": 8.0,
            "unit": "%",
            "qoq_pct": 31.2,
            "qoq_delta": 2.5,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "연간 CAPEX",
            "as_of": "2026Q2",
            "prev_as_of": "2026Q1",
            "current": 3800.0,
            "previous": 920.0,
            "unit": "억원",
            "qoq_pct": 313.0,
            "qoq_delta": 2880.0,
            "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "리튬 단가",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 14.75,
            "previous": 12.5,
            "unit": "USD/kg",
            "qoq_pct": 18.0,
            "qoq_delta": 2.25,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          },
          {
            "key": "울산2공장 수율",
            "as_of": "2026Q1",
            "prev_as_of": "2025Q4",
            "current": 84.5,
            "previous": 91.2,
            "unit": "%",
            "qoq_pct": -7.3,
            "qoq_delta": -6.7,
            "source_doc": "202604_배터리원가_분석노트.docx",
            "loc": "table_1",
            "status": "confirmed"
          }
        ],
        "tabular_results": [
          {
            "node_id": "A-TBL-1652412c",
            "table_name": "2026_월별_생산라인_실적",
            "source_doc": "2026_월별_생산라인_실적.csv",
            "query_ref": "csv:///tmp/tmp8h9j9493/neovolt_fixtures/2026_월별_생산라인_실적.csv",
            "applied_filter": {
              "plant": "울산2공장"
            },
            "agg_op": "mean",
            "matched_rows": 36,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q3": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q4": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2026Q1": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 84.5,
                "avg_defect_rate_pct": 5.4
              }
            },
            "breakdown_by_filter": null
          },
          {
            "node_id": "A-TBL-520642e9",
            "table_name": "line_performance",
            "source_doc": "2026_생산실적_rdb.sqlite",
            "query_ref": "sqlite:///tmp/tmp8h9j9493/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
            "applied_filter": {
              "plant": "울산2공장"
            },
            "agg_op": "mean",
            "matched_rows": 36,
            "total_rows": 120,
            "groups": {
              "2025Q2": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q3": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2025Q4": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 91.2,
                "avg_defect_rate_pct": 2.1
              },
              "2026Q1": {
                "count": 9.0,
                "avg_output_mwh": 441.0,
                "avg_yield_pct": 84.5,
                "avg_defect_rate_pct": 5.4
              }
            },
            "breakdown_by_filter": null
          }
        ],
        "file_inspect_results": [
          {
            "mode": "fallback_grep",
            "hits": [
              {
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_2",
                "line_start": 13,
                "line_end": 16,
                "score": 4.3,
                "matched_terms": [
                  "2026년",
                  "1분기",
                  "매출액",
                  "대비"
                ],
                "excerpt": "[loc: slide_2]\n네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다."
              },
              {
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_1",
                "line_start": 10,
                "line_end": 14,
                "score": 3.3,
                "matched_terms": [
                  "2026년",
                  "1분기",
                  "집계"
                ],
                "excerpt": "[loc: slide_1]\n네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)\n[loc: slide_2]"
              },
              {
                "source_doc": "202604_배터리원가_분석노트.docx",
                "loc": "section_1",
                "line_start": 3,
                "line_end": 7,
                "score": 2.3,
                "matched_terms": [
                  "2026년",
                  "1분기"
                ],
                "excerpt": "[loc: section_1]\n네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다."
              }
            ]
          }
        ],
        "data_caveats": [
          {
            "node_id": "harness_caveat_1",
            "source_doc": "2026_사업부별_매출집계_임시.xlsx",
            "severity": "pitfall",
            "caveat": "임시 엑셀(2026_사업부별_매출집계_임시.xlsx)은 확정 전 세목 롤업이므로 전사 매출액(4,250억) 기준으로만 인용합니다.",
            "origin": "harness_caveat_memory"
          }
        ],
        "abstained": false,
        "abstention": {
          "abstained": false,
          "reason": "",
          "unmatched_constraints": [],
          "message": ""
        },
        "checks": {
          "quality_pass": true,
          "abstained": false,
          "abstention_reason": "",
          "primary_coverage_pass": true,
          "fallback_used": true,
          "fallback_gap_tokens": [
            "v1",
            "180억",
            "120억",
            "확인해줘"
          ],
          "fidelity_pass": true,
          "required_total": 2,
          "required_confirmed": 2,
          "required_rate": 1.0,
          "anchor_rate": 1.0,
          "phase_pass": true,
          "consistency_pass": true,
          "cell_rate": 1.0,
          "period_errors": 0,
          "hop_count": 3,
          "superseded_filtered": 5,
          "visited_nodes": 45,
          "matched_cluster_count": 8,
          "sub_query_count": 0,
          "active_clause_count": 1,
          "total_latency_ms": 108.78,
          "prompt_tokens": 0,
          "completion_tokens": 0,
          "cost_usd": 0.0,
          "pii_masked_count": 0
        },
        "fidelity_report": {
          "fidelity_pass": true,
          "superseded_leaks": [],
          "unverified_numbers": [],
          "fallback_to_deterministic": false,
          "injection_sanitized_count": 0
        },
        "final_answer": "### 질의 분석 결과: 2026년 1분기 매출액 초안 v1(4,180억)과 임시 집계(4,120억) 대비 최종본 차이 확인해줘\n\n#### 1. 확정 정형 지표 및 전기 대비 변화 (A 경로 + Python 결정론적 연산)\n> *※ `supersedes` 판별에 따라 잠정/구버전 데이터 제외: `2026_1Q_경영실적_초안_v1.pptx`(매출액=4,180억원, 잠정), `2026_사업부별_매출집계_임시.xlsx`(매출액=4120, 잠정), `2026_사업부별_매출집계_임시.xlsx`(EV셀 매출=2720, 잠정)*\n\n| 지표 | 비교 기준 | 현재 값 | 변동 폭 | 출처 |\n|---|---|---:|---:|---|\n| 매출액 | 4040.0억원 (2025Q4) | **4250.0억원** | **+5.2%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 매출 가이던스 | 4250.0억원 (2026Q1) | **4600.0억원** | **+8.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 영업이익 | 410.0억원 (2025Q4) | **340.0억원** | **-17.1%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 당기순이익 | 310.0억원 (2025Q4) | **255.0억원** | **-17.7%** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n| 목표 영업이익률 | 8.0% (2026Q1) | **10.5%** | **+31.2%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 연간 CAPEX | 920.0억원 (2026Q1) | **3800.0억원** | **+313.0%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 리튬 단가 | 12.5USD/kg (2025Q4) | **14.75USD/kg** | **+18.0%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 울산2공장 수율 | 91.2% (2025Q4) | **84.5%** | **-7.3%** | `202604_배터리원가_분석노트.docx` table_1 |\n| 울산2공장 목표 수율 | 84.5% (2026Q1) | **91.0%** | **+7.7%** | `2026_2Q_경영전략_및_수주전망_회의록.docx` table_1 |\n| 영업이익률 | 10.1% (2025Q4) | **8.0%** | **-2.1%p** | `2026_1Q_경영실적_최종본_v3.pptx` slide_1/table_1 |\n\n#### 1-2. 추가 확정 단건 지표 (A 경로)\n- **1분기 리튬 단가**: 12.5USD/kg (`2026Q1`, unknown) — 출처: `202604_배터리원가_분석노트.docx` section_1\n- **유럽 EuroGrid ESS 프로젝트**: 4,500억원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **리튬 원재료 매입 단가 상승**: +18.0% (`2026Q1`, confirmed) — 출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2\n- **유럽 ESS 그리드 예상규모**: 4500 [고객사=EuroGrid, 진행상태=확정] (`2026`, confirmed) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n- **북미 완성차 고객사 ApexAuto**: 1.2조원 (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **3분기 초도 물량**: 15% (`2026Q2`, confirmed) — 출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1\n- **북미 EV셀 3세대 예상규모**: 12000 [고객사=ApexAuto, 진행상태=협의지연] (`2026`, unknown) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n- **국내 ESS 2차 예상규모**: 2800 [고객사=K-Energy, 진행상태=검토중] (`2026`, unknown) — 출처: `2026_글로벌_수주파이프라인_트래커.xlsx` sheet_1:수주파이프라인\n\n#### 1-3. 관련 규정 및 단서 조항\n- **[2026_2Q_경영전략_및_수주전망_회의록]** 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록.\n북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다.\n울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,5 / 예외: [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. (기한/기준: 2분, 6월 15일, 3분, 4분, 5월 10일) *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1/clause_1)*\n\n#### 2. 원인 및 맥락 분석 (B 경로 RAG + A-B 교차 검증)\n- 네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다. 다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다. *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_2)*\n- 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) *(출처: `2026_1Q_경영실적_최종본_v3.pptx` slide_1)*\n- 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. 첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다. 둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다. *(출처: `202604_배터리원가_분석노트.docx` section_1)*\n- 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다. 유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다. [각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다. [각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다. *(출처: `2026_2Q_경영전략_및_수주전망_회의록.docx` section_1)*\n\n#### 3. 대용량 원천 테이블 동적 조회 결과 (`TabularQueryTool`)\n- **2026_월별_생산라인_실적** (`2026_월별_생산라인_실적.csv`, 총 120행 중 36행 조회 | 적용 필터: `{'plant': '울산2공장'}`)\n  - 기간별 집계: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n- **line_performance** (`2026_생산실적_rdb.sqlite`, 총 120행 중 36행 조회 | 적용 필터: `{'plant': '울산2공장'}`)\n  - 기간별 집계: 2025Q4(avg_output_mwh=441.0, avg_yield_pct=91.2, avg_defect_rate_pct=2.1) → 2026Q1(avg_output_mwh=441.0, avg_yield_pct=84.5, avg_defect_rate_pct=5.4)\n\n#### 4. 원문 정밀 판독 결과 (`FileInspectTool` · Ontology-Grounded Hybrid)\n- **[fallback_grep] `2026_1Q_경영실적_최종본_v3.pptx`** (`slide_2`, L13-L16): [loc: slide_2] 네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다. 다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.\n- **[fallback_grep] `2026_1Q_경영실적_최종본_v3.pptx`** (`slide_1`, L10-L14): [loc: slide_1] 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [loc: slide_2]\n- **[fallback_grep] `202604_배터리원가_분석노트.docx`** (`section_1`, L3-L7): [loc: section_1] 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. 첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다. 둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.\n- **[fallback_grep] `2026_2Q_경영전략_및_수주전망_회의록.docx`** (`section_1`, L3-L7): [loc: section_1] 네오볼트 2026년 2분기 경영전략 및 수주 리스크 점검 회의록. 북미 완성차 고객사 ApexAuto 향 1.2조원 규모 EV셀 3세대 수주 계약은 현지 인증 일정 지연으로 2분기 후반으로 이연될 리스크가 존재한다. 울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n\n#### 5. 하네스 데이터 주의사항 (Caveat Memory)\n- **[pitfall]** 임시 엑셀(2026_사업부별_매출집계_임시.xlsx)은 확정 전 세목 롤업이므로 전사 매출액(4,250억) 기준으로만 인용합니다. (`2026_사업부별_매출집계_임시.xlsx`)",
        "total_latency_ms": 108.78
      },
      "adversarial_abstain": {
        "scenario_key": "adversarial_abstain",
        "query": "2031년 4분기 당기순이익은?",
        "query_frame": {
          "raw_query": "2031년 4분기 당기순이익은?",
          "resolved_query": "2031년 4분기 당기순이익은?",
          "inherited_from_session": [],
          "intents": [
            "fact_lookup"
          ],
          "primary_intent": "fact_lookup",
          "target_entities": [],
          "target_metrics": [
            "당기순이익"
          ],
          "derived_query_concepts": [
            "바텀라인",
            "net income",
            "net profit"
          ],
          "time_scopes": [
            "2031Q4"
          ],
          "measure_types": [
            "actual"
          ],
          "agg_op": null,
          "sub_queries": [],
          "strict_constraints": {
            "time_scopes": [
              "2031Q4"
            ]
          },
          "is_simple_fact_lookup": true,
          "parse_mode": "deterministic"
        },
        "query_keywords": [
          "당기순이익"
        ],
        "derived_keywords": [
          "바텀라인",
          "net income",
          "net profit"
        ],
        "matched_clusters": [
          {
            "cluster_id": "CONCEPT-6e15ff0a",
            "canonical_label": "당기순이익",
            "aliases": [
              "순이익",
              "net income"
            ],
            "member_node_ids": [
              "A-5095348a"
            ],
            "member_keys": [
              "당기순이익"
            ],
            "scores": {
              "alias": 1.0,
              "bm25": 10.8213,
              "dense": 0.4497,
              "rrf": 0.0541
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          },
          {
            "cluster_id": "CONCEPT-2d311bd7",
            "canonical_label": "영업이익",
            "aliases": [
              "영업익",
              "operating profit",
              "op",
              "영업이익률"
            ],
            "member_node_ids": [
              "A-5a6b641c",
              "A-65d07ee7"
            ],
            "member_keys": [
              "영업이익"
            ],
            "scores": {
              "alias": 0.0,
              "bm25": 2.7877,
              "dense": 0.0,
              "rrf": 0.01613
            },
            "status": "accepted",
            "reason_code": "rrf_top_k"
          }
        ],
        "accepted_candidates": [
          {
            "stage": "key_match",
            "label": "당기순이익",
            "score": 0.0,
            "breakdown": {}
          },
          {
            "stage": "key_match",
            "label": "영업이익",
            "score": 0.0,
            "breakdown": {}
          }
        ],
        "rejected_candidates": [],
        "sub_query_count": 0,
        "sub_query_branches": [],
        "hops": [
          {
            "hop": 1,
            "steps": [
              {
                "tool": "OntologyExpandTool",
                "purpose": "단건 정밀 조회 — 1-Hop RRF 키 군집 매칭",
                "summary": {}
              },
              {
                "tool": "APathFactTool",
                "purpose": "A 경로 정형 팩트 수집 및 확정/잠정(supersedes) 필터링",
                "summary": {}
              }
            ]
          },
          {
            "hop": 2,
            "steps": [
              {
                "tool": "FileInspectTool",
                "purpose": "미등록 롱테일 질의 대응 — 배제 문서 제외 전체 정규화 원문 폴백 Grep",
                "summary": {}
              }
            ]
          }
        ],
        "network_trace": {
          "nodes": [
            {
              "node_id": "CONCEPT-6e15ff0a",
              "kind": "concept",
              "label": "당기순이익",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 당기순이익",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "당기순이익"
              }
            },
            {
              "node_id": "A-5095348a",
              "kind": "a_fact",
              "label": "당기순이익",
              "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
              "loc": "slide_1/table_1",
              "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
              "status": "confirmed",
              "as_of": "2026Q1",
              "payload": {
                "node_id": "A-5095348a",
                "record_type": "fact",
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "source_path": "/tmp/tmp8h9j9493/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_1/table_1",
                "key": "당기순이익",
                "value": "255억원",
                "numeric_value": 255.0,
                "unit": "억원",
                "canonical_numeric_value": 255.0,
                "canonical_unit": "억원",
                "as_of": "2026Q1",
                "status": "confirmed",
                "entity": "네오볼트",
                "attributes": {},
                "prev_value": "310억원",
                "prev_numeric_value": 310.0,
                "prev_as_of": "2025Q4",
                "tags": [
                  "authoritative_report",
                  "pptx"
                ],
                "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
                "acl_groups": [],
                "canonical_key": "당기순이익",
                "entity_scope": "전사",
                "metric_concept": "당기순이익",
                "measure_type": "actual"
              }
            },
            {
              "node_id": "CONCEPT-f25ccc1c",
              "kind": "concept",
              "label": "재무성과",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 재무성과",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "재무성과"
              }
            },
            {
              "node_id": "CONCEPT-128c11ea",
              "kind": "concept",
              "label": "재무제표",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 재무제표",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "재무제표"
              }
            },
            {
              "node_id": "CONCEPT-c62afef8",
              "kind": "concept",
              "label": "영업이익률",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익률",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익률"
              }
            },
            {
              "node_id": "CONCEPT-2d311bd7",
              "kind": "concept",
              "label": "영업이익",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 영업이익",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "영업이익"
              }
            },
            {
              "node_id": "CONCEPT-b86e1935",
              "kind": "concept",
              "label": "매출액",
              "source_doc": "",
              "loc": "",
              "exp": "도메인 개념 노드: 매출액",
              "status": "concept",
              "as_of": "",
              "payload": {
                "canonical": "매출액"
              }
            }
          ],
          "edges": [
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-f25ccc1c",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무성과",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-128c11ea",
              "dst": "CONCEPT-6e15ff0a",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "재무제표",
                "child": "당기순이익"
              }
            },
            {
              "src": "CONCEPT-2d311bd7",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "영업이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-2d311bd7",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-c62afef8",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "영업이익률"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "CONCEPT-b86e1935",
              "relation": "derived_from",
              "weight": 0.85,
              "origin": "playbook",
              "metadata": {
                "parent": "당기순이익",
                "child": "매출액"
              }
            },
            {
              "src": "CONCEPT-6e15ff0a",
              "dst": "A-5095348a",
              "relation": "has_metric",
              "weight": 1.0,
              "origin": "exp",
              "metadata": {
                "as_of": "2026Q1",
                "status": "confirmed",
                "measure_type": "actual"
              }
            },
            {
              "src": "CONCEPT-b86e1935",
              "dst": "A-5095348a",
              "relation": "golden_hint",
              "weight": 0.75,
              "origin": "golden_set",
              "metadata": {
                "golden_id": "g1",
                "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
              }
            }
          ]
        },
        "active_a_facts": [],
        "active_clauses": [],
        "superseded_facts": [],
        "derived_metrics": [],
        "tabular_results": [],
        "file_inspect_results": [
          {
            "mode": "fallback_grep",
            "hits": [
              {
                "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
                "loc": "slide_1/table_1",
                "line_start": 7,
                "line_end": 11,
                "score": 1.3,
                "matched_terms": [
                  "당기순이익"
                ],
                "excerpt": "| 매출액 | 4,040억원 | 4,250억원 | 확정 |\n| 영업이익 | 410억원 | 340억원 | 확정 |\n| 당기순이익 | 310억원 | 255억원 | 확정 |\n[loc: slide_1]"
              },
              {
                "source_doc": "2026_2Q_경영전략_및_수주전망_회의록.docx",
                "loc": "section_1",
                "line_start": 7,
                "line_end": 11,
                "score": 1.0,
                "matched_terms": [
                  "4분기"
                ],
                "excerpt": "울산2공장 신규 라인은 5월 중 안정화를 완료해 2분기 목표 수율 91.0% 정상화를 달성하고, 리튬 장기 공급계약(LTA) 체결을 통해 원가 변동성을 헤지할 계획이다.\n유럽 EuroGrid ESS 프로젝트(4,500억원)는 최종 확정되었으며 연간 설비투자(CAPEX)는 3,800억원 규모로 집행한다.\n[각주 1 - 계약 단서조항] ApexAuto 3세대 EV셀 계약에는 UL9540A 열폭주 인증이 2026년 6월 15일까지 지연될 경우 3분기 초도 물량의 15%가 4분기로 자동 이연되는 페널티 면제 단서조항이 포함되어 있다.\n[각주 2 - 설비 납기] 울산2공장 5월 수율 안정화는 일본 장비사 코마츠테크(KomatsuTech)의 코팅 노즐 모듈 교체(5월 10일 납품 확정) 완료를 전제로 한다."
              }
            ]
          }
        ],
        "data_caveats": [],
        "abstained": true,
        "abstention": {
          "abstained": true,
          "reason": "unmatched_time_scope",
          "unmatched_constraints": [
            "time_scope:2031Q4"
          ],
          "message": "요청하신 시점(2031Q4)에 해당하는 검증된 근거 데이터를 보유 문서에서 찾을 수 없어 무관한 기간 수치는 제시하지 않았습니다."
        },
        "checks": {
          "quality_pass": false,
          "abstained": true,
          "abstention_reason": "unmatched_time_scope",
          "primary_coverage_pass": false,
          "fallback_used": true,
          "fallback_gap_tokens": [
            "2031년",
            "4분기",
            "당기순이익"
          ],
          "fidelity_pass": true,
          "required_total": 1,
          "required_confirmed": 0,
          "required_rate": 0.0,
          "anchor_rate": 0.0,
          "phase_pass": false,
          "consistency_pass": true,
          "cell_rate": 0.0,
          "period_errors": 0,
          "hop_count": 2,
          "superseded_filtered": 0,
          "visited_nodes": 7,
          "matched_cluster_count": 2,
          "prompt_tokens": 0,
          "completion_tokens": 0,
          "cost_usd": 0.0,
          "pii_masked_count": 0
        },
        "fidelity_report": {
          "fidelity_pass": true,
          "superseded_leaks": [],
          "unverified_numbers": []
        },
        "final_answer": "### 질의 분석 결과: 2031년 4분기 당기순이익은?\n\n> **답변 보류 (`no_matching_evidence`)**: 요청하신 시점(2031Q4)에 해당하는 검증된 근거 데이터를 보유 문서에서 찾을 수 없어 무관한 기간 수치는 제시하지 않았습니다.\n\n- **사유 코드**: `unmatched_time_scope`\n- **미일치 제약**: `time_scope:2031Q4`",
        "total_latency_ms": 29.82
      }
    },
    "security_and_citation": {
      "source_doc": "exec_board_memo.md",
      "acl_groups": [
        "finance_exec"
      ],
      "raw_preview": "# 이사회 비공개 운영 메모 (Executive Restricted)\n\n- 안건: 2026년 2분기 북미 거점 투자 심의 및 보안 점검\n- 담당 임원 연락처: 010-2345-6789 / 이메일: cfo@example.com\n- 법인카드 정산 확인 번호: 4532-1111-2222-3333\n- 식별 참고 번호(가상 합성 데이터): 900101-1234567\n- 심의 요약: 북미 인증 절차 지연 가능성을 반영해 분할 집행 조건을 유지하고, 월간 보안 감사 보고서를 이사회 직속으로 상정한다.\n",
      "masked_preview": "# 이사회 비공개 운영 메모 (Executive Restricted)\n\n- 안건: 2026년 2분기 북미 거점 투자 심의 및 보안 점검\n- 담당 임원 연락처: [REDACTED_PHONE] / 이메일: [REDACTED_EMAIL]\n- 법인카드 정산 확인 번호: [REDACTED_CARD]\n- 식별 참고 번호(가상 합성 데이터): [REDACTED_RRN]\n- 심의 요약: 북미 인증 절차 지연 가능성을 반영해 분할 집행 조건을 유지하고, 월간 보안 감사 보고서를 이사회 직속으로 상정한다.\n",
      "pii_detected_types": [
        "card",
        "email",
        "kr_rrn",
        "phone"
      ],
      "pii_masked_count": 4,
      "auth_checks": [
        {
          "caller": "Authorization: Bearer group:finance_exec",
          "groups": [
            "finance_exec"
          ],
          "allowed": true,
          "http_status": 200
        },
        {
          "caller": "Authorization: Bearer group:guest",
          "groups": [
            "guest"
          ],
          "allowed": false,
          "http_status": 403
        }
      ],
      "source_lines_sample": [
        {
          "line_no": 1,
          "text": "# 이사회 비공개 운영 메모 (Executive Restricted)"
        },
        {
          "line_no": 2,
          "text": ""
        },
        {
          "line_no": 3,
          "text": "- 안건: 2026년 2분기 북미 거점 투자 심의 및 보안 점검"
        },
        {
          "line_no": 4,
          "text": "- 담당 임원 연락처: [REDACTED_PHONE] / 이메일: [REDACTED_EMAIL]"
        },
        {
          "line_no": 5,
          "text": "- 법인카드 정산 확인 번호: [REDACTED_CARD]"
        },
        {
          "line_no": 6,
          "text": "- 식별 참고 번호(가상 합성 데이터): [REDACTED_RRN]"
        }
      ],
      "cost_example": {
        "model": "gpt-4o-mini",
        "prompt_tokens": 1840,
        "completion_tokens": 420,
        "estimated_usd": 0.0088
      }
    },
    "harness_hitl_demo": {
      "trace_id": "tr_7eb1a8b8a4a2",
      "base_version": "H0",
      "candidate_version": "H1",
      "active_version_after_approval": "H1",
      "root_cause": {
        "trace_id": "tr_7eb1a8b8a4a2",
        "root_cause_layer": "key_matcher",
        "failure_code": "alias_or_cluster_miss",
        "suggested_harness_section": "alias_clusters",
        "gap_tokens": [
          "미등록용어"
        ],
        "missing_values": [],
        "evidence_summary": "KeyMatcher accepted=0, rejected=0; signals=['fallback_grep_triggered']."
      },
      "proposal": {
        "patch": {
          "planner_policy": {
            "multihop_top_k_nodes": 55
          }
        },
        "patch_signature": "b08c38ef80106850",
        "target_section": "alias_clusters",
        "change_count": 1,
        "within_blast_radius": true,
        "pollution_violations": [],
        "duplicate_of_rejected": false
      },
      "replay_diff": {
        "before_summary": {
          "numeric_exactness": 0.5,
          "primary_hit_rate": 1.0,
          "superseded_contamination_rate": 0.0,
          "forbidden_leak_rate": 0.0,
          "abstention_f1": 1.0
        },
        "after_summary": {
          "numeric_exactness": 1.0,
          "primary_hit_rate": 1.0,
          "superseded_contamination_rate": 0.0,
          "forbidden_leak_rate": 0.0,
          "abstention_f1": 1.0
        },
        "deltas": {
          "numeric_exactness": 0.5,
          "primary_hit_rate": 0.0,
          "superseded_contamination_rate": 0.0,
          "forbidden_leak_rate": 0.0,
          "abstention_f1": 0.0
        },
        "target_improvement": 0.5,
        "reingested": true,
        "l1_diff": {
          "before_nodes": 75,
          "after_nodes": 75,
          "before_edges": 323,
          "after_edges": 323,
          "after_gate_pass": true
        }
      },
      "attempts": [
        {
          "candidate_version": "H1",
          "patch_signature": "b08c38ef80106850",
          "target_section": "alias_clusters",
          "decision": "pending_approval",
          "promoted": false,
          "reingested": true,
          "lesson_id": "les_2f056521e167",
          "proposal_id": "prop_e7ba195dcdad"
        }
      ],
      "initial_decision": "pending_approval",
      "governance_transition": {
        "proposal_id": "prop_e7ba195dcdad",
        "before_status": "pending",
        "after_status": "approved",
        "reviewer": "lead_se",
        "note": "Verified zero held-out regression & L1 gate pass"
      },
      "pinned_edge": {
        "edge_key": "neovolt:A-v3-revenue:part_of:A-partof-ev",
        "agent_id": "neovolt",
        "src": "A-v3-revenue",
        "dst": "A-partof-ev",
        "relation": "part_of",
        "metadata": {
          "reason": "Executive verified hierarchy"
        },
        "pinned_by": "lead_se"
      },
      "lesson_summary": {
        "lesson_id": "les_2f056521e167",
        "decision": "pending_approval",
        "lesson_text": "[pending_approval] H0->H1 layer=key_matcher code=alias_or_cluster_miss target_gain=0.5 held_out_reg=0 reingested=True"
      }
    },
    "graph_collapse_audit": {
      "healthy_neovolt": {
        "total_nodes": 75,
        "total_edges": 323,
        "source_numeric_recall": 0.9565,
        "vector_self_retrieval_recall": 1.0,
        "graph_collapse": false,
        "gate_pass": true
      },
      "collapsed_simulation": {
        "total_nodes": 0,
        "total_edges": 0,
        "source_numeric_recall": 0.0,
        "vector_self_retrieval_recall": null,
        "graph_collapse": true,
        "gate_pass": false,
        "warnings": [
          "graph_collapse detected: substantive corpus (352 chars) produced 0 nodes and 0 edges"
        ]
      }
    }
  },
  "batch_summary": {
    "raw_files_count": 9,
    "a_facts_count": 25,
    "a_tables_count": 2,
    "b_chunks_count": 7,
    "clauses_count": 1,
    "nodes_count": 75,
    "edges_count": 323,
    "supersedes_count": 5,
    "part_of_count": 8,
    "rejected_candidates_count": 13,
    "tabular_rows_count": 120,
    "normalized_docs_count": 9,
    "caveats_count": 11,
    "tools_registered": 6
  }
};
