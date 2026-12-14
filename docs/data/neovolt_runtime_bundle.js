window.ATON_RUNTIME_BUNDLE = {
  "agent_id": "neovolt",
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
      "원가": [
        "리튬 단가",
        "제조원가",
        "울산2공장 수율",
        "불량률"
      ],
      "생산": [
        "울산2공장 수율",
        "수율",
        "불량률",
        "생산라인"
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
      }
    ]
  },
  "tool_registry": [
    {
      "tool_id": "OntologyExpandTool",
      "trigger": "2차 온톨로지 빌드 완료 시 기본 등록",
      "role": "질의 핵심 키워드 추출 → 파생어 전개 및 N-hop 온톨로지 그래프 탐색"
    },
    {
      "tool_id": "APathFactTool",
      "trigger": "A 경로 JSON(key:value+exp) 적재 시 등록",
      "role": "정형 팩트 조회 및 `supersedes` 기반 확정본 우선·잠정치 배제"
    },
    {
      "tool_id": "BPathRagTool",
      "trigger": "B 경로 IndexDB 색인 시 등록",
      "role": "BM25 + 벡터 하이브리드 검색으로 원인·배경 서술 청크 수집"
    },
    {
      "tool_id": "TabularQueryTool",
      "trigger": "50행 초과 대용량 테이블(`table_meta`) 감지 시 등록",
      "role": "CSV / SQLite RDB 대상 Read-Only 실시간 조건 필터링 및 분기/기간 집계"
    },
    {
      "tool_id": "CrossCheckTool",
      "trigger": "파이프라인 검증 규칙 로드 시 활성화",
      "role": "B 경로 서술 ↔ A 경로 확정 수치 대조 검증 및 `derive.OPS` 무LLM 연산"
    }
  ],
  "a_facts": [
    {
      "node_id": "A-7eb28d27",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_1/table_1",
      "key": "매출액",
      "value": "4,250억원",
      "numeric_value": 4250.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": "4,040억원",
      "prev_numeric_value": 4040.0,
      "prev_as_of": "2025Q4",
      "tags": [
        "authoritative_report",
        "pptx"
      ],
      "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
    },
    {
      "node_id": "A-5a6b641c",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_1/table_1",
      "key": "영업이익",
      "value": "340억원",
      "numeric_value": 340.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": "410억원",
      "prev_numeric_value": 410.0,
      "prev_as_of": "2025Q4",
      "tags": [
        "authoritative_report",
        "pptx"
      ],
      "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
    },
    {
      "node_id": "A-5095348a",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_1/table_1",
      "key": "당기순이익",
      "value": "255억원",
      "numeric_value": 255.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": "310억원",
      "prev_numeric_value": 310.0,
      "prev_as_of": "2025Q4",
      "tags": [
        "authoritative_report",
        "pptx"
      ],
      "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]"
    },
    {
      "node_id": "A-INL-d64b9fc3",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "key": "EV셀 출하량 확대로 전사 매출액",
      "value": "4,250억원",
      "numeric_value": 4250.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "authoritative_report",
        "pptx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 확정 EV셀 출하량 확대로 전사 매출액: 4,250억원 — EV셀 출하량 확대로 전사 매출액은 4,250억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
    },
    {
      "node_id": "A-INL-a2cf08fa",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "key": "04",
      "value": "0억원",
      "numeric_value": 0.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "authoritative_report",
        "pptx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 확정 04: 0억원 — 040억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
    },
    {
      "node_id": "A-INL-95fec0c8",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "key": "리 라인 초기 가동 안정화 비용으로 영업이익",
      "value": "340억원",
      "numeric_value": 340.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "authoritative_report",
        "pptx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 확정 리 라인 초기 가동 안정화 비용으로 영업이익: 340억원 — 리 라인 초기 가동 안정화 비용으로 영업이익은 340억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
    },
    {
      "node_id": "A-INL-29f9dad2",
      "record_type": "fact",
      "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
      "loc": "slide_2",
      "key": "41",
      "value": "0억원",
      "numeric_value": 0.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "authoritative_report",
        "pptx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 확정 41: 0억원 — 410억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]"
    },
    {
      "node_id": "A-ae09208d",
      "record_type": "fact",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
      "loc": "sheet_1:매출집계_잠정",
      "key": "EV셀 매출",
      "value": "2720",
      "numeric_value": 2720.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "provisional",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "provisional_sheet",
        "xlsx"
      ],
      "exp": "네오볼트 2026Q1 잠정 EV셀 매출: 2720억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]"
    },
    {
      "node_id": "A-b3667550",
      "record_type": "fact",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
      "loc": "sheet_1:매출집계_잠정",
      "key": "ESS 매출",
      "value": "1400",
      "numeric_value": 1400.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "provisional",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "provisional_sheet",
        "xlsx"
      ],
      "exp": "네오볼트 2026Q1 잠정 ESS 매출: 1400억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]"
    },
    {
      "node_id": "A-5d7c12a6",
      "record_type": "fact",
      "source_doc": "2026_사업부별_매출집계_임시.xlsx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
      "loc": "sheet_1:매출집계_잠정",
      "key": "매출액",
      "value": "4120",
      "numeric_value": 4120.0,
      "unit": "억원",
      "as_of": "2026Q1",
      "status": "provisional",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "provisional_sheet",
        "xlsx"
      ],
      "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]"
    },
    {
      "node_id": "A-d62b786c",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "key": "Lithium Price",
      "value": "14.75",
      "numeric_value": 14.75,
      "unit": "USD/kg",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "prev_value": "12.5",
      "prev_numeric_value": 12.5,
      "prev_as_of": "2025Q4",
      "tags": [
        "cost_issue_report",
        "pdf"
      ],
      "exp": "네오볼트 2026Q1 일반 Lithium Price: 14.75USD/kg (비교 기준 2025Q4: 12.5) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]"
    },
    {
      "node_id": "A-49d65618",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "key": "Ulsan Plant 2 Yield",
      "value": "84.5",
      "numeric_value": 84.5,
      "unit": "%",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "prev_value": "91.2",
      "prev_numeric_value": 91.2,
      "prev_as_of": "2025Q4",
      "tags": [
        "cost_issue_report",
        "pdf"
      ],
      "exp": "네오볼트 2026Q1 일반 Ulsan Plant 2 Yield: 84.5% (비교 기준 2025Q4: 91.2) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]"
    },
    {
      "node_id": "A-INL-f6deebdc",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_이슈보고서.pdf",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
      "loc": "page_0",
      "key": "up yield decline to",
      "value": "84.5%",
      "numeric_value": 84.5,
      "unit": "%",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "cost_issue_report",
        "pdf",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 일반 up yield decline to: 84.5% — up yield decline to 84.5% [출처: 202604_배터리원가_이슈보고서.pdf page_0]"
    },
    {
      "node_id": "A-INL-b2c37ca3",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "key": "물 가격 상승으로 1분기 리튬 단가가 전분기",
      "value": "12.5USD/kg",
      "numeric_value": 12.5,
      "unit": "USD/kg",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "cost_issue_note",
        "docx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 일반 물 가격 상승으로 1분기 리튬 단가가 전분기: 12.5USD/kg — 물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]"
    },
    {
      "node_id": "A-INL-bc2d9c60",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "key": "에서",
      "value": "14.75USD/kg",
      "numeric_value": 14.75,
      "unit": "USD/kg",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "cost_issue_note",
        "docx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 일반 에서: 14.75USD/kg — 에서 14.75 USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]"
    },
    {
      "node_id": "A-INL-0627116f",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "key": "공장 EV셀 신규 생산라인의 초기 가동 수율",
      "value": "84.5%",
      "numeric_value": 84.5,
      "unit": "%",
      "as_of": "2026Q1",
      "status": "unknown",
      "entity": "네오볼트",
      "prev_value": null,
      "prev_numeric_value": null,
      "prev_as_of": null,
      "tags": [
        "cost_issue_note",
        "docx",
        "inline_metric"
      ],
      "exp": "네오볼트 2026Q1 일반 공장 EV셀 신규 생산라인의 초기 가동 수율: 84.5% — 공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5% [출처: 202604_배터리원가_분석노트.docx section_1]"
    },
    {
      "node_id": "A-dabde938",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
      "loc": "table_1",
      "key": "리튬 단가",
      "value": "14.75 USD/kg",
      "numeric_value": 14.75,
      "unit": "USD/kg",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": "12.5 USD/kg",
      "prev_numeric_value": 12.5,
      "prev_as_of": "2025Q4",
      "tags": [
        "cost_issue_note",
        "docx"
      ],
      "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
    },
    {
      "node_id": "A-8b53f458",
      "record_type": "fact",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
      "loc": "table_1",
      "key": "울산2공장 수율",
      "value": "84.5%",
      "numeric_value": 84.5,
      "unit": "%",
      "as_of": "2026Q1",
      "status": "confirmed",
      "entity": "네오볼트",
      "prev_value": "91.2%",
      "prev_numeric_value": 91.2,
      "prev_as_of": "2025Q4",
      "tags": [
        "cost_issue_note",
        "docx"
      ],
      "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]"
    }
  ],
  "a_tables": [
    {
      "node_id": "A-TBL-1652412c",
      "record_type": "table_meta",
      "source_doc": "2026_월별_생산라인_실적.csv",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_월별_생산라인_실적.csv",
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
      "query_ref": "csv:///private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_월별_생산라인_실적.csv",
      "tags": [
        "production_table",
        "csv"
      ],
      "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
      "entity": "네오볼트"
    },
    {
      "node_id": "A-TBL-520642e9",
      "record_type": "table_meta",
      "source_doc": "2026_생산실적_rdb.sqlite",
      "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_생산실적_rdb.sqlite",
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
      "query_ref": "sqlite:///private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
      "tags": [
        "production_rdb",
        "sqlite"
      ],
      "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
      "entity": "네오볼트"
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
        "A-INL-d64b9fc3",
        "A-INL-a2cf08fa",
        "A-INL-95fec0c8",
        "A-INL-29f9dad2"
      ]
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
        "A-INL-d64b9fc3",
        "A-INL-a2cf08fa",
        "A-INL-95fec0c8",
        "A-INL-29f9dad2"
      ]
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
        "A-INL-f6deebdc"
      ]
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
        "A-INL-f6deebdc"
      ]
    },
    {
      "chunk_id": "B-b6467f67",
      "source_doc": "202604_배터리원가_분석노트.docx",
      "loc": "section_1",
      "text": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
      "page": 1,
      "linked_a_nodes": [
        "A-INL-b2c37ca3",
        "A-INL-bc2d9c60",
        "A-INL-0627116f",
        "A-dabde938",
        "A-8b53f458"
      ]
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
        "node_id": "CONCEPT-a11c3a61",
        "kind": "concept",
        "label": "전분기",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 전분기",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "전분기"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_1/table_1",
          "key": "매출액",
          "value": "4,250억원",
          "numeric_value": 4250.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": "4,040억원",
          "prev_numeric_value": 4040.0,
          "prev_as_of": "2025Q4",
          "tags": [
            "authoritative_report",
            "pptx"
          ],
          "exp": "네오볼트 2026Q1 확정 매출액: 4,250억원 (비교 기준 2025Q4: 4,040억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
          "canonical_key": "매출액"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_1/table_1",
          "key": "영업이익",
          "value": "340억원",
          "numeric_value": 340.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": "410억원",
          "prev_numeric_value": 410.0,
          "prev_as_of": "2025Q4",
          "tags": [
            "authoritative_report",
            "pptx"
          ],
          "exp": "네오볼트 2026Q1 확정 영업이익: 340억원 (비교 기준 2025Q4: 410억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
          "canonical_key": "영업이익"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_1/table_1",
          "key": "당기순이익",
          "value": "255억원",
          "numeric_value": 255.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": "310억원",
          "prev_numeric_value": 310.0,
          "prev_as_of": "2025Q4",
          "tags": [
            "authoritative_report",
            "pptx"
          ],
          "exp": "네오볼트 2026Q1 확정 당기순이익: 255억원 (비교 기준 2025Q4: 310억원) — 네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계) [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_1/table_1]",
          "canonical_key": "당기순이익"
        }
      },
      {
        "node_id": "A-INL-d64b9fc3",
        "kind": "a_fact",
        "label": "매출액",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_2",
        "exp": "네오볼트 2026Q1 확정 EV셀 출하량 확대로 전사 매출액: 4,250억원 — EV셀 출하량 확대로 전사 매출액은 4,250억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-d64b9fc3",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_2",
          "key": "EV셀 출하량 확대로 전사 매출액",
          "value": "4,250억원",
          "numeric_value": 4250.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "authoritative_report",
            "pptx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 확정 EV셀 출하량 확대로 전사 매출액: 4,250억원 — EV셀 출하량 확대로 전사 매출액은 4,250억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
          "canonical_key": "매출액"
        }
      },
      {
        "node_id": "A-INL-a2cf08fa",
        "kind": "a_fact",
        "label": "04",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_2",
        "exp": "네오볼트 2026Q1 확정 04: 0억원 — 040억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-a2cf08fa",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_2",
          "key": "04",
          "value": "0억원",
          "numeric_value": 0.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "authoritative_report",
            "pptx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 확정 04: 0억원 — 040억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
          "canonical_key": "04"
        }
      },
      {
        "node_id": "CONCEPT-798f861e",
        "kind": "concept",
        "label": "04",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 04",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "04"
        }
      },
      {
        "node_id": "A-INL-95fec0c8",
        "kind": "a_fact",
        "label": "영업이익",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_2",
        "exp": "네오볼트 2026Q1 확정 리 라인 초기 가동 안정화 비용으로 영업이익: 340억원 — 리 라인 초기 가동 안정화 비용으로 영업이익은 340억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-95fec0c8",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_2",
          "key": "리 라인 초기 가동 안정화 비용으로 영업이익",
          "value": "340억원",
          "numeric_value": 340.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "authoritative_report",
            "pptx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 확정 리 라인 초기 가동 안정화 비용으로 영업이익: 340억원 — 리 라인 초기 가동 안정화 비용으로 영업이익은 340억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
          "canonical_key": "영업이익"
        }
      },
      {
        "node_id": "A-INL-29f9dad2",
        "kind": "a_fact",
        "label": "41",
        "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
        "loc": "slide_2",
        "exp": "네오볼트 2026Q1 확정 41: 0억원 — 410억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
        "status": "confirmed",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-29f9dad2",
          "record_type": "fact",
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_2",
          "key": "41",
          "value": "0억원",
          "numeric_value": 0.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "authoritative_report",
            "pptx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 확정 41: 0억원 — 410억원 [출처: 2026_1Q_경영실적_최종본_v3.pptx slide_2]",
          "canonical_key": "41"
        }
      },
      {
        "node_id": "CONCEPT-761f22b2",
        "kind": "concept",
        "label": "41",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 41",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "41"
        }
      },
      {
        "node_id": "A-ae09208d",
        "kind": "a_fact",
        "label": "매출액",
        "source_doc": "2026_사업부별_매출집계_임시.xlsx",
        "loc": "sheet_1:매출집계_잠정",
        "exp": "네오볼트 2026Q1 잠정 EV셀 매출: 2720억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
        "status": "provisional",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-ae09208d",
          "record_type": "fact",
          "source_doc": "2026_사업부별_매출집계_임시.xlsx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
          "loc": "sheet_1:매출집계_잠정",
          "key": "EV셀 매출",
          "value": "2720",
          "numeric_value": 2720.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "provisional",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "provisional_sheet",
            "xlsx"
          ],
          "exp": "네오볼트 2026Q1 잠정 EV셀 매출: 2720억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
          "canonical_key": "매출액"
        }
      },
      {
        "node_id": "A-b3667550",
        "kind": "a_fact",
        "label": "매출액",
        "source_doc": "2026_사업부별_매출집계_임시.xlsx",
        "loc": "sheet_1:매출집계_잠정",
        "exp": "네오볼트 2026Q1 잠정 ESS 매출: 1400억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
        "status": "provisional",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-b3667550",
          "record_type": "fact",
          "source_doc": "2026_사업부별_매출집계_임시.xlsx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
          "loc": "sheet_1:매출집계_잠정",
          "key": "ESS 매출",
          "value": "1400",
          "numeric_value": 1400.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "provisional",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "provisional_sheet",
            "xlsx"
          ],
          "exp": "네오볼트 2026Q1 잠정 ESS 매출: 1400억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
          "canonical_key": "매출액"
        }
      },
      {
        "node_id": "A-5d7c12a6",
        "kind": "a_fact",
        "label": "매출액",
        "source_doc": "2026_사업부별_매출집계_임시.xlsx",
        "loc": "sheet_1:매출집계_잠정",
        "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
        "status": "provisional",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-5d7c12a6",
          "record_type": "fact",
          "source_doc": "2026_사업부별_매출집계_임시.xlsx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
          "loc": "sheet_1:매출집계_잠정",
          "key": "매출액",
          "value": "4120",
          "numeric_value": 4120.0,
          "unit": "억원",
          "as_of": "2026Q1",
          "status": "provisional",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "provisional_sheet",
            "xlsx"
          ],
          "exp": "네오볼트 2026Q1 잠정 매출액: 4120억원 [출처: 2026_사업부별_매출집계_임시.xlsx sheet_1:매출집계_잠정]",
          "canonical_key": "매출액"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "key": "Lithium Price",
          "value": "14.75",
          "numeric_value": 14.75,
          "unit": "USD/kg",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "prev_value": "12.5",
          "prev_numeric_value": 12.5,
          "prev_as_of": "2025Q4",
          "tags": [
            "cost_issue_report",
            "pdf"
          ],
          "exp": "네오볼트 2026Q1 일반 Lithium Price: 14.75USD/kg (비교 기준 2025Q4: 12.5) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
          "canonical_key": "리튬 단가"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "key": "Ulsan Plant 2 Yield",
          "value": "84.5",
          "numeric_value": 84.5,
          "unit": "%",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "prev_value": "91.2",
          "prev_numeric_value": 91.2,
          "prev_as_of": "2025Q4",
          "tags": [
            "cost_issue_report",
            "pdf"
          ],
          "exp": "네오볼트 2026Q1 일반 Ulsan Plant 2 Yield: 84.5% (비교 기준 2025Q4: 91.2) — NeoVolt 2026Q1 Battery Cost Issue Report [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
          "canonical_key": "울산2공장 수율"
        }
      },
      {
        "node_id": "A-INL-f6deebdc",
        "kind": "a_fact",
        "label": "up yield decline to",
        "source_doc": "202604_배터리원가_이슈보고서.pdf",
        "loc": "page_0",
        "exp": "네오볼트 2026Q1 일반 up yield decline to: 84.5% — up yield decline to 84.5% [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
        "status": "unknown",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-f6deebdc",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_이슈보고서.pdf",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "key": "up yield decline to",
          "value": "84.5%",
          "numeric_value": 84.5,
          "unit": "%",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "cost_issue_report",
            "pdf",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 일반 up yield decline to: 84.5% — up yield decline to 84.5% [출처: 202604_배터리원가_이슈보고서.pdf page_0]",
          "canonical_key": "up yield decline to"
        }
      },
      {
        "node_id": "CONCEPT-d2038031",
        "kind": "concept",
        "label": "up yield decline to",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: up yield decline to",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "up yield decline to"
        }
      },
      {
        "node_id": "A-INL-b2c37ca3",
        "kind": "a_fact",
        "label": "리튬 단가",
        "source_doc": "202604_배터리원가_분석노트.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026Q1 일반 물 가격 상승으로 1분기 리튬 단가가 전분기: 12.5USD/kg — 물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]",
        "status": "unknown",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-b2c37ca3",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_분석노트.docx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "section_1",
          "key": "물 가격 상승으로 1분기 리튬 단가가 전분기",
          "value": "12.5USD/kg",
          "numeric_value": 12.5,
          "unit": "USD/kg",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "cost_issue_note",
            "docx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 일반 물 가격 상승으로 1분기 리튬 단가가 전분기: 12.5USD/kg — 물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]",
          "canonical_key": "리튬 단가"
        }
      },
      {
        "node_id": "A-INL-bc2d9c60",
        "kind": "a_fact",
        "label": "에서",
        "source_doc": "202604_배터리원가_분석노트.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026Q1 일반 에서: 14.75USD/kg — 에서 14.75 USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]",
        "status": "unknown",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-bc2d9c60",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_분석노트.docx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "section_1",
          "key": "에서",
          "value": "14.75USD/kg",
          "numeric_value": 14.75,
          "unit": "USD/kg",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "cost_issue_note",
            "docx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 일반 에서: 14.75USD/kg — 에서 14.75 USD/kg [출처: 202604_배터리원가_분석노트.docx section_1]",
          "canonical_key": "에서"
        }
      },
      {
        "node_id": "CONCEPT-81b8e233",
        "kind": "concept",
        "label": "에서",
        "source_doc": "",
        "loc": "",
        "exp": "도메인 개념 노드: 에서",
        "status": "concept",
        "as_of": "",
        "payload": {
          "canonical": "에서"
        }
      },
      {
        "node_id": "A-INL-0627116f",
        "kind": "a_fact",
        "label": "울산2공장 수율",
        "source_doc": "202604_배터리원가_분석노트.docx",
        "loc": "section_1",
        "exp": "네오볼트 2026Q1 일반 공장 EV셀 신규 생산라인의 초기 가동 수율: 84.5% — 공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5% [출처: 202604_배터리원가_분석노트.docx section_1]",
        "status": "unknown",
        "as_of": "2026Q1",
        "payload": {
          "node_id": "A-INL-0627116f",
          "record_type": "fact",
          "source_doc": "202604_배터리원가_분석노트.docx",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "section_1",
          "key": "공장 EV셀 신규 생산라인의 초기 가동 수율",
          "value": "84.5%",
          "numeric_value": 84.5,
          "unit": "%",
          "as_of": "2026Q1",
          "status": "unknown",
          "entity": "네오볼트",
          "prev_value": null,
          "prev_numeric_value": null,
          "prev_as_of": null,
          "tags": [
            "cost_issue_note",
            "docx",
            "inline_metric"
          ],
          "exp": "네오볼트 2026Q1 일반 공장 EV셀 신규 생산라인의 초기 가동 수율: 84.5% — 공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5% [출처: 202604_배터리원가_분석노트.docx section_1]",
          "canonical_key": "울산2공장 수율"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "table_1",
          "key": "리튬 단가",
          "value": "14.75 USD/kg",
          "numeric_value": 14.75,
          "unit": "USD/kg",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": "12.5 USD/kg",
          "prev_numeric_value": 12.5,
          "prev_as_of": "2025Q4",
          "tags": [
            "cost_issue_note",
            "docx"
          ],
          "exp": "네오볼트 2026Q1 확정 리튬 단가: 14.75 USD/kg (비교 기준 2025Q4: 12.5 USD/kg) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
          "canonical_key": "리튬 단가"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "table_1",
          "key": "울산2공장 수율",
          "value": "84.5%",
          "numeric_value": 84.5,
          "unit": "%",
          "as_of": "2026Q1",
          "status": "confirmed",
          "entity": "네오볼트",
          "prev_value": "91.2%",
          "prev_numeric_value": 91.2,
          "prev_as_of": "2025Q4",
          "tags": [
            "cost_issue_note",
            "docx"
          ],
          "exp": "네오볼트 2026Q1 확정 울산2공장 수율: 84.5% (비교 기준 2025Q4: 91.2%) — 네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트. [출처: 202604_배터리원가_분석노트.docx table_1]",
          "canonical_key": "울산2공장 수율"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_월별_생산라인_실적.csv",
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
          "query_ref": "csv:///private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_월별_생산라인_실적.csv",
          "tags": [
            "production_table",
            "csv"
          ],
          "exp": "네오볼트 대용량 테이블 '2026_월별_생산라인_실적' (120행) 기간 2025-04 ~ 2026-03, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_월별_생산라인_실적.csv sheet_1]",
          "entity": "네오볼트"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_생산실적_rdb.sqlite",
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
          "query_ref": "sqlite:///private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_생산실적_rdb.sqlite::line_performance",
          "tags": [
            "production_rdb",
            "sqlite"
          ],
          "exp": "네오볼트 대용량 테이블 'line_performance' (120행) 기간 2025-04 ~ 2025-04, 포함 컬럼: [month, plant, line_id, output_mwh, yield_pct, defect_rate_pct]. [출처: 2026_생산실적_rdb.sqlite rdb_table:line_performance]",
          "entity": "네오볼트"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_1",
          "text": "네오볼트 2026년 1분기 경영실적 최종 확정 (표/집계)",
          "page": 1,
          "linked_a_nodes": [
            "A-7eb28d27",
            "A-5a6b641c",
            "A-5095348a",
            "A-INL-d64b9fc3",
            "A-INL-a2cf08fa",
            "A-INL-95fec0c8",
            "A-INL-29f9dad2"
          ],
          "source_tag": "authoritative_report"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "loc": "slide_2",
          "text": "네오볼트 2026년 1분기 경영실적 최종 확정 요약: EV셀 출하량 확대로 전사 매출액은 4,250억원으로 전분기(4,040억원) 대비 +5.2% 성장하였다.\n다만 리튬 원재료 매입 단가 상승(+18.0%)과 울산2공장 신규 배터리 라인 초기 가동 안정화 비용으로 영업이익은 340억원으로 전분기(410억원) 대비 -17.1% 감소하였다.",
          "page": 2,
          "linked_a_nodes": [
            "A-7eb28d27",
            "A-5a6b641c",
            "A-5095348a",
            "A-INL-d64b9fc3",
            "A-INL-a2cf08fa",
            "A-INL-95fec0c8",
            "A-INL-29f9dad2"
          ],
          "source_tag": "authoritative_report"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "text": "NeoVolt 2026Q1 Battery Cost Issue Report",
          "page": 0,
          "linked_a_nodes": [
            "A-d62b786c",
            "A-49d65618",
            "A-INL-f6deebdc"
          ],
          "source_tag": "cost_issue_report"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_이슈보고서.pdf",
          "loc": "page_0",
          "text": "Summary: 2026Q1 profitability decline was caused by Lithium Price surge (+18.0%) and Ulsan Plant 2 initial ramp-up yield decline to 84.5%.",
          "page": 0,
          "linked_a_nodes": [
            "A-d62b786c",
            "A-49d65618",
            "A-INL-f6deebdc"
          ],
          "source_tag": "cost_issue_report"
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
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "loc": "section_1",
          "text": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
          "page": 1,
          "linked_a_nodes": [
            "A-INL-b2c37ca3",
            "A-INL-bc2d9c60",
            "A-INL-0627116f",
            "A-dabde938",
            "A-8b53f458"
          ],
          "source_tag": "cost_issue_note"
        }
      }
    ],
    "edges": [
      {
        "src": "CONCEPT-f25ccc1c",
        "dst": "CONCEPT-b86e1935",
        "relation": "derived_from",
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "parent": "재무성과",
          "child": "매출액"
        }
      },
      {
        "src": "CONCEPT-f25ccc1c",
        "dst": "CONCEPT-6e15ff0a",
        "relation": "derived_from",
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "parent": "재무성과",
          "child": "당기순이익"
        }
      },
      {
        "src": "CONCEPT-f25ccc1c",
        "dst": "CONCEPT-2d311bd7",
        "relation": "derived_from",
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "parent": "재무성과",
          "child": "영업이익률"
        }
      },
      {
        "src": "CONCEPT-f25ccc1c",
        "dst": "CONCEPT-a11c3a61",
        "relation": "derived_from",
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "parent": "재무성과",
          "child": "전분기"
        }
      },
      {
        "src": "CONCEPT-128c11ea",
        "dst": "CONCEPT-b86e1935",
        "relation": "derived_from",
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "parent": "수익성",
          "child": "수율"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "CONCEPT-03562987",
        "relation": "derived_from",
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "parent": "원가",
          "child": "불량률"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "CONCEPT-2585006c",
        "relation": "derived_from",
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "parent": "생산",
          "child": "생산라인"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-03562987",
        "relation": "caused_by",
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "effect": "수익성",
          "cause": "리튬 단가"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "CONCEPT-2585006c",
        "relation": "caused_by",
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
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
        "weight": 1.0,
        "origin": "playbook",
        "metadata": {
          "effect": "제조원가",
          "cause": "울산2공장 수율"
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
          "status": "confirmed"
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
          "status": "confirmed"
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
          "status": "confirmed"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-INL-d64b9fc3",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-INL-a2cf08fa",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "A-INL-95fec0c8",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed"
        }
      },
      {
        "src": "CONCEPT-761f22b2",
        "dst": "A-INL-29f9dad2",
        "relation": "has_metric",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "confirmed"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-ae09208d",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "provisional"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-b3667550",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "provisional"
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
          "status": "provisional"
        }
      },
      {
        "src": "CONCEPT-761f22b2",
        "dst": "A-5d7c12a6",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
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
          "status": "unknown"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-d62b786c",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-d62b786c",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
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
          "status": "unknown"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-49d65618",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-49d65618",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d2038031",
        "dst": "A-INL-f6deebdc",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "unknown"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-INL-f6deebdc",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-INL-f6deebdc",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "A-INL-b2c37ca3",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "unknown"
        }
      },
      {
        "src": "CONCEPT-a11c3a61",
        "dst": "A-INL-b2c37ca3",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-INL-b2c37ca3",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-INL-b2c37ca3",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-81b8e233",
        "dst": "A-INL-bc2d9c60",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "unknown"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-INL-bc2d9c60",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-INL-bc2d9c60",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "A-INL-0627116f",
        "relation": "has_metric",
        "weight": 0.6,
        "origin": "exp",
        "metadata": {
          "as_of": "2026Q1",
          "status": "unknown"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-INL-0627116f",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "A-INL-0627116f",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-e4423bbe",
        "dst": "A-INL-0627116f",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-INL-0627116f",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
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
          "status": "confirmed"
        }
      },
      {
        "src": "CONCEPT-2a5f9a58",
        "dst": "A-dabde938",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "A-dabde938",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-dabde938",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-dabde938",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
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
          "status": "confirmed"
        }
      },
      {
        "src": "CONCEPT-2a5f9a58",
        "dst": "A-8b53f458",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "A-8b53f458",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-d1ccc52a",
        "dst": "A-8b53f458",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-8b53f458",
        "relation": "related_to",
        "weight": 0.75,
        "origin": "exp",
        "metadata": {
          "matched_in": "exp"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "A-TBL-1652412c",
        "relation": "has_metric",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "CONCEPT-e4423bbe",
        "dst": "A-TBL-1652412c",
        "relation": "has_metric",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-TBL-1652412c",
        "relation": "has_metric",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "CONCEPT-d2038031",
        "dst": "A-TBL-1652412c",
        "relation": "has_metric",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "CONCEPT-88f7ae58",
        "dst": "A-TBL-520642e9",
        "relation": "has_metric",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "CONCEPT-798f861e",
        "dst": "A-TBL-520642e9",
        "relation": "has_metric",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "CONCEPT-d2038031",
        "dst": "A-TBL-520642e9",
        "relation": "has_metric",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "record_type": "table_meta"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-INL-d64b9fc3",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-5095348a",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-INL-a2cf08fa",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-5a6b641c",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-INL-95fec0c8",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-INL-29f9dad2",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-a4384035",
        "dst": "A-7eb28d27",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적",
            "네오볼트",
            "집계",
            "최종"
          ]
        }
      },
      {
        "src": "A-5a6b641c",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적",
            "네오볼트",
            "집계",
            "최종"
          ]
        }
      },
      {
        "src": "A-5095348a",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적",
            "네오볼트",
            "집계",
            "최종"
          ]
        }
      },
      {
        "src": "A-INL-d64b9fc3",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "경영실적",
            "네오볼트",
            "확정"
          ]
        }
      },
      {
        "src": "A-INL-a2cf08fa",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "경영실적",
            "네오볼트",
            "확정"
          ]
        }
      },
      {
        "src": "A-INL-95fec0c8",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "경영실적",
            "네오볼트",
            "확정"
          ]
        }
      },
      {
        "src": "A-INL-29f9dad2",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "경영실적",
            "네오볼트",
            "확정"
          ]
        }
      },
      {
        "src": "A-INL-b2c37ca3",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-dabde938",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.9,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "네오볼트",
            "확정"
          ]
        }
      },
      {
        "src": "A-8b53f458",
        "dst": "B-a4384035",
        "relation": "related_to",
        "weight": 0.9,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "네오볼트",
            "확정"
          ]
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-INL-d64b9fc3",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-5095348a",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-INL-a2cf08fa",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-5a6b641c",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-INL-95fec0c8",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-INL-29f9dad2",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "B-dc5a5962",
        "dst": "A-7eb28d27",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "2026_1Q_경영실적_최종본_v3.pptx"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "매출액"
        }
      },
      {
        "src": "CONCEPT-2d311bd7",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "영업이익"
        }
      },
      {
        "src": "CONCEPT-a11c3a61",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "전분기"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "리튬 단가"
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "040억원",
            "1분기",
            "2026년",
            "250억원",
            "경영실적",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-5a6b641c",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "340억원",
            "410억원",
            "경영실적",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-5095348a",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "경영실적",
            "네오볼트",
            "최종",
            "확정"
          ]
        }
      },
      {
        "src": "A-INL-d64b9fc3",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "250억원",
            "ev셀",
            "경영실적",
            "네오볼트",
            "매출액",
            "매출액은"
          ]
        }
      },
      {
        "src": "A-INL-a2cf08fa",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.9,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "040억원",
            "경영실적",
            "네오볼트",
            "확정"
          ]
        }
      },
      {
        "src": "A-INL-95fec0c8",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "340억원",
            "가동",
            "경영실적",
            "네오볼트",
            "라인",
            "비용"
          ]
        }
      },
      {
        "src": "A-INL-29f9dad2",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.9,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "410억원",
            "경영실적",
            "네오볼트",
            "확정"
          ]
        }
      },
      {
        "src": "A-ae09208d",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "ev셀",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-5d7c12a6",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "네오볼트",
            "매출액"
          ]
        }
      },
      {
        "src": "A-INL-b2c37ca3",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "네오볼트",
            "단가",
            "리튬",
            "상승",
            "전분기"
          ]
        }
      },
      {
        "src": "A-INL-0627116f",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "ev셀",
            "가동",
            "네오볼트",
            "신규",
            "초기"
          ]
        }
      },
      {
        "src": "A-dabde938",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "네오볼트",
            "단",
            "단가",
            "리튬"
          ]
        }
      },
      {
        "src": "A-8b53f458",
        "dst": "B-dc5a5962",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "네오볼트",
            "배터리",
            "울산2공장",
            "확정"
          ]
        }
      },
      {
        "src": "B-db9cd987",
        "dst": "A-INL-f6deebdc",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-db9cd987",
        "dst": "A-d62b786c",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-db9cd987",
        "dst": "A-49d65618",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "A-d62b786c",
        "dst": "B-db9cd987",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "2026q1",
            "battery",
            "cost",
            "issue",
            "neovolt",
            "report"
          ]
        }
      },
      {
        "src": "A-49d65618",
        "dst": "B-db9cd987",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "2026q1",
            "battery",
            "cost",
            "issue",
            "neovolt",
            "report"
          ]
        }
      },
      {
        "src": "B-8c6935bd",
        "dst": "A-INL-f6deebdc",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-8c6935bd",
        "dst": "A-d62b786c",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "B-8c6935bd",
        "dst": "A-49d65618",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_이슈보고서.pdf"
        }
      },
      {
        "src": "CONCEPT-d2038031",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "up yield decline to"
        }
      },
      {
        "src": "A-d62b786c",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "2026q1",
            "lithium",
            "price"
          ]
        }
      },
      {
        "src": "A-49d65618",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "2026q1",
            "84",
            "plant",
            "ulsan",
            "yield"
          ]
        }
      },
      {
        "src": "A-INL-f6deebdc",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "2026q1",
            "84",
            "decline",
            "to",
            "up",
            "yield"
          ]
        }
      },
      {
        "src": "A-INL-0627116f",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "2026q1",
            "84"
          ]
        }
      },
      {
        "src": "A-8b53f458",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "2026q1",
            "84"
          ]
        }
      },
      {
        "src": "A-TBL-1652412c",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "plant",
            "yield"
          ]
        }
      },
      {
        "src": "A-TBL-520642e9",
        "dst": "B-8c6935bd",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "plant",
            "yield"
          ]
        }
      },
      {
        "src": "B-b6467f67",
        "dst": "A-INL-bc2d9c60",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_분석노트.docx"
        }
      },
      {
        "src": "B-b6467f67",
        "dst": "A-INL-b2c37ca3",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_분석노트.docx"
        }
      },
      {
        "src": "B-b6467f67",
        "dst": "A-dabde938",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_분석노트.docx"
        }
      },
      {
        "src": "B-b6467f67",
        "dst": "A-INL-0627116f",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_분석노트.docx"
        }
      },
      {
        "src": "B-b6467f67",
        "dst": "A-8b53f458",
        "relation": "same_source_doc",
        "weight": 0.9,
        "origin": "structural",
        "metadata": {
          "source_doc": "202604_배터리원가_분석노트.docx"
        }
      },
      {
        "src": "CONCEPT-a11c3a61",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "전분기"
        }
      },
      {
        "src": "CONCEPT-2a5f9a58",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "제조원가"
        }
      },
      {
        "src": "CONCEPT-83c70029",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "수익성"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "울산2공장 수율"
        }
      },
      {
        "src": "CONCEPT-e4423bbe",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.85,
        "origin": "exp",
        "metadata": {
          "concept": "생산라인"
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-5a6b641c",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-5095348a",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-INL-d64b9fc3",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "ev셀",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-INL-95fec0c8",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "가동",
            "네오볼트",
            "초기"
          ]
        }
      },
      {
        "src": "A-ae09208d",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "ev셀",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-d62b786c",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.9,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "12",
            "14",
            "kg",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-49d65618",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.8,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "84",
            "91",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-INL-f6deebdc",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "84",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-INL-b2c37ca3",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "12",
            "1분기",
            "kg",
            "usd",
            "가격",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-INL-bc2d9c60",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "14",
            "75",
            "kg",
            "usd",
            "네오볼트"
          ]
        }
      },
      {
        "src": "A-INL-0627116f",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "84",
            "ev셀",
            "가동",
            "네오볼트",
            "생산라인",
            "생산라인의"
          ]
        }
      },
      {
        "src": "A-dabde938",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "12",
            "14",
            "1분기",
            "2026년",
            "75",
            "kg"
          ]
        }
      },
      {
        "src": "A-8b53f458",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "1분기",
            "2026년",
            "84",
            "91",
            "네오볼트",
            "노트"
          ]
        }
      },
      {
        "src": "A-TBL-1652412c",
        "dst": "B-b6467f67",
        "relation": "related_to",
        "weight": 0.7,
        "origin": "exp",
        "metadata": {
          "overlap_tokens": [
            "네오볼트",
            "생산라인"
          ]
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "A-INL-d64b9fc3",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "key": "매출액",
          "as_of": "2026Q1",
          "reason": "higher_authority_version"
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "A-b3667550",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "key": "매출액",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "A-7eb28d27",
        "dst": "A-ae09208d",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "key": "매출액",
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
          "key": "매출액",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "A-5a6b641c",
        "dst": "A-INL-95fec0c8",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "key": "영업이익",
          "as_of": "2026Q1",
          "reason": "higher_authority_version"
        }
      },
      {
        "src": "A-dabde938",
        "dst": "A-d62b786c",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "key": "리튬 단가",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "A-dabde938",
        "dst": "A-INL-b2c37ca3",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "key": "리튬 단가",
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
          "key": "울산2공장 수율",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "A-8b53f458",
        "dst": "A-INL-0627116f",
        "relation": "supersedes",
        "weight": 1.0,
        "origin": "exp",
        "metadata": {
          "key": "울산2공장 수율",
          "as_of": "2026Q1",
          "reason": "confirmed_over_provisional"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-7eb28d27",
        "relation": "golden_hint",
        "weight": 0.8,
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
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-5095348a",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-INL-d64b9fc3",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-INL-a2cf08fa",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-INL-95fec0c8",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-INL-29f9dad2",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-5d7c12a6",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-b86e1935",
        "dst": "A-INL-b2c37ca3",
        "relation": "golden_hint",
        "weight": 0.8,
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
        "weight": 0.8,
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
        "weight": 0.8,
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
        "weight": 0.8,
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
        "weight": 0.8,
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
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g1",
          "question": "네오볼트 2026년 1분기 확정 매출액은 얼마인가요?"
        }
      },
      {
        "src": "CONCEPT-a11c3a61",
        "dst": "A-INL-b2c37ca3",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-a11c3a61",
        "dst": "A-dabde938",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-a11c3a61",
        "dst": "B-dc5a5962",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-a11c3a61",
        "dst": "B-b6467f67",
        "relation": "golden_hint",
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-03562987",
        "dst": "A-INL-b2c37ca3",
        "relation": "golden_hint",
        "weight": 0.8,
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
        "weight": 0.8,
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
        "weight": 0.8,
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
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g2",
          "question": "1분기 리튬 단가 변동 추이는?"
        }
      },
      {
        "src": "CONCEPT-2585006c",
        "dst": "A-8b53f458",
        "relation": "golden_hint",
        "weight": 0.8,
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
        "weight": 0.8,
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
        "weight": 0.8,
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
        "weight": 0.8,
        "origin": "golden_set",
        "metadata": {
          "golden_id": "g3",
          "question": "울산2공장 생산 수율 현황 알려줘"
        }
      }
    ],
    "stats": {
      "total_nodes": 43,
      "total_edges": 193,
      "by_kind": {
        "concept": 18,
        "a_fact": 18,
        "a_table": 2,
        "b_chunk": 5
      },
      "by_relation": {
        "derived_from": 19,
        "caused_by": 8,
        "has_metric": 25,
        "related_to": 81,
        "same_source_doc": 25,
        "supersedes": 9,
        "golden_hint": 26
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
    }
  ],
  "raw_sources": {
    "pptx": {
      "filename": "2026_1Q_경영실적_최종본_v3.pptx",
      "kind": "보고서 (PPTX)",
      "note": "최신 확정 매출(4,250억) & 영업이익(340억) 표와 요약 코멘트가 함께 담긴 보고서",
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
          "id": "7c4de60f759a0e9d_0",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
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
          "id": "7c4de60f759a0e9d_1",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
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
          "id": "7c4de60f759a0e9d_2",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_1Q_경영실적_최종본_v3.pptx",
          "source_tags": [
            "authoritative_report",
            "pptx"
          ]
        }
      ]
    },
    "xlsx": {
      "filename": "2026_사업부별_매출집계_임시.xlsx",
      "kind": "스프레드시트 (XLSX)",
      "note": "영업이익이 누락되고 매출액이 잠정치(4,120억)로 남아 있는 미갱신 임시 엑셀",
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
          "id": "e341f209dbe2478a_0",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/2026_사업부별_매출집계_임시.xlsx",
          "source_tags": [
            "provisional_sheet",
            "xlsx"
          ]
        }
      ]
    },
    "docx_pdf": {
      "filename": "202604_배터리원가_분석노트.docx / 202604_배터리원가_이슈보고서.pdf",
      "kind": "분석 노트 (DOCX / PDF)",
      "note": "리튬 단가 +18.0% 표와 울산2공장 초기 가동 수율 저하(84.5%) 원인이 담긴 이슈 문서",
      "blocks": [
        {
          "type": "text",
          "text": "네오볼트 2026년 1분기 배터리 제조원가 및 수익성 악화 원인 상세 분석 노트.\n첫째, 글로벌 탄산리튬 현물 가격 상승으로 1분기 리튬 단가가 전분기 12.5 USD/kg에서 14.75 USD/kg으로 +18.0% 급등하였다.\n둘째, 울산2공장 EV셀 신규 생산라인의 초기 가동 수율이 84.5%로 전분기(91.2%) 대비 일시 저하되며 제조원가 부담이 확대되었다.",
          "page": 1,
          "loc": "section_1",
          "id": "700ddd9a5a1bc158_0",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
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
          "id": "700ddd9a5a1bc158_1",
          "source_path": "/private/var/folders/gl/yvflnwrd6jl63fv4qcyf5v6w0000gn/T/tmptxlvjnj7/neovolt_fixtures/202604_배터리원가_분석노트.docx",
          "source_tags": [
            "cost_issue_note",
            "docx"
          ]
        }
      ]
    },
    "csv_sqlite": {
      "filename": "2026_월별_생산라인_실적.csv / 2026_생산실적_rdb.sqlite",
      "kind": "대용량 테이블 / RDB (120행)",
      "note": "50행 초과로 인해 table_meta + TabularQueryTool 대상으로 등록된 월별 생산실적 데이터",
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
      "note": "질문만 있거나 경로가 누락된 현업 환경을 재현한 보조 힌트 데이터",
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
        }
      ]
    }
  }
};
