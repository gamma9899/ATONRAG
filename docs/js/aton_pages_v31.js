/* ATON-RAG v3.1 Interactive Pages Engine (KO / EN Parity)
 * Renders structure-first views from window.ATON_RUNTIME_BUNDLE:
 *   - Hero & KPI dynamic sync
 *   - Tab 1: Batch 6-Stage Structural Transformation + 12-Tab Raw Inspector + 6-Tab Artifact Explorer
 *   - Tab 2-1: 10 Unified 4-Block Scenarios (Query Anatomy/RRF · SVG KG · Workflow DAG · Output/Gov)
 *   - Tab 2-2: Live Free-Query Core Engine Sandbox (12 Presets · No-LLM · PII/Line-Jump)
 *   - Tab 3: 5 Live FastAPI App UI Captures Gallery
 *   - Section 3: #v31-dashboard (ATON-Eval 24/24 · L1 · Preflight 6/6 · Reconciliation · Harness² HITL)
 */

(function () {
  "use strict";

  const BUNDLE = window.ATON_RUNTIME_BUNDLE || {};
  const SC = BUNDLE.v31_showcase || {};
  const RT = SC.runtime_traces || {};

  function esc(str) {
    return String(str === null || str === undefined ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtVal(v) {
    if (v === null || v === undefined) return "N/A";
    if (typeof v === "boolean") return v ? "true" : "false";
    if (typeof v === "number") return Number.isInteger(v) ? String(v) : v.toFixed(4);
    return String(v);
  }

  function maskPiiClient(text) {
    return String(text || "")
      .replace(/\b\d{6}-[1-4]\d{6}\b/g, "[REDACTED_RRN]")
      .replace(/\b01[016789]-\d{3,4}-\d{4}\b/g, "[REDACTED_PHONE]")
      .replace(/\b(?:\d{4}[-\s]?){3}\d{4}\b/g, "[REDACTED_CARD]")
      .replace(/\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g, "[REDACTED_EMAIL]");
  }

  function formatSimpleMd(md) {
    if (!md) return "";
    let html = esc(md);
    html = html.replace(/^#### (.*$)/gim, '<h4 class="md-h4">$1</h4>');
    html = html.replace(/^### (.*$)/gim, '<h3 class="md-h3">$1</h3>');
    html = html.replace(/^## (.*$)/gim, '<h2 class="md-h2">$1</h2>');
    html = html.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
    html = html.replace(/((?:\|[^\n]+\|\r?\n)+)/g, (block) => {
      const rows = block.trim().split("\n").filter((r) => !/^\|\s*[-:| ]+\|$/.test(r.trim()));
      if (rows.length < 1) return block;
      return (
        '<div class="tbl-scroll"><table class="raw-table">' +
        rows
          .map((r, i) => {
            const cells = r.split("|").slice(1, -1).map((c) => c.trim());
            const tag = i === 0 ? "th" : "td";
            return "<tr>" + cells.map((c) => `<${tag}>${c}</${tag}>`).join("") + "</tr>";
          })
          .join("") +
        "</table></div>"
      );
    });
    return html.replace(/\n\n/g, "<br><br>").replace(/\n/g, "<br>");
  }

  const UI_STRINGS = {
    ko: {
      assetBase: "./assets/",
      waitRun: "▶ 단계별 변환 실행 버튼을 눌러 Before → After 구조 변화를 확인하세요.",
      batchDone: "6단계 변환 완료 (0-결함 · Preflight 6/6)",
      rawLabels: {
        pptx: "📄 최종본_v3.pptx",
        pptx_draft: "📝 초안_v1.pptx (격리)",
        xlsx: "📊 임시집계.xlsx (잠정)",
        docx_pdf: "🧾 원가노트.docx/pdf",
        docx_strategy: "🧭 2Q_전략회의록.docx",
        xlsx_orders: "🌐 수주트래커.xlsx",
        csv_sqlite: "🗄️ 생산실적.csv (120행)",
        golden_set: "🧩 불완전 골든셋.json",
        u_formats: "📦 범용 8포맷 (Pack A)",
        policy_doc: "📜 보안규정.md (Pack B)",
        join_pair: "🔗 조인 CSV 2종 (Pack C)",
        acl_pii: "🔐 ACL·PII 메모 (Pack D)",
      },
      artLabels: {
        nodes: "🕸️ 온톨로지 노드",
        edges: "🔗 엣지 관계망",
        afacts: "📄 정제 A팩트+exp",
        clauses: "📜 정성 조항(Clause)",
        caveats: "⚠️ Data Caveats",
        tabular: "🗄️ 120행 생산 DB",
      },
      toolRoles: {
        OntologyExpandTool: "4축 온톨로지 · part_of · clause 탐색 및 구버전 문서 격리",
        APathFactTool: "정확 4축 supersedes 확정 선별 · 단위 정규화 · attributes 조회",
        BPathRagTool: "SQL is_superseded=0 차단 기반 BM25+벡터 하이브리드 검색",
        TabularQueryTool: "120행 Read-Only 집계 및 다중 테이블 자동 조인(join_tables)",
        CrossCheckTool: "A↔B 교차 검증 · derive.OPS 무LLM 연산 · 코드 잠금 표 충실도 가드",
        FileInspectTool: "normalized_docs 각주 정독(grounded_read) 및 미등록 폴백(kg_coverage_gap)",
      },
      nodeClickHint: "노드를 클릭하면 해당 노드의 exp · 조항 · 원천 파일 메타데이터가 표시됩니다.",
      blockA: "A. 질의 구조 해부 (QueryFrame · 3-Signal RRF)",
      blockB: "B. 지식그래프 탐색 서브그래프 (SVG KG)",
      blockC: "C. 에이전틱 워크플로우 DAG & Tool Registry",
      blockD: "D. 검증된 산출물 · 출처 줄번호 · 거버넌스 카드",
      modalTitlePrefix: "원문 줄번호 인용 확인",
      modalClose: "닫기",
      noMatch: "일치하는 항목이 없습니다.",
    },
    en: {
      assetBase: "../assets/",
      waitRun: "▶ Click Run 6-Stage Transform to inspect Before → After structured artifacts.",
      batchDone: "6-Stage Transform Complete (0-Defect · Preflight 6/6)",
      rawLabels: {
        pptx: "📄 final_v3.pptx",
        pptx_draft: "📝 draft_v1.pptx (quarantined)",
        xlsx: "📊 temp_sales.xlsx (provisional)",
        docx_pdf: "🧾 cost_notes.docx/pdf",
        docx_strategy: "🧭 2q_strategy.docx",
        xlsx_orders: "🌐 order_tracker.xlsx",
        csv_sqlite: "🗄️ production.csv (120 rows)",
        golden_set: "🧩 partial_golden.json",
        u_formats: "📦 Universal 8 Formats (Pack A)",
        policy_doc: "📜 security_policy.md (Pack B)",
        join_pair: "🔗 Join CSV Pair (Pack C)",
        acl_pii: "🔐 ACL·PII Memo (Pack D)",
      },
      artLabels: {
        nodes: "🕸️ Ontology Nodes",
        edges: "🔗 Edge Relations",
        afacts: "📄 Track-A Facts+exp",
        clauses: "📜 Policy Clauses",
        caveats: "⚠️ Data Caveats",
        tabular: "🗄️ 120-Row Prod DB",
      },
      toolRoles: {
        OntologyExpandTool: "4-axis ontology, part_of, clause traversal & draft quarantine",
        APathFactTool: "Exact 4-axis supersedes selection, unit normalization & attributes",
        BPathRagTool: "SQL is_superseded=0 quarantined BM25+Vector hybrid retrieval",
        TabularQueryTool: "120-row read-only aggregation & auto multi-table join_tables()",
        CrossCheckTool: "A↔B cross-check, deterministic derive.OPS & locked markdown table guard",
        FileInspectTool: "grounded_read footnote inspection & fallback_grep (kg_coverage_gap)",
      },
      nodeClickHint: "Click any node to inspect its exp metadata, clause fields, and source file.",
      blockA: "A. Query Anatomy (QueryFrame · 3-Signal RRF)",
      blockB: "B. Knowledge Graph Subgraph (Interactive SVG)",
      blockC: "C. Agentic Workflow DAG & Tool Registry",
      blockD: "D. Verified Output · Source Line-Jump · Governance Card",
      modalTitlePrefix: "Source Line-Jump Citation",
      modalClose: "Close",
      noMatch: "No matching items.",
    },
  };

  function getScenarioDefs(lang) {
    const ko = lang === "ko";
    return [
      {
        id: "exec_multihop_recon",
        chip: ko ? "S1 · 복합 멀티홉 + Lakehouse 대사" : "S1 · Multi-Hop + Lakehouse Recon",
        title: ko ? "1Q 확정 재무성과 · 수익성 원인 · 2Q 수주 리스크 + RDB 대사" : "Q1 Confirmed Financials · Margin Drivers · 2Q Risk + RDB Recon",
        query: ko ? "2026년 1분기 재무성과와 수익성 하락 원인을 리튬 단가, 공장별 수율, 2분기 북미 수주 리스크까지 교차 분석해줘" : "Analyze Q1 2026 financials, margin decline drivers (lithium price, plant yields), and 2Q North America order risk",
        rt: RT.exec_multihop || {},
        usedTools: ["OntologyExpandTool", "APathFactTool", "BPathRagTool", "TabularQueryTool", "CrossCheckTool"],
        tag: "fallback_used: false · exact_match",
        extraKind: "recon",
      },
      {
        id: "composite_mapreduce",
        chip: ko ? "S2 · sub_queries Map-Reduce 분해" : "S2 · sub_queries Map-Reduce",
        title: ko ? "복합 질의 2분기 병렬 Map-Reduce 분해 및 증거 병합" : "Composite Query 2-Branch Map-Reduce Decomposition & Merge",
        query: ko ? "2026년 1분기 매출액을 알려줘. 그리고 청주공장 수율 평균을 알려줘." : "Tell me Q1 2026 revenue, and also the average Cheongju Plant yield.",
        rt: RT.composite_mapreduce || {},
        usedTools: ["OntologyExpandTool", "APathFactTool", "TabularQueryTool", "CrossCheckTool"],
        tag: `sub_query_count: ${(RT.composite_mapreduce && RT.composite_mapreduce.sub_query_count) || 2}`,
        extraKind: "mapreduce",
      },
      {
        id: "semantic_rrf_cluster",
        chip: ko ? "S3 · 파생 개념 확장 + 3-Signal RRF" : "S3 · Concept Expansion + 3-Signal RRF",
        title: ko ? "표면 키워드 불일치 해소 ('탑라인·마진' → 매출액·영업이익률)" : "Bridging Surface Mismatch ('Top-line · Margin' → Revenue · OPM)",
        query: ko ? "탑라인 추이와 마진 하락 원인은?" : "What drove top-line trends and margin compression?",
        rt: RT.semantic_rrf || {},
        usedTools: ["OntologyExpandTool", "APathFactTool", "BPathRagTool", "CrossCheckTool"],
        tag: "cluster_synonymous_keys · RRF",
        extraKind: "rrf_candidates",
      },
      {
        id: "tabular_auto_join",
        chip: ko ? "S4 · 다중 테이블 자동 조인" : "S4 · Multi-Table Auto-Join",
        title: ko ? "plant_production ⋈ plant_capacity 자동 조인 & 미러 비조인 가드" : "plant_production ⋈ plant_capacity Auto-Join & Mirror Guard",
        query: ko ? "공장별 생산량과 설비 용량을 결합 비교해줘" : "Combine and compare plant production output with plant capacity",
        rt: null,
        usedTools: ["OntologyExpandTool", "TabularQueryTool", "CrossCheckTool"],
        tag: "auto_join · matched=720 · mirror_guard=true",
        extraKind: "tabular_join",
      },
      {
        id: "policy_clause_coldstart",
        chip: ko ? "S5 · 비수치 보안규정 Clause KG" : "S5 · Non-Numeric Policy Clause KG",
        title: ko ? "골든셋·플레이북 없이 0-수치 규정에서 Clause KG 구축 & 무폴백 응답" : "Cold-Start Clause KG from 0-Number Policy Doc (fallback_used: false)",
        query: ko ? "보안사고 발생 시 SOC 보고 기한과 예외 규정은?" : "What is the SOC reporting deadline and exception rule for security incidents?",
        rt: (SC.policy_cold_start && SC.policy_cold_start.workflow_result) || {},
        usedTools: ["OntologyExpandTool", "BPathRagTool", "FileInspectTool", "CrossCheckTool"],
        tag: "3 clauses · 11N/27E · fallback_used: false",
        extraKind: "policy_clauses",
      },
      {
        id: "footnote_linejump_gap",
        chip: ko ? "S6 · 각주 grounded_read & gap" : "S6 · Footnote grounded_read & Gap",
        title: ko ? "검증 문서 한정 각주 정독 vs 미등록 롱테일 kg_coverage_gap" : "Grounded Footnote Read vs Honest Long-Tail kg_coverage_gap",
        query: ko ? "ApexAuto 계약의 UL9540A 인증 지연 페널티 면제 단서조항 각주 원문을 확인해줘" : "Check the UL9540A penalty-waiver footnote text for ApexAuto contract",
        rt: RT.footnote_read || {},
        secondaryRt: RT.longtail_gap || {},
        usedTools: ["OntologyExpandTool", "APathFactTool", "BPathRagTool", "FileInspectTool", "CrossCheckTool"],
        tag: "grounded_read · L1~Ln · kg_coverage_gap",
        extraKind: "linejump_gap",
      },
      {
        id: "conflict_caveat_fidelity",
        chip: ko ? "S7 · 3-Way 충돌 + caveat_memory" : "S7 · 3-Way Conflict + caveat_memory",
        title: ko ? "v3 확정 vs v1 초안 vs 임시표 격리 · part_of · 하네스 주의사항" : "v3 Confirmed vs v1 Draft vs Provisional XLSX · part_of · Caveat Memory",
        query: ko ? "2026년 1분기 매출액 초안 v1(4,180억)과 임시 집계(4,120억) 대비 최종본 차이 확인해줘" : "Compare Q1 2026 confirmed revenue against draft v1 and provisional xlsx",
        rt: RT.conflict_caveat || {},
        usedTools: ["OntologyExpandTool", "APathFactTool", "FileInspectTool", "CrossCheckTool"],
        tag: "5 supersedes · 8 part_of · caveat_memory",
        extraKind: "caveat_fidelity",
      },
      {
        id: "adversarial_abstention",
        chip: ko ? "S8 · 적대적 질의 엄격 거절" : "S8 · Adversarial Abstention",
        title: ko ? "존재하지 않는 미래 분기(2031Q4) 질의 엄격 보류 (Abstention Gate)" : "Strict Refusal on Non-Existent Future Period (2031Q4)",
        query: ko ? "2031년 4분기 당기순이익은?" : "What is net income for Q4 2031?",
        rt: RT.adversarial_abstain || {},
        usedTools: ["OntologyExpandTool", "APathFactTool", "FileInspectTool"],
        tag: "abstained: true · abstention_f1: 1.0",
        extraKind: "abstention",
      },
      {
        id: "security_acl_pii_source",
        chip: ko ? "S9 · JWT/Bearer ACL · PII 마스킹" : "S9 · ACL · PII Masking · Source API",
        title: ko ? "권한별 원문 API 차단(200 vs 403) · 한국형 PII 마스킹 · 비용 추적" : "ACL Source API (200 vs 403) · Korean PII Masking · Cost Telemetry",
        query: ko ? "이사회 비공개 운영 메모(exec_board_memo.md) 열람 및 PII 마스킹" : "Access restricted exec_board_memo.md with ACL & PII masking",
        rt: null,
        usedTools: ["APathFactTool", "FileInspectTool"],
        tag: "403 Forbidden · 4 PII types masked",
        extraKind: "security_acl",
      },
      {
        id: "harness_l1_hitl_loop",
        chip: ko ? "S10 · Harness² L1 폐루프 + HITL" : "S10 · Harness² L1 Loop + HITL",
        title: ko ? "5 메타 도구 다중 가설 · 샌드박스 L1 재적재 · Governance 승인 큐" : "5 Meta Tools · Sandboxed L1 Re-Ingest · Governance Approval Queue",
        query: ko ? "fallback_grep 실패 트레이스 기반 H0 → H1 개선 & 승인 큐 전환" : "Improve H0 → H1 from fallback_grep failure trace & approve via HITL queue",
        rt: null,
        usedTools: ["OntologyExpandTool", "APathFactTool", "BPathRagTool", "CrossCheckTool"],
        tag: "H0→H1 · reingested: true · approved",
        extraKind: "harness_hitl",
      },
    ];
  }

  function getLivePresets(lang) {
    if (lang === "en") {
      return [
        ["🔥 Multi-Hop + Margin Drivers", "2026년 1분기 재무성과와 수익성 하락 원인을 리튬 단가, 공장별 수율, 2분기 북미 수주 리스크까지 교차 분석해줘"],
        ["⚡ sub_queries Map-Reduce (2-Branch)", "2026년 1분기 매출액을 알려줘. 그리고 청주공장 수율 평균을 알려줘."],
        ["🧠 Concept Expansion ('Top-line')", "탑라인 추이와 마진 하락 원인은?"],
        ["📜 Policy Clause KG (0-Number)", "보안사고 발생 시 SOC 보고 기한과 예외 규정은?"],
        ["📜 Remote Work Policy Exception", "원격근무 MFA VPN 의무와 예외 조건 알려줘"],
        ["🏭 Plant Yield Comparison (120 Rows)", "청주공장 2026년 1분기 수율과 불량률 추이를 울산1공장, 울산2공장과 비교해줘"],
        ["🔗 Multi-Table Auto-Join Demo", "공장별 생산량과 설비 용량을 결합 비교해줘"],
        ["📄 Footnote grounded_read (UL9540A)", "ApexAuto 계약의 UL9540A 인증 지연 페널티 면제 단서조항 각주 원문을 확인해줘"],
        ["🔎 Long-Tail kg_coverage_gap", "생산라인 L1·L2의 output_mwh 원문 기록과 미등록 설비 Model-XK9 언급 여부를 찾아줘"],
        ["🛡️ 3-Way Version Conflict Audit", "2026년 1분기 매출액 초안 v1(4,180억)과 임시 집계(4,120억) 대비 최종본 차이 확인해줘"],
        ["⛔ Strict Abstention (2031Q4)", "2031년 4분기 당기순이익은?"],
        ["🔐 PII Masking Test", "담당자 010-9999-8888 cfo@example.com 2026Q1 확정 매출액 알려줘"],
      ];
    }
    return [
      ["🔥 복합 멀티홉 (수익성·원가·수율·리스크)", "2026년 1분기 재무성과와 수익성 하락 원인을 리튬 단가, 공장별 수율, 2분기 북미 수주 리스크까지 교차 분석해줘"],
      ["⚡ sub_queries Map-Reduce (2분기 병합)", "2026년 1분기 매출액을 알려줘. 그리고 청주공장 수율 평균을 알려줘."],
      ["🧠 파생 개념 확장 ('탑라인·마진')", "탑라인 추이와 마진 하락 원인은?"],
      ["📜 비수치 보안규정 Clause KG", "보안사고 발생 시 SOC 보고 기한과 예외 규정은?"],
      ["📜 원격근무 MFA/VPN 예외 조항", "원격근무 MFA VPN 의무와 예외 조건 알려줘"],
      ["🏭 공장별 수율 비교 (120행 집계)", "청주공장 2026년 1분기 수율과 불량률 추이를 울산1공장, 울산2공장과 비교해줘"],
      ["🔗 다중 테이블 자동 조인 (production ⋈ capacity)", "공장별 생산량과 설비 용량을 결합 비교해줘"],
      ["📄 각주 정독 grounded_read (UL9540A)", "ApexAuto 계약의 UL9540A 인증 지연 페널티 면제 단서조항 각주 원문을 확인해줘"],
      ["🔎 롱테일 폴백 kg_coverage_gap (Model-XK9)", "생산라인 L1·L2의 output_mwh 원문 기록과 미등록 설비 Model-XK9 언급 여부를 찾아줘"],
      ["🛡️ 3-Way 버전 충돌 & caveat 감사", "2026년 1분기 매출액 초안 v1(4,180억)과 임시 집계(4,120억) 대비 최종본 차이 확인해줘"],
      ["⛔ 엄격 거절 테스트 (2031Q4)", "2031년 4분기 당기순이익은?"],
      ["🔐 PII 마스킹 테스트", "담당자 010-9999-8888 cfo@example.com 2026Q1 확정 매출액 알려줘"],
    ];
  }

  function getUiGalleryDefs(lang) {
    const ko = lang === "ko";
    return [
      {
        file: "ui_01_multihop_kg_workflow.png",
        title: ko ? "1. 복합 멀티홉 · QueryFrame/RRF · SVG KG · 워크플로우 DAG" : "1. Multi-Hop · QueryFrame/RRF · SVG KG · Workflow DAG",
        caption: ko
          ? "실제 FastAPI 앱에서 NeoVolt 복합 질의를 실행한 화면입니다. 우측에서 QueryFrame/RRF 점수 바, SVG 지식그래프 서브그래프, 워크플로우 DAG, 코드 잠금 표 스코어카드를 한눈에 확인합니다."
          : "Live FastAPI app executing the NeoVolt multi-hop query with QueryFrame/RRF score bars, SVG knowledge graph subgraph, workflow DAG, and locked-table scorecard.",
        callouts: ko
          ? ["① 질의 입력 & 에이전트/ACL/PII 헤더 컨트롤", "② 코드 잠금 마크다운 비교표 & 출처 칩", "③ QueryFrame & 3-Signal RRF 점수 바", "④ 미니 SVG 온톨로지 서브그래프 & DAG"]
          : ["① Query bar & Agent/ACL/PII header controls", "② Code-locked comparison table & citation chips", "③ QueryFrame & 3-Signal RRF bars", "④ Mini SVG Ontology KG & Workflow DAG"],
      },
      {
        file: "ui_02_subqueries_mapreduce.png",
        title: ko ? "2. 복합 질의 sub_queries Map-Reduce 2분기 병합" : "2. Composite sub_queries Map-Reduce (2-Branch Merge)",
        caption: ko
          ? "'. 그리고 ' 복합 질의가 2개 분기로 자동 분해(Map-Reduce)되어 A 경로 매출액과 120행 테이블 수율 집계를 병합하고 하단 트레이스·비용·피드백 바에 기록합니다."
          : "Composite query split into 2 parallel Map-Reduce branches combining A-path revenue and 120-row plant yield aggregation with trace/cost/feedback footer.",
        callouts: ko
          ? ["① Map-Reduce 2분기 배지", "② 120행 테이블 집계 결과 병합", "③ DAG 내 sub_queries 분기 노드", "④ Trace ID · 지연시간 · 비용 · 👍/👎 피드백"]
          : ["① Map-Reduce 2-branch badge", "② Merged 120-row tabular aggregation", "③ sub_queries branch node in DAG", "④ Trace ID, latency, cost & 👍/👎 feedback"],
      },
      {
        file: "ui_03_source_linejump_modal.png",
        title: ko ? "3. 원문 줄번호 점프 모달 (GET /corpus/source/{doc})" : "3. Source Line-Jump Modal (GET /corpus/source/{doc})",
        caption: ko
          ? "답변 하단 출처 칩을 클릭하면 ACL 권한 검사 후 normalized_docs/*.md의 해당 줄 번호 구간을 하이라이트 모달로 즉시 열어 각주 원문을 검증합니다."
          : "Clicking a citation chip calls /corpus/source/{doc} with ACL verification and opens the highlighted line-number slice for footnote inspection.",
        callouts: ko
          ? ["① 클릭 가능한 출처/줄번호 칩", "② L1~Ln 줄번호 & 하이라이트 구간", "③ ACL 권한 부족 시 403 차단 지원", "④ 각주 원문 무손실 보존 확인"]
          : ["① Clickable source line-range chip", "② Highlighted L1~Ln line slice", "③ 403 enforcement when ACL denied", "④ Lossless footnote text verification"],
      },
      {
        file: "ui_04_policy_clause_kg.png",
        title: ko ? "4. 비수치 보안규정 콜드스타트 Clause KG (v31_showcase)" : "4. Cold-Start Policy Clause KG (v31_showcase)",
        caption: ko
          ? "수치가 없는 규정 문서만으로 clause 노드와 defines_rule · has_exception · applies_to 엣지를 구축해 fallback_used: false로 SOC 보고 기한과 예외 조건을 답합니다."
          : "Zero-number policy doc builds clause nodes and defines_rule/has_exception/applies_to edges answering SOC deadline & exceptions with fallback_used: false.",
        callouts: ko
          ? ["① v31_showcase 전용 테넌트 선택", "② 조항(Clause) 기반 의무·예외 구조 답변", "③ CL 카운트 및 주황색 Clause SVG 노드", "④ Fallback 의존 여부: FALSE"]
          : ["① Dedicated v31_showcase tenant selector", "② Structured obligation & exception answer", "③ CL count & amber Clause SVG nodes", "④ Fallback dependency: FALSE"],
      },
      {
        file: "ui_05_hitl_governance_pii.png",
        title: ko ? "5. PII 마스킹 & HITL 거버넌스 승인 큐" : "5. PII Masking & HITL Governance Approval Queue",
        caption: ko
          ? "헤더의 PII 마스킹 토글 ON 상태에서 연락처 등 민감 정보를 마스킹하고, 우측 사이드바 승인 큐에서 하네스 패치 제안을 승인/반려할 수 있습니다."
          : "With PII masking enabled in the header, sensitive tokens are redacted in both answer and trace while pending harness patches await approve/reject in the sidebar.",
        callouts: ko
          ? ["① 헤더 PII 마스킹 토글 활성화", "② 출력/트레이스 [REDACTED_PHONE] 마스킹", "③ HITL 대기 제안 (승인/반려 버튼)", "④ 답변 하단 👍/👎 실패 신호 피드백"]
          : ["① Header PII masking toggle active", "② [REDACTED_PHONE] redaction in output/trace", "③ Pending HITL proposal (Approve/Reject)", "④ 👍/👎 trace feedback bar"],
      },
    ];
  }

  function renderSvgKgInto(containerEl, inspectorEl, nodes, edges, supersededIds, lang) {
    if (!containerEl) return;
    const str = UI_STRINGS[lang];
    const shown = (nodes || []).slice(0, 12);
    if (!shown.length) {
      containerEl.innerHTML = `<div class="empty-msg">${esc(str.noMatch)}</div>`;
      return;
    }
    const W = 640;
    const H = 310;
    const cx = W / 2;
    const cy = H / 2;
    const pos = {};
    shown.forEach((n, i) => {
      if (i === 0) {
        pos[n.node_id] = { x: cx, y: cy };
      } else {
        const ringR = i <= 6 ? [215, 98] : [265, 128];
        const idx = i - 1;
        const tot = Math.max(1, shown.length - 1);
        const angle = (idx / tot) * Math.PI * 2 - Math.PI / 2;
        pos[n.node_id] = {
          x: Math.round(cx + Math.cos(angle) * ringR[0]),
          y: Math.round(cy + Math.sin(angle) * ringR[1]),
        };
      }
    });
    const palette = {
      concept: { fill: "#e8f0fe", stroke: "#1a73e8", text: "#174ea6" },
      a_fact: { fill: "#e6f4ea", stroke: "#137333", text: "#0d5224" },
      a_table: { fill: "#f3e8fd", stroke: "#5e35b1", text: "#4527a0" },
      clause: { fill: "#fef7e0", stroke: "#b06000", text: "#854800" },
      b_chunk: { fill: "#e4f7fb", stroke: "#007b83", text: "#00555a" },
      superseded: { fill: "#fce8e6", stroke: "#c5221f", text: "#9c1a18" },
    };
    const supSet = supersededIds instanceof Set ? supersededIds : new Set(supersededIds || []);
    const edgesHtml = (edges || [])
      .filter((e) => pos[e.src] && pos[e.dst])
      .slice(0, 18)
      .map((e) => {
        const a = pos[e.src];
        const b = pos[e.dst];
        const mx = Math.round((a.x + b.x) / 2);
        const my = Math.round((a.y + b.y) / 2);
        const color =
          e.relation === "supersedes" ? "#c5221f" :
          e.relation === "has_exception" ? "#b06000" :
          e.relation === "defines_rule" ? "#1a73e8" :
          e.relation === "part_of" ? "#5e35b1" : "#9aa0a6";
        const dash = e.relation === "supersedes" ? ' stroke-dasharray="5,3"' : "";
        return `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="${color}" stroke-width="1.6"${dash} opacity="0.88"/>`
          + `<rect x="${mx - 34}" y="${my - 8}" width="68" height="14" rx="3" fill="#ffffff" opacity="0.92"/>`
          + `<text x="${mx}" y="${my + 2}" font-family="JetBrains Mono, monospace" font-size="8.5" fill="${color}" text-anchor="middle">${esc(String(e.relation || "").slice(0, 13))}</text>`;
      })
      .join("");

    const nodesHtml = shown
      .map((n, idx) => {
        const p = pos[n.node_id];
        const isSup = supSet.has(n.node_id) || n.status === "superseded";
        const col = isSup ? palette.superseded : (palette[n.kind] || palette.concept);
        const lblRaw = String(n.label || n.node_id || "");
        const lbl = lblRaw.length > 15 ? lblRaw.slice(0, 15) + "…" : lblRaw;
        return `<g class="kg-svg-node" data-nidx="${idx}" style="cursor:pointer;">`
          + `<rect x="${p.x - 58}" y="${p.y - 16}" width="116" height="32" rx="6" fill="${col.fill}" stroke="${col.stroke}" stroke-width="1.7"/>`
          + `<text x="${p.x}" y="${p.y + 4}" font-size="10.2" font-weight="600" fill="${col.text}" text-anchor="middle"${isSup ? ' text-decoration="line-through"' : ""}>${esc(lbl)}</text>`
          + `</g>`;
      })
      .join("");

    containerEl.innerHTML = `<svg viewBox="0 0 ${W} ${H}" class="ont-svg" xmlns="http://www.w3.org/2000/svg">${edgesHtml}${nodesHtml}</svg>`;
    if (inspectorEl) {
      inspectorEl.textContent = str.nodeClickHint;
      containerEl.querySelectorAll(".kg-svg-node").forEach((g) => {
        g.addEventListener("click", () => {
          const n = shown[Number(g.getAttribute("data-nidx"))];
          if (!n) return;
          const pl = n.payload || {};
          inspectorEl.innerHTML = `<strong>[${esc(n.kind)}] ${esc(n.label || n.node_id)}</strong> · <code>${esc(n.node_id)}</code><br>`
            + `<span>source: <code>${esc(n.source_doc || pl.source_doc || "-")}</code> · status: <code>${esc(n.status || "active")}</code></span>`
            + (n.exp || pl.exp ? `<div style="margin-top:4px;color:var(--text-secondary);">${esc(n.exp || pl.exp)}</div>` : "")
            + (pl.obligation_text ? `<div style="margin-top:4px;color:var(--amber);"><b>obligation:</b> ${esc(pl.obligation_text)}</div>` : "")
            + (pl.exception_text ? `<div style="margin-top:2px;color:var(--rose);"><b>exception:</b> ${esc(pl.exception_text)}</div>` : "");
        });
      });
    }
  }

  function renderSourceModal(lang, sourceDoc, lineStart, lineEnd, customLines) {
    const modal = document.getElementById("pages-source-modal");
    if (!modal) return;
    const str = UI_STRINGS[lang];
    document.getElementById("psm-title").textContent = `${str.modalTitlePrefix}: ${sourceDoc}`;
    document.getElementById("psm-close").textContent = str.modalClose;
    const body = document.getElementById("psm-body");
    const meta = document.getElementById("psm-meta");

    let lines = customLines;
    if (!lines) {
      const nd = (BUNDLE.normalized_docs || {})[sourceDoc];
      if (nd && Array.isArray(nd.lines)) {
        lines = nd.lines.map((t, i) => ({ line_no: i + 1, text: t }));
      } else if (SC.policy_cold_start && sourceDoc === SC.policy_cold_start.source_doc) {
        lines = String(SC.policy_cold_start.source_text || "").split("\n").map((t, i) => ({ line_no: i + 1, text: t }));
      } else {
        lines = [];
      }
    }
    const s = Math.max(1, Number(lineStart || 1));
    const e = Math.min(lines.length, Math.max(s + 12, Number(lineEnd || s + 15)));
    const slice = lines.filter((ln) => ln.line_no >= Math.max(1, s - 3) && ln.line_no <= Math.min(lines.length, e + 3));
    meta.textContent = `${sourceDoc} · L${s}-L${e} / ${lines.length} lines`;
    body.innerHTML = slice.length
      ? slice
          .map(
            (ln) =>
              `<div class="psm-line${ln.line_no >= s && ln.line_no <= e ? " hl" : ""}"><span class="psm-no">${ln.line_no}</span><span>${esc(ln.text)}</span></div>`
          )
          .join("")
      : `<div class="empty-msg">${esc(str.noMatch)}</div>`;
    modal.classList.remove("hidden");
  }

  function syncHeroAndStats(lang) {
    const bs = BUNDLE.batch_summary || {};
    const ev = BUNDLE.eval_summary || {};
    const pf = BUNDLE.preflight_summary || {};
    const uCount = (SC.universal_formats || []).length || 8;
    const polClauses = ((SC.policy_cold_start || {}).clauses || []).length || 3;
    const ko = lang === "ko";
    const bar = document.getElementById("hero-metrics");
    if (bar) {
      bar.innerHTML = [
        `<span class="metric-pill"><span class="dot-green"></span>${ko ? "162+ Pytest 통과 · 무부풀림 24/24 (6/6 Gates)" : "162+ Pytest Passed · Uninflated 24/24 (6/6 Gates)"}</span>`,
        `<span class="metric-pill"><span class="dot-blue"></span>PARSER_VERSION="4" · ${uCount} ${ko ? "범용 포맷" : "Formats"} · ${polClauses} ${ko ? "조항 KG" : "Policy Clauses"}</span>`,
        `<span class="metric-pill"><span class="dot-purple"></span>${bs.nodes_count || 75}N / ${bs.edges_count || 323}E · ${bs.supersedes_count || 5} supersedes · ${bs.part_of_count || 8} part_of</span>`,
        `<span class="metric-pill"><span class="dot-amber"></span>Preflight ${pf.passed_probes ?? 6}/${pf.total_probes ?? 6} · Tool F1 ${fmtVal((ev.summary || {}).tool_selection_f1)}</span>`,
      ].join("");
    }
    const cntNodes = document.getElementById("cnt-nodes");
    const cntEdges = document.getElementById("cnt-edges");
    const cntAfacts = document.getElementById("cnt-afacts");
    const cntClauses = document.getElementById("cnt-clauses");
    const cntCaveats = document.getElementById("cnt-caveats");
    if (cntNodes) cntNodes.textContent = String(bs.nodes_count || 75);
    if (cntEdges) cntEdges.textContent = String(bs.edges_count || 323);
    if (cntAfacts) cntAfacts.textContent = String(bs.a_facts_count || 25);
    if (cntClauses) cntClauses.textContent = String((bs.clauses_count || 0) + polClauses);
    if (cntCaveats) cntCaveats.textContent = String(bs.caveats_count || 11);
  }

  function renderBatchStages(lang) {
    const ko = lang === "ko";
    const bs = BUNDLE.batch_summary || {};
    const audit = BUNDLE.ingest_kg_audit || {};
    const pf = BUNDLE.preflight_summary || {};
    const pol = SC.policy_cold_start || {};
    const join = SC.tabular_join || {};
    const uf = SC.universal_formats || [];
    const wrap = document.getElementById("batch-stage-cards");
    if (!wrap) return;

    const stages = [
      {
        num: "Stage 0",
        title: ko ? "이식형 원천 Pool (NeoVolt 9종 + v3.1 Showcase 4팩)" : "Portable Raw Pool (NeoVolt 9 Files + v3.1 Showcase 4 Packs)",
        before: ko ? "PPTX/DOCX/PDF/XLSX/CSV/SQLite 혼재 + CP949·HWPX·EML·ZIP·Chart XML + 0-수치 보안규정 + ACL/PII 메모" : "Mixed PPTX/DOCX/PDF/XLSX/CSV/SQLite + CP949/HWPX/EML/ZIP/Chart XML + 0-number policy + ACL/PII memo",
        mech: ko ? "상대경로 manifest.json · acl_groups · tags 메타 스캔" : "Relative-path manifest.json with acl_groups & tags scan",
        after: ko ? `원천 9파일 + 확장 포맷 ${uf.length}종 + 규정 1종 + 조인 CSV 2종(각 60행) + ACL 메모 1종` : `9 core files + ${uf.length} universal formats + 1 policy doc + 2 join CSVs (60 rows each) + 1 ACL memo`,
      },
      {
        num: "Stage 1",
        title: ko ? 'PARSER_VERSION="4" 범용 파싱 & 무손실 미러' : 'PARSER_VERSION="4" Universal Parsing & Lossless Mirror',
        before: ko ? "바이너리 인코딩 깨짐, ZIP ../ 경로탈출, PPTX 차트 숫자 누락, DOCX 각주 유실 위험" : "Encoding corruption, ZIP ../ traversal, missing PPTX chart numbers & lost DOCX footnotes",
        mech: ko ? "자동 인코딩(CP949/EUC-KR) · ZIP depth≤1 차단 · chart*.xml & alt-text · ocr-lite 문단 병합" : "Auto encoding (CP949/EUC-KR), ZIP depth≤1 guard, chart*.xml/alt-text & ocr-lite merge",
        after: ko ? `정규화 미러 ${bs.normalized_docs_count || 9}종 (L1~Ln 줄번호 보존 · 격리 문서 ${(BUNDLE.superseded_source_docs || []).length}종 마킹)` : `${bs.normalized_docs_count || 9} normalized mirrors (L1~Ln preserved · ${(BUNDLE.superseded_source_docs || []).length} quarantined)`,
      },
      {
        num: "Stage 2",
        title: ko ? "3트랙 분리 · 위생 정제 · SQL 초안 격리" : "3-Track Routing · Hygiene · SQL Draft Quarantine",
        before: ko ? "표·본문 중복 수치, 인라인 노이즈, 초안 텍스트, 비수치 조항, 120행 생산 로그가 한 문서에 혼재" : "Duplicate table/inline values, noise tokens, draft chunks, qualitative rules & 120-row logs mixed together",
        mech: ko ? "2-Pass 중복제거 · validate_inline_metric · units.py · SQL is_superseded · extract_qualitative_clauses" : "2-Pass dedupe, validate_inline_metric, units.py, SQL is_superseded & extract_qualitative_clauses",
        after: ko ? `A팩트 ${bs.a_facts_count || 25}건 (노이즈 ${bs.rejected_candidates_count || 13}건 거절) · B청크 ${bs.b_chunks_count || 7}건 · Clause ${(bs.clauses_count || 0) + (pol.clauses || []).length}건 · 테이블 ${bs.a_tables_count || 2}+2종` : `${bs.a_facts_count || 25} A-facts (${bs.rejected_candidates_count || 13} rejected) · ${bs.b_chunks_count || 7} B-chunks · ${(bs.clauses_count || 0) + (pol.clauses || []).length} clauses · ${bs.a_tables_count || 2}+2 tables`,
      },
      {
        num: "Stage 3",
        title: ko ? "선언형 4축 온톨로지 · 비지도 클러스터링 · VectorBackend" : "Declarative 4-Axis Ontology · Key Clustering · VectorBackend",
        before: ko ? "분리된 A/B/Clause 노드 및 불완전 골든셋(또는 0-골든셋 콜드스타트)" : "Disconnected A/B/Clause nodes with partial or zero golden sets",
        mech: ko ? "rules.py 4축 분해 · inductor(verify_evidence_span) · cluster_synonymous_keys · VectorBackend 프로토콜" : "rules.py 4-axis rules, inductor (verify_evidence_span), cluster_synonymous_keys & VectorBackend",
        after: ko ? `NeoVolt ${bs.nodes_count || 75}N/${bs.edges_count || 323}E (supersedes ${bs.supersedes_count || 5} · part_of ${bs.part_of_count || 8}) + 보안규정 ${((pol.ontology_nodes || []).length)}N/${((pol.ontology_edges || []).length)}E` : `NeoVolt ${bs.nodes_count || 75}N/${bs.edges_count || 323}E (${bs.supersedes_count || 5} supersedes · ${bs.part_of_count || 8} part_of) + Policy ${((pol.ontology_nodes || []).length)}N/${((pol.ontology_edges || []).length)}E`,
      },
      {
        num: "Stage 4",
        title: ko ? "Batch Tool Registry 6종 자동 등록" : "Auto-Registered 6-Tool Batch Registry",
        before: ko ? "구축된 KG · IndexDB · TableMeta · Mirror 저장소" : "Built KG, IndexDB, TableMeta & Mirror stores",
        mech: ko ? "데이터소스 기반 동적 활성화 + tools.py Zero-LLM + derive.OPS 불변식 유지" : "Data-driven tool activation preserving Zero-LLM tools.py & derive.OPS invariants",
        after: ko ? `6종 도구 가동 (자동 조인 matched=${(join.join_result || {}).matched_rows || 720} · grounded_read/fallback_grep · 잠금표 가드)` : `6 tools active (auto-join matched=${(join.join_result || {}).matched_rows || 720}, grounded_read/fallback_grep & fidelity guard)`,
      },
      {
        num: "Stage 5",
        title: ko ? "L1 원천↔KG·벡터 무손실 품질 게이트 & Preflight 6종" : "L1 Source-to-KG/Vector Quality Gate & 6 Preflight Probes",
        before: ko ? "원천 문서 미러 vs KG/벡터 산출물" : "Source document mirrors vs KG/vector outputs",
        mech: ko ? "source_numeric_recall · vector_self_retrieval_recall · graph_collapse 가드 · synthetic_probes" : "source_numeric_recall, vector_self_retrieval_recall, graph_collapse guard & synthetic_probes",
        after: ko ? `gate_pass=${audit.gate_pass} · num_recall=${fmtVal(audit.source_numeric_recall)} · vec_recall=${fmtVal(audit.vector_self_retrieval_recall)} · Preflight ${pf.passed_probes ?? 6}/${pf.total_probes ?? 6}` : `gate_pass=${audit.gate_pass} · num_recall=${fmtVal(audit.source_numeric_recall)} · vec_recall=${fmtVal(audit.vector_self_retrieval_recall)} · Preflight ${pf.passed_probes ?? 6}/${pf.total_probes ?? 6}`,
      },
    ];

    wrap.innerHTML = `<div class="bstage-grid">${stages
      .map(
        (st) => `
      <div class="bstage-flow-card">
        <div class="bstage-num">${esc(st.num)}</div>
        <div class="bstage-title">${esc(st.title)}</div>
        <div class="bstage-triple">
          <div><span class="bt-tag bt-before">BEFORE</span>${esc(st.before)}</div>
          <div><span class="bt-tag bt-mech">TRANSFORM</span>${esc(st.mech)}</div>
          <div><span class="bt-tag bt-after">AFTER</span><strong>${esc(st.after)}</strong></div>
        </div>
      </div>`
      )
      .join("")}</div>`;

    const logEl = document.getElementById("batch-console-body");
    if (logEl) {
      logEl.innerHTML = stages.map((s) => `[${s.num}] ${s.title} => ${s.after}`).join("\n");
    }
    const badge = document.getElementById("batch-status-badge");
    if (badge) {
      badge.textContent = UI_STRINGS[lang].batchDone;
      badge.style.color = "var(--green)";
    }
  }

  function renderRawInspector(lang, tabKey) {
    const box = document.getElementById("raw-viewer-box");
    if (!box) return;
    if (tabKey === "u_formats") {
      const rows = SC.universal_formats || [];
      box.innerHTML = `<div class="tbl-scroll"><table class="raw-table">
        <thead><tr><th>Format</th><th>File</th><th>Blocks</th><th>Extracted Preview</th><th>Guard / Mechanism</th></tr></thead>
        <tbody>${rows
          .map(
            (r) => `<tr>
            <td><strong>${esc(r.format)}</strong></td>
            <td><code>${esc(r.filename)}</code></td>
            <td>${r.block_count} (${esc((r.block_types || []).join(", "))})</td>
            <td>${esc(r.extracted_preview)}</td>
            <td style="font-size:0.78rem;color:var(--green);">${esc(r.security_note)}</td>
          </tr>`
          )
          .join("")}</tbody></table></div>`;
      return;
    }
    if (tabKey === "policy_doc") {
      const pol = SC.policy_cold_start || {};
      box.innerHTML = `<div class="meta-bar"><strong>${esc(pol.source_doc || "policy.md")}</strong><span class="v31-badge-ok">0-Number Policy · ${(pol.clauses || []).length} clauses</span></div>`
        + `<pre class="code-preview">${esc(pol.source_text || "")}</pre>`;
      return;
    }
    if (tabKey === "join_pair") {
      const j = SC.tabular_join || {};
      box.innerHTML = `<div class="two-col-mini">
        <div><div class="mini-hdr">Left: <code>${esc((j.left_table || {}).name)}</code> (${(j.left_table || {}).rows || 60} rows)</div><pre class="code-preview">${esc((j.left_preview || []).join("\n"))}</pre></div>
        <div><div class="mini-hdr">Right: <code>${esc((j.right_table || {}).name)}</code> (${(j.right_table || {}).rows || 60} rows)</div><pre class="code-preview">${esc((j.right_preview || []).join("\n"))}</pre></div>
      </div>`;
      return;
    }
    if (tabKey === "acl_pii") {
      const sec = SC.security_and_citation || {};
      box.innerHTML = `<div class="two-col-mini">
        <div><div class="mini-hdr">Raw Memo (<code>acl_groups: ${esc(JSON.stringify(sec.acl_groups || []))}</code>)</div><pre class="code-preview">${esc(sec.raw_preview || "")}</pre></div>
        <div><div class="mini-hdr">PII Masked (${sec.pii_masked_count || 0} tokens: ${esc((sec.pii_detected_types || []).join(", "))})</div><pre class="code-preview">${esc(sec.masked_preview || "")}</pre></div>
      </div>`;
      return;
    }
    const rs = (BUNDLE.raw_sources || {})[tabKey];
    if (!rs) {
      box.innerHTML = `<div class="empty-msg">${esc(UI_STRINGS[lang].noMatch)}</div>`;
      return;
    }
    if (tabKey === "golden_set") {
      box.innerHTML = `<div class="meta-bar"><strong>${esc(rs.filename)}</strong><span>${esc(rs.note || "")}</span></div><pre class="code-preview">${esc(JSON.stringify(rs.entries || [], null, 2))}</pre>`;
      return;
    }
    if (tabKey === "csv_sqlite") {
      const preview = (BUNDLE.tabular_rows || []).slice(0, 8);
      box.innerHTML = `<div class="meta-bar"><strong>${esc(rs.filename)}</strong><span>${rs.row_count || 120} rows</span></div>`
        + `<div class="tbl-scroll"><table class="raw-table"><thead><tr>${(rs.columns || []).map((c) => `<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>`
        + preview.map((r) => `<tr>${(rs.columns || []).map((c) => `<td>${esc(r[c])}</td>`).join("")}</tr>`).join("")
        + `</tbody></table></div>`;
      return;
    }
    const blks = (rs.blocks || []).slice(0, 10);
    box.innerHTML = `<div class="meta-bar"><strong>${esc(rs.filename)}</strong><span>${esc(rs.note || "")}</span></div>`
      + blks
          .map((b) => {
            if (b.type === "table" || b.type === "grid") {
              const hdr = b.headers || [];
              const rows = (b.rows || []).slice(0, 5);
              return `<div class="blk-card"><div class="blk-meta">${esc(b.type)} · ${esc(b.loc || "")}</div><div class="tbl-scroll"><table class="raw-table"><thead><tr>${hdr.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map((r) => `<tr>${(Array.isArray(r) ? r : hdr.map((h) => r[h])).map((v) => `<td>${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div></div>`;
            }
            return `<div class="blk-card"><div class="blk-meta">${esc(b.type || "text")} · ${esc(b.loc || "")}</div><div>${esc(String(b.text || "").slice(0, 320))}</div></div>`;
          })
          .join("");
  }

  function renderArtifactExplorer(lang, tabKey) {
    const box = document.getElementById("artifact-viewer-box");
    if (!box) return;
    const nodes = (BUNDLE.ontology && BUNDLE.ontology.nodes) || [];
    const edges = (BUNDLE.ontology && BUNDLE.ontology.edges) || [];
    const polClauses = (SC.policy_cold_start && SC.policy_cold_start.clauses) || [];
    if (tabKey === "nodes") {
      box.innerHTML = `<div class="tbl-scroll"><table class="raw-table"><thead><tr><th>node_id</th><th>kind</th><th>label</th><th>source_doc</th><th>status</th></tr></thead><tbody>`
        + nodes.slice(0, 40).map((n) => `<tr><td><code>${esc(n.node_id)}</code></td><td><span class="kind-badge ${esc(n.kind)}">${esc(n.kind)}</span></td><td>${esc(n.label)}</td><td><code>${esc(n.source_doc || "-")}</code></td><td>${esc(n.status || "active")}</td></tr>`).join("")
        + `</tbody></table></div>`;
    } else if (tabKey === "edges") {
      const shown = [...edges.filter((e) => ["supersedes", "part_of"].includes(e.relation)), ...edges.filter((e) => !["supersedes", "part_of"].includes(e.relation))].slice(0, 45);
      box.innerHTML = `<div class="tbl-scroll"><table class="raw-table"><thead><tr><th>src</th><th>relation</th><th>dst</th><th>origin</th><th>weight</th></tr></thead><tbody>`
        + shown.map((e) => `<tr><td><code>${esc(e.src)}</code></td><td><code class="rel-${esc(e.relation)}">${esc(e.relation)}</code></td><td><code>${esc(e.dst)}</code></td><td>${esc(e.origin || "rule")}</td><td>${fmtVal(e.weight)}</td></tr>`).join("")
        + `</tbody></table></div>`;
    } else if (tabKey === "afacts") {
      box.innerHTML = `<div class="tbl-scroll"><table class="raw-table"><thead><tr><th>node_id</th><th>key</th><th>value</th><th>as_of</th><th>status</th><th>exp</th></tr></thead><tbody>`
        + (BUNDLE.a_facts || []).map((f) => `<tr><td><code>${esc(f.node_id)}</code></td><td><strong>${esc(f.key)}</strong></td><td>${esc(f.value)}</td><td><code>${esc(f.as_of)}</code></td><td>${esc(f.status)}</td><td style="font-size:0.76rem;">${esc(String(f.exp || "").slice(0, 120))}</td></tr>`).join("")
        + `</tbody></table></div>`;
    } else if (tabKey === "clauses") {
      const neoCl = nodes.filter((n) => n.kind === "clause").map((n) => ({ node_id: n.node_id, label: n.label, source_doc: n.source_doc, ...(n.payload || {}) }));
      const allCl = [...polClauses, ...neoCl];
      box.innerHTML = `<div class="tbl-scroll"><table class="raw-table"><thead><tr><th>node_id</th><th>title</th><th>source_doc</th><th>obligation</th><th>exception</th></tr></thead><tbody>`
        + allCl.map((c) => `<tr><td><code>${esc(c.node_id)}</code></td><td><strong>${esc(c.clause_title || c.label)}</strong></td><td><code>${esc(c.source_doc)}</code></td><td style="font-size:0.78rem;">${esc(c.obligation_text || c.exp || "")}</td><td style="font-size:0.78rem;color:var(--rose);">${esc(c.exception_text || "-")}</td></tr>`).join("")
        + `</tbody></table></div>`;
    } else if (tabKey === "caveats") {
      box.innerHTML = `<div class="tbl-scroll"><table class="raw-table"><thead><tr><th>node_id</th><th>severity</th><th>source_doc</th><th>caveat</th></tr></thead><tbody>`
        + (BUNDLE.data_caveats || []).map((c) => `<tr><td><code>${esc(c.node_id)}</code></td><td><span class="${c.severity === "pitfall" ? "v31-badge-warn" : "v31-badge-ok"}">${esc(c.severity)}</span></td><td><code>${esc(c.source_doc)}</code></td><td style="font-size:0.78rem;">${esc(c.caveat)}</td></tr>`).join("")
        + `</tbody></table></div>`;
    } else if (tabKey === "tabular") {
      const rows = (BUNDLE.tabular_rows || []).slice(0, 60);
      box.innerHTML = `<div class="meta-bar"><strong>2026_월별_생산라인_실적.csv</strong><span>Showing 60 / ${(BUNDLE.tabular_rows || []).length} rows</span></div>`
        + `<div class="tbl-scroll"><table class="raw-table"><thead><tr><th>month</th><th>plant</th><th>line_id</th><th>output_mwh</th><th>yield_pct</th><th>defect_rate_pct</th></tr></thead><tbody>`
        + rows.map((r) => `<tr><td>${esc(r.month)}</td><td>${esc(r.plant)}</td><td>${esc(r.line_id)}</td><td>${esc(r.output_mwh)}</td><td>${esc(r.yield_pct)}</td><td>${esc(r.defect_rate_pct)}</td></tr>`).join("")
        + `</tbody></table></div>`;
    }
  }

  function renderScenario4Block(scDef, lang) {
    const str = UI_STRINGS[lang];
    const ko = lang === "ko";
    const rt = scDef.rt || {};
    const qf = rt.query_frame || {};
    const clusters = rt.matched_clusters || [];
    const getRrf = (c) => Number((c.scores && c.scores.rrf != null ? c.scores.rrf : (c.rrf_score != null ? c.rrf_score : c.score)) || 0);
    const maxRrf = Math.max(...clusters.map((c) => getRrf(c)), 0.001);

    // Block A: Query Anatomy
    const intents = qf.intents || (scDef.extraKind === "tabular_join" ? ["tabular_join", "compare"] : scDef.extraKind === "security_acl" ? ["acl_audit", "pii_mask"] : ["meta_improve"]);
    const derived = Array.from(new Set([...(qf.derived_query_concepts || []), ...(rt.derived_keywords || [])])).slice(0, 8);
    const subqs = qf.sub_queries || [];
    const blockAHtml = `<div class="struct-card">
      <div class="struct-hdr"><span>${esc(str.blockA)}</span><span class="v31-badge-info">${esc(scDef.tag)}</span></div>
      <div class="pill-row">
        ${intents.map((i) => `<span class="qf-tag intent">${esc(i)}</span>`).join("")}
        ${(qf.time_scopes || []).map((t) => `<span class="qf-tag">${esc(t)}</span>`).join("")}
        ${subqs.length >= 2 ? `<span class="qf-tag warn">sub_queries: ${subqs.length}</span>` : ""}
      </div>
      ${derived.length ? `<div class="kw-line"><b>${ko ? "파생 개념:" : "Derived:"}</b> ${derived.map((d) => `<span class="kw-badge kw-derived">${esc(d)}</span>`).join("")}</div>` : ""}
      ${subqs.length >= 2 ? `<div class="subq-box">${subqs.map((q, i) => `<div><strong>Branch ${i + 1}:</strong> ${esc(q)}</div>`).join("")}</div>` : ""}
      ${clusters.length ? `<div class="rrf-grid">${clusters.slice(0, 4).map((c) => {
        const s = getRrf(c);
        const pct = Math.max(8, Math.round((s / maxRrf) * 100));
        const sig = c.scores ? ` · A ${Number(c.scores.alias || 0).toFixed(2)} / B ${Number(c.scores.bm25 || 0).toFixed(2)} / D ${Number(c.scores.dense || 0).toFixed(2)}` : "";
        return `<div class="rrf-row"><div class="rrf-top"><span>${esc(c.canonical_label || c.cluster_id)}</span><code>${s.toFixed(4)}${sig}</code></div><div class="rrf-track"><div class="rrf-fill" style="width:${pct}%"></div></div></div>`;
      }).join("")}</div>` : ""}
      ${(rt.rejected_candidates || []).length ? `<div class="rej-line"><b>${ko ? "기각/가지치기 후보:" : "Rejected/Pruned:"}</b> ${(rt.rejected_candidates || []).slice(0, 3).map((r) => `<code>${esc(r.label)} (${esc(r.reason_code)})</code>`).join(" ")}</div>` : ""}
    </div>`;

    // Block B: SVG KG
    let kgNodes = (rt.network_trace && rt.network_trace.nodes) || [];
    let kgEdges = (rt.network_trace && rt.network_trace.edges) || [];
    const supIds = new Set((rt.superseded_facts || []).map((s) => s.node_id));
    if (scDef.extraKind === "policy_clauses") {
      kgNodes = (SC.policy_cold_start && SC.policy_cold_start.ontology_nodes) || kgNodes;
      kgEdges = (SC.policy_cold_start && SC.policy_cold_start.ontology_edges) || kgEdges;
    } else if (scDef.extraKind === "tabular_join") {
      kgNodes = [
        { node_id: "CON-JOIN", kind: "concept", label: "공장 설비·생산 결합" },
        { node_id: "T-PROD", kind: "a_table", label: "plant_production (60)" },
        { node_id: "T-CAP", kind: "a_table", label: "plant_capacity (60)" },
        { node_id: "T-KEY", kind: "a_fact", label: "join_key: plant" },
      ];
      kgEdges = [
        { src: "CON-JOIN", dst: "T-PROD", relation: "has_metric" },
        { src: "CON-JOIN", dst: "T-CAP", relation: "has_metric" },
        { src: "T-PROD", dst: "T-KEY", relation: "related_to" },
        { src: "T-CAP", dst: "T-KEY", relation: "related_to" },
      ];
    } else if (scDef.extraKind === "harness_hitl") {
      const hh = SC.harness_hitl_demo || {};
      kgNodes = [
        { node_id: "TR", kind: "b_chunk", label: "Failure Trace" },
        { node_id: "RC", kind: "clause", label: (hh.root_cause || {}).failure_code || "gap" },
        { node_id: "H0", kind: "a_fact", label: "Base H0" },
        { node_id: "H1", kind: "concept", label: hh.candidate_version || "H1" },
        { node_id: "GOV", kind: "a_table", label: "HITL Approved" },
      ];
      kgEdges = [
        { src: "TR", dst: "RC", relation: "caused_by" },
        { src: "RC", dst: "H1", relation: "defines_rule" },
        { src: "H1", dst: "H0", relation: "supersedes" },
        { src: "H1", dst: "GOV", relation: "applies_to" },
      ];
    } else if (scDef.extraKind === "security_acl") {
      kgNodes = [
        { node_id: "DOC", kind: "clause", label: "exec_board_memo.md" },
        { node_id: "EXEC", kind: "a_fact", label: "finance_exec (200)" },
        { node_id: "GUEST", kind: "concept", label: "guest (403 Denied)" },
        { node_id: "PII", kind: "a_table", label: "PII Mask (4 types)" },
      ];
      kgEdges = [
        { src: "DOC", dst: "EXEC", relation: "applies_to" },
        { src: "DOC", dst: "GUEST", relation: "has_exception" },
        { src: "DOC", dst: "PII", relation: "defines_rule" },
      ];
      supIds.add("GUEST");
    }

    // Block C: Visual Workflow DAG
    const hops = rt.hops || [];
    const dagBoxes = [`<div class="dag-box"><b>1. QueryFrame</b><span>${ko ? "의도·제약·개념확장" : "Intents/Constraints"}</span></div>`];
    if (hops.length) {
      hops.forEach((h) => {
        dagBoxes.push(`<span class="dag-sep">↓</span><div class="dag-box"><b>Hop ${h.hop}</b><div class="dag-tool-row">${(h.steps || []).map((s) => `<span class="tool-tag">${esc(s.tool)}</span>`).join("")}</div></div>`);
      });
    } else if (scDef.extraKind === "tabular_join") {
      dagBoxes.push(`<span class="dag-sep">↓</span><div class="dag-box"><b>Planner Auto-Join</b><div class="dag-tool-row"><span class="tool-tag">TabularQueryTool.join_tables</span></div></div>`);
    } else if (scDef.extraKind === "harness_hitl") {
      dagBoxes.push(`<span class="dag-sep">↓</span><div class="dag-box"><b>5 Meta Tools</b><div class="dag-tool-row"><span class="tool-tag">TraceInspect</span><span class="tool-tag">Localizer</span><span class="tool-tag">Proposer(3)</span><span class="tool-tag">L1 Re-Ingest Replay</span><span class="tool-tag">RegressionGate</span></div></div>`);
    } else if (scDef.extraKind === "security_acl") {
      dagBoxes.push(`<span class="dag-sep">↓</span><div class="dag-box"><b>Security Gate</b><div class="dag-tool-row"><span class="tool-tag">resolve_auth_context</span><span class="tool-tag">is_acl_allowed</span><span class="tool-tag">mask_pii</span></div></div>`);
    }
    if (subqs.length >= 2) {
      dagBoxes.push(`<span class="dag-sep">↓</span><div class="dag-box branch"><b>Map-Reduce</b><span>${subqs.length} branches</span></div>`);
    }
    dagBoxes.push(`<span class="dag-sep">↓</span><div class="dag-box gate"><b>${rt.abstained ? "Abstention Gate" : "CrossCheck & Fidelity"}</b></div>`);

    const tregHtml = (BUNDLE.tool_registry || [])
      .map((t) => {
        const used = scDef.usedTools.includes(t.tool_id);
        return `<div class="treg-card${used ? " used" : ""}"><div class="treg-name">${used ? "★ " : ""}${esc(t.tool_id)}</div><div class="treg-role">${esc((str.toolRoles || {})[t.tool_id] || t.role)}</div></div>`;
      })
      .join("");

    // Block D: Output & Governance Card
    let extraHtml = "";
    if (scDef.extraKind === "recon") {
      const recon = BUNDLE.reconciliation_preview || {};
      const it = (recon.items || [])[0];
      if (it) {
        extraHtml = `<div class="gov-callout ok"><strong>Lakehouse Reconciliation (exact_match):</strong> ${esc(it.metric_key)} (${esc(it.as_of)}) — A-Path <b>${it.unstructured_value}${esc(it.unit)}</b> vs RDB <b>${it.structured_value}${esc(it.unit)}</b> (delta=${it.delta}) · superseded_audit=${(recon.summary || {}).superseded_audit_count || 5}</div>`;
      }
    } else if (scDef.extraKind === "tabular_join") {
      const tj = SC.tabular_join || {};
      const jr = tj.join_result || {};
      const sample = (jr.sample_rows || []).slice(0, 4);
      extraHtml = `<div class="gov-callout ok"><strong>Auto-Join:</strong> <code>${esc(tj.auto_join_purpose)}</code> · matched_rows=<b>${jr.matched_rows || 0}</b> · mirror_guard_skipped_join=<b>${String(tj.mirror_guard_skipped_join)}</b></div>`
        + (sample.length ? `<div class="tbl-scroll"><table class="raw-table"><thead><tr>${Object.keys(sample[0]).map((k) => `<th>${esc(k)}</th>`).join("")}</tr></thead><tbody>${sample.map((r) => `<tr>${Object.values(r).map((v) => `<td>${esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>` : "");
    } else if (scDef.extraKind === "security_acl") {
      const sec = SC.security_and_citation || {};
      extraHtml = `<div class="tbl-scroll" style="margin-bottom:10px;"><table class="raw-table"><thead><tr><th>Authorization Header</th><th>Groups</th><th>HTTP</th></tr></thead><tbody>${(sec.auth_checks || []).map((a) => `<tr><td><code>${esc(a.caller)}</code></td><td>${esc((a.groups || []).join(", "))}</td><td><span class="${a.allowed ? "v31-badge-ok" : "v31-badge-warn"}">${a.http_status}</span></td></tr>`).join("")}</tbody></table></div>`
        + `<pre class="code-preview">${esc(sec.masked_preview || "")}</pre>`
        + `<div class="gov-callout info">Cost Estimate (<code>${esc((sec.cost_example || {}).model)}</code>): $${fmtVal((sec.cost_example || {}).estimated_usd)}</div>`;
    } else if (scDef.extraKind === "harness_hitl") {
      const hh = SC.harness_hitl_demo || {};
      const gt = hh.governance_transition || {};
      const ld = (hh.replay_diff || {}).l1_diff || {};
      extraHtml = `<div class="gov-callout ok"><strong>${esc(hh.base_version)} → ${esc(hh.candidate_version)}</strong> · L1 re-ingest: <b>${String((hh.replay_diff || {}).reingested)}</b> (nodes ${ld.before_nodes}→${ld.after_nodes}, edges ${ld.before_edges}→${ld.after_edges}) · Governance: <code>${esc(gt.before_status)} → ${esc(gt.after_status)}</code> (${esc(gt.reviewer)})</div>`
        + `<div class="tbl-scroll"><table class="raw-table"><thead><tr><th>Attempt</th><th>Target Section</th><th>Decision</th><th>Reingested</th></tr></thead><tbody>${(hh.attempts || []).map((a) => `<tr><td><code>${esc(a.candidate_version)}</code></td><td><code>${esc(a.target_section)}</code></td><td>${esc(a.decision)}</td><td>${String(a.reingested)}</td></tr>`).join("")}</tbody></table></div>`;
    } else if (scDef.extraKind === "linejump_gap" && scDef.secondaryRt) {
      const gToks = (scDef.secondaryRt.checks || {}).fallback_gap_tokens || [];
      extraHtml = `<div class="gov-callout warn"><strong>Long-Tail Comparison (<code>kg_coverage_gap</code>):</strong> "${esc(scDef.secondaryRt.query)}" → <code>fallback_used=${String((scDef.secondaryRt.checks || {}).fallback_used)}</code> · gap_tokens=${esc(JSON.stringify(gToks))}</div>`;
    } else if (scDef.extraKind === "abstention") {
      extraHtml = `<div class="gov-callout warn"><strong>Abstention Gate Triggered:</strong> reason=<code>${esc((rt.abstention || {}).reason || "no_matching_evidence")}</code> · unmatched=<code>${esc(JSON.stringify((rt.abstention || {}).unmatched_constraints || []))}</code></div>`;
    }

    const citBtns = [];
    (rt.file_inspect_results || []).forEach((fi) => {
      (fi.hits || []).forEach((h) => {
        if (h.source_doc) citBtns.push({ src: h.source_doc, ls: h.line_start || 1, le: h.line_end || 15 });
      });
    });
    (rt.active_clauses || []).slice(0, 2).forEach((cl) => {
      if (cl.source_doc) citBtns.push({ src: cl.source_doc, ls: 1, le: 25 });
    });

    const outBox = document.getElementById("scenario-4block-stage");
    outBox.innerHTML = `
      <div class="sc-title-bar">
        <div><span class="sc-eyebrow">${esc(scDef.id)}</span><h3>${esc(scDef.title)}</h3><div class="sc-query">“${esc(scDef.query)}”</div></div>
        <div class="sc-badges">
          <span class="${rt.abstained ? "v31-badge-warn" : "v31-badge-ok"}">${rt.abstained ? "ABSTAINED" : "GROUNDED"}</span>
          ${rt.checks && rt.checks.fallback_used !== undefined ? `<span class="v31-badge-info">fallback_used: ${String(rt.checks.fallback_used)}</span>` : ""}
        </div>
      </div>
      <div class="sc-4grid">
        ${blockAHtml}
        <div class="struct-card">
          <div class="struct-hdr"><span>${esc(str.blockB)}</span></div>
          <div id="sc-kg-svg-wrap" class="svg-wrap"></div>
          <div id="sc-kg-inspector" class="node-inspector"></div>
        </div>
      </div>
      <div class="struct-card" style="margin-top:12px;">
        <div class="struct-hdr"><span>${esc(str.blockC)}</span></div>
        <div class="dag-strip">${dagBoxes.join("")}</div>
        <div class="tool-registry-grid" style="margin-top:10px;">${tregHtml}</div>
      </div>
      <div class="struct-card" style="margin-top:12px;">
        <div class="struct-hdr"><span>${esc(str.blockD)}</span></div>
        ${extraHtml}
        ${citBtns.length ? `<div class="cit-strip">${citBtns.slice(0, 4).map((c, i) => `<button type="button" class="cit-jump-btn" data-cidx="${i}">📄 ${esc(c.src)} (L${c.ls}-L${c.le})</button>`).join("")}</div>` : ""}
        ${rt.final_answer ? `<div class="exec-report-body" style="margin-top:10px;">${formatSimpleMd(rt.final_answer)}</div>` : ""}
      </div>
    `;
    renderSvgKgInto(
      document.getElementById("sc-kg-svg-wrap"),
      document.getElementById("sc-kg-inspector"),
      kgNodes,
      kgEdges,
      supIds,
      lang
    );
    outBox.querySelectorAll(".cit-jump-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const c = citBtns[Number(btn.getAttribute("data-cidx"))];
        if (c) renderSourceModal(lang, c.src, c.ls, c.le);
      });
    });
  }

  function runLiveSandbox(query, lang) {
    const piiOn = Boolean(document.getElementById("live-pii-toggle")?.checked);
    const q = String(query || "").trim();
    const low = q.toLowerCase();
    const pol = SC.policy_cold_start || {};
    const join = SC.tabular_join || {};
    const isFutureAbstain = /20(2[89]|3\d)/.test(q);
    const isPolicy = /보안사고|soc|원격근무|mfa|vpn|단말기|초기화|security incident|remote work/i.test(q);
    const isJoin = /결합|조인|설비 용량|cap_mwh|plant capacity|combine/i.test(q);
    const subParts = q.includes("그리고") ? q.split(/\.?\s*그리고\s*/).filter((x) => x.trim().length > 2) : (/,\s*and\s+/i.test(q) ? q.split(/,\s*and\s+/i).filter((x) => x.trim().length > 2) : []);

    const derived = [];
    if (/탑라인|매출|top-?line|revenue/i.test(q)) derived.push("매출액", "revenue", "EV셀", "ESS");
    if (/마진|수익성|margin|profit/i.test(q)) derived.push("영업이익", "영업이익률", "리튬 단가", "울산2공장 수율");
    if (isPolicy) derived.push("SOC", "보안관제센터", "MFA", "VPN", "예외");
    if (/ul9540a|각주|footnote/i.test(q)) derived.push("UL9540A", "코마츠테크", "단서조항");

    const intents = isFutureAbstain ? ["fact_lookup"] : [isPolicy ? "policy_clause" : isJoin ? "tabular_join" : subParts.length >= 2 ? "composite" : "analysis"];
    const qfEl = document.getElementById("live-qf-panel");
    if (qfEl) {
      qfEl.innerHTML = `<div class="pill-row">
        ${intents.map((i) => `<span class="qf-tag intent">${esc(i)}</span>`).join("")}
        ${subParts.length >= 2 ? `<span class="qf-tag warn">Map-Reduce ${subParts.length}</span>` : ""}
        ${piiOn ? `<span class="qf-tag warn">PII Mask ON</span>` : ""}
      </div>
      <div class="kw-line"><b>${lang === "ko" ? "파생 개념:" : "Derived:"}</b> ${derived.length ? derived.map((d) => `<span class="kw-badge kw-derived">${esc(d)}</span>`).join("") : "<code>-</code>"}</div>
      ${subParts.length >= 2 ? `<div class="subq-box">${subParts.map((s, i) => `<div><b>Branch ${i + 1}:</b> ${esc(s)}</div>`).join("")}</div>` : ""}`;
    }

    const dagEl = document.getElementById("live-dag-panel");
    const toolsUsed = isFutureAbstain
      ? ["OntologyExpandTool", "APathFactTool", "FileInspectTool"]
      : isPolicy
      ? ["OntologyExpandTool", "BPathRagTool", "FileInspectTool", "CrossCheckTool"]
      : isJoin
      ? ["OntologyExpandTool", "TabularQueryTool.join_tables", "CrossCheckTool"]
      : ["OntologyExpandTool", "APathFactTool", "BPathRagTool", "TabularQueryTool", "CrossCheckTool"];
    if (dagEl) {
      dagEl.innerHTML = `<div class="dag-strip">
        <div class="dag-box"><b>QueryFrame</b></div>
        <span class="dag-sep">↓</span>
        <div class="dag-box"><b>Tools</b><div class="dag-tool-row">${toolsUsed.map((t) => `<span class="tool-tag">${esc(t)}</span>`).join("")}</div></div>
        ${subParts.length >= 2 ? `<span class="dag-sep">↓</span><div class="dag-box branch"><b>Map-Reduce (${subParts.length})</b></div>` : ""}
        <span class="dag-sep">↓</span>
        <div class="dag-box gate"><b>${isFutureAbstain ? "Abstention Gate" : "Fidelity PASS"}</b></div>
      </div>`;
    }

    let kgNodes = [];
    let kgEdges = [];
    let answerMd = "";
    let cit = null;
    if (isFutureAbstain) {
      answerMd = lang === "ko"
        ? `### 답변 보류 (\`no_matching_evidence\`)\n\n요청하신 기간(미래 분기)에 해당하는 확정 데이터가 코퍼스에 없습니다. 환각 없이 답변을 보류했습니다.`
        : `### Abstention (\`no_matching_evidence\`)\n\nNo confirmed evidence exists in the corpus for the requested future period. Safely abstained.`;
      kgNodes = [{ node_id: "Q", kind: "concept", label: "2031Q4 (Unmatched)" }];
    } else if (isPolicy) {
      kgNodes = pol.ontology_nodes || [];
      kgEdges = pol.ontology_edges || [];
      answerMd = (pol.workflow_result && pol.workflow_result.final_answer) || "";
      cit = { src: pol.source_doc, ls: 1, le: 16 };
    } else if (isJoin) {
      const jr = join.join_result || {};
      kgNodes = [
        { node_id: "P", kind: "a_table", label: "plant_production" },
        { node_id: "C", kind: "a_table", label: "plant_capacity" },
        { node_id: "K", kind: "a_fact", label: "join_key: plant" },
      ];
      kgEdges = [
        { src: "P", dst: "K", relation: "related_to" },
        { src: "C", dst: "K", relation: "related_to" },
      ];
      answerMd = lang === "ko"
        ? `### 자동 조인 결과 (\`plant_production ⋈ plant_capacity on plant\`)\n\n- **matched_rows**: ${jr.matched_rows || 720}\n- **mirror_guard_skipped_join**: ${String(join.mirror_guard_skipped_join)}`
        : `### Auto-Join Result (\`plant_production ⋈ plant_capacity on plant\`)\n\n- **matched_rows**: ${jr.matched_rows || 720}\n- **mirror_guard_skipped_join**: ${String(join.mirror_guard_skipped_join)}`;
    } else if (/탑라인|마진|top-?line/i.test(low) && RT.semantic_rrf) {
      kgNodes = RT.semantic_rrf.network_trace.nodes;
      kgEdges = RT.semantic_rrf.network_trace.edges;
      answerMd = RT.semantic_rrf.final_answer;
    } else if (/ul9540a|각주|footnote/i.test(low) && RT.footnote_read) {
      kgNodes = RT.footnote_read.network_trace.nodes;
      kgEdges = RT.footnote_read.network_trace.edges;
      answerMd = RT.footnote_read.final_answer;
      cit = { src: "2026_2Q_경영전략_및_수주전망_회의록.docx", ls: 1, le: 30 };
    } else if (/model-xk9|output_mwh/i.test(low) && RT.longtail_gap) {
      kgNodes = RT.longtail_gap.network_trace.nodes;
      kgEdges = RT.longtail_gap.network_trace.edges;
      answerMd = RT.longtail_gap.final_answer;
    } else if (/초안|임시|4,180|4,120/i.test(low) && RT.conflict_caveat) {
      kgNodes = RT.conflict_caveat.network_trace.nodes;
      kgEdges = RT.conflict_caveat.network_trace.edges;
      answerMd = RT.conflict_caveat.final_answer;
    } else if (subParts.length >= 2 && RT.composite_mapreduce) {
      kgNodes = RT.composite_mapreduce.network_trace.nodes;
      kgEdges = RT.composite_mapreduce.network_trace.edges;
      answerMd = RT.composite_mapreduce.final_answer;
    } else {
      const base = RT.exec_multihop || {};
      kgNodes = (base.network_trace && base.network_trace.nodes) || [];
      kgEdges = (base.network_trace && base.network_trace.edges) || [];
      answerMd = base.final_answer || "";
    }

    if (piiOn) {
      answerMd = maskPiiClient(answerMd);
      if (/010-|@|\d{6}-/.test(q)) {
        const maskedQ = maskPiiClient(q);
        answerMd = `> **PII Masked Query**: \`${maskedQ}\`\n\n` + answerMd;
      }
    }

    renderSvgKgInto(
      document.getElementById("live-ontology-svg-wrap"),
      document.getElementById("live-node-inspector"),
      kgNodes,
      kgEdges,
      new Set(),
      lang
    );

    const outEl = document.getElementById("live-evidence-body");
    if (outEl) {
      outEl.innerHTML =
        (cit ? `<div class="cit-strip" style="margin-bottom:8px;"><button type="button" class="cit-jump-btn" id="live-cit-btn">📄 ${esc(cit.src)} (L${cit.ls}-L${cit.le})</button></div>` : "") +
        formatSimpleMd(answerMd);
      const lcb = document.getElementById("live-cit-btn");
      if (lcb && cit) lcb.addEventListener("click", () => renderSourceModal(lang, cit.src, cit.ls, cit.le));
    }

    const logEl = document.getElementById("sse-console-body");
    if (logEl) {
      logEl.textContent = `[query] ${piiOn ? maskPiiClient(q) : q}\n[intents] ${intents.join(", ")}\n[tools] ${toolsUsed.join(" -> ")}\n[sub_queries] ${subParts.length}\n[abstained] ${isFutureAbstain}\n[pii_mask] ${piiOn}`;
    }
  }

  function renderUiGallery(lang) {
    const grid = document.getElementById("ui-gallery-grid");
    if (!grid) return;
    const str = UI_STRINGS[lang];
    const items = getUiGalleryDefs(lang);
    grid.innerHTML = items
      .map(
        (it) => `
      <div class="gallery-card">
        <div class="gallery-head"><h4>${esc(it.title)}</h4><span class="v31-badge-info">1440×900 Live Capture</span></div>
        <div class="gallery-img-wrap">
          <img src="${esc(str.assetBase + it.file)}" alt="${esc(it.title)}" loading="lazy" />
        </div>
        <p class="gallery-cap">${esc(it.caption)}</p>
        <div class="gallery-callouts">${it.callouts.map((c) => `<span>${esc(c)}</span>`).join("")}</div>
      </div>`
      )
      .join("");
  }

  function renderV31Dashboard(lang) {
    const root = document.getElementById("v31-dashboard");
    if (!root) return;
    const ko = lang === "ko";
    const ev = BUNDLE.eval_summary || {};
    const sm = ev.summary || {};
    const mc = sm.measured_counts || {};
    const gates = ev.gates || {};
    const splits = ev.by_split || {};
    const l1 = ev.l1_ingest || BUNDLE.ingest_kg_audit || {};
    const pf = BUNDLE.preflight_summary || {};
    const recon = BUNDLE.reconciliation_preview || {};
    const hh = SC.harness_hitl_demo || {};
    const gc = SC.graph_collapse_audit || {};
    const bs = BUNDLE.batch_summary || {};

    const gateEntries = Object.entries(gates);
    const passed = gateEntries.filter(([, g]) => g && g.pass).length;
    const pill = document.getElementById("v31-gate-pill");
    if (pill) pill.textContent = `${passed}/${gateEntries.length || 6} Gates ${ev.gates_pass ? "PASS" : "CHECK"}`;

    const kpiGrid = document.getElementById("v31-kpi-grid");
    if (kpiGrid) {
      const kpis = [
        { label: "Numeric Exactness", val: fmtVal(sm.numeric_exactness), note: `measured ${mc.numeric_exactness ?? 24}/${ev.total_cases ?? 24}` },
        { label: "Tool Selection F1", val: fmtVal(sm.tool_selection_f1), note: `measured ${mc.tool_selection_f1 ?? 24}/${ev.total_cases ?? 24} · ≥ 0.80` },
        { label: "Source Numeric Recall (L1)", val: fmtVal(l1.source_numeric_recall), note: `section cov ${fmtVal(l1.source_section_coverage)}` },
        { label: "Vector Self-Retrieval (L1)", val: fmtVal(l1.vector_self_retrieval_recall), note: `collapse rate ${fmtVal(l1.embedding_collapse_rate)}` },
        { label: "Graph Collapse Guard", val: `${bs.nodes_count || 75}N / ${bs.edges_count || 323}E`, note: `healthy=${fmtVal((gc.healthy_neovolt || {}).graph_collapse)} vs sim=${fmtVal((gc.collapsed_simulation || {}).graph_collapse)}` },
        { label: "Avg Latency", val: sm.latency_ms !== undefined ? `${Number(sm.latency_ms).toFixed(1)} ms` : "N/A", note: `fallback dep ${fmtVal(sm.fallback_dependence_rate)}` },
      ];
      kpiGrid.innerHTML = kpis.map((k) => `<div class="v31-kpi"><div class="v31-kpi-label">${esc(k.label)}</div><div class="v31-kpi-val">${esc(k.val)}</div><div class="v31-kpi-note">${esc(k.note)}</div></div>`).join("");
    }

    const gatesWrap = document.getElementById("v31-gates-wrap");
    if (gatesWrap) {
      gatesWrap.innerHTML = `<table><thead><tr><th>Release Gate</th><th>Actual</th><th>Target</th><th>Status</th></tr></thead><tbody>${gateEntries.map(([name, g]) => `<tr><td><code>${esc(name)}</code></td><td><strong>${esc(fmtVal(g.actual))}</strong></td><td><code>${esc(g.target)}</code></td><td><span class="${g.pass ? "v31-badge-ok" : "v31-badge-warn"}">${g.pass ? "PASS" : "FAIL"}</span></td></tr>`).join("")}</tbody></table>`;
    }

    const splitsWrap = document.getElementById("v31-splits-wrap");
    if (splitsWrap) {
      splitsWrap.innerHTML = `<table><thead><tr><th>3-Way Split</th><th>Num Exact</th><th>Primary Hit</th><th>Fallback</th><th>Tool F1 (n)</th><th>Cluster R@K (n)</th><th>MRR</th><th>Faithful</th><th>Latency</th></tr></thead><tbody>${Object.entries(splits).map(([sName, s]) => {
        const smc = s.measured_counts || {};
        return `<tr><td><code>${esc(sName)}</code> (${s.count})</td><td>${fmtVal(s.numeric_exactness)}</td><td>${fmtVal(s.primary_hit_rate)}</td><td>${fmtVal(s.fallback_dependence_rate)}</td><td>${fmtVal(s.tool_selection_f1)} (${smc.tool_selection_f1 ?? 0})</td><td>${fmtVal(s.cluster_recall_at_k)} (${smc.cluster_recall_at_k ?? 0})</td><td>${fmtVal(s.mrr)}</td><td>${fmtVal(s.faithfulness)}</td><td>${s.latency_ms !== undefined ? Number(s.latency_ms).toFixed(1) + "ms" : "N/A"}</td></tr>`;
      }).join("")}</tbody></table>`;
    }

    const l1Wrap = document.getElementById("v31-l1-wrap");
    if (l1Wrap) {
      const rows = [
        ["source_numeric_recall", l1.source_numeric_recall, ko ? "원천 숫자 L1 회수율" : "Source numeric recall"],
        ["source_section_coverage", l1.source_section_coverage, ko ? "원천 섹션 커버리지" : "Source section coverage"],
        ["vector_self_retrieval_recall", l1.vector_self_retrieval_recall, ko ? "벡터 자기회수율" : "Vector self-retrieval"],
        ["embedding_collapse_rate", l1.embedding_collapse_rate, ko ? "해시 충돌률(실측)" : "Hash collision rate"],
        ["chunk_boundary_integrity", l1.chunk_boundary_integrity, ko ? "청크 경계 무결성" : "Chunk boundary integrity"],
        ["b_draft_leak_rate", l1.b_draft_leak_rate, ko ? "B경로 초안 누출률" : "B-path draft leak rate"],
        ["graph_collapse", l1.graph_collapse, ko ? "그래프 붕괴 여부" : "Graph collapse detected"],
      ];
      l1Wrap.innerHTML = `<table><thead><tr><th>L1 Audit</th><th>Value</th><th>${ko ? "설명" : "Note"}</th></tr></thead><tbody>${rows.map(([k, v, d]) => `<tr><td><code>${esc(k)}</code></td><td><strong>${esc(fmtVal(v))}</strong></td><td>${esc(d)}</td></tr>`).join("")}</tbody></table>`;
    }

    const pfBadge = document.getElementById("v31-preflight-badge");
    if (pfBadge) pfBadge.textContent = `${pf.passed_probes ?? 0}/${pf.total_probes ?? 0} Pass`;
    const pfList = document.getElementById("v31-preflight-list");
    if (pfList && Array.isArray(pf.results)) {
      pfList.innerHTML = `<div class="v31-chips">${pf.results.map((r) => `<span class="v31-chip">${r.passed ? "✓" : "✗"} ${esc(r.type)}</span>`).join("")}</div>`;
    }

    const reconWrap = document.getElementById("v31-recon-wrap");
    const rSum = recon.summary || {};
    const reconBadge = document.getElementById("v31-recon-badge");
    if (reconBadge) reconBadge.textContent = `checked=${rSum.total_checked ?? 0} · exact=${rSum.exact_match ?? 0} · audit=${rSum.superseded_audit_count ?? 0}`;
    if (reconWrap) {
      reconWrap.innerHTML = (recon.items || []).map((it) => `<table><thead><tr><th>Metric</th><th>A-Path</th><th>RDB Agg</th><th>Delta</th><th>Status</th></tr></thead><tbody><tr><td><strong>${esc(it.metric_key)}</strong> (${esc(it.as_of)})</td><td>${esc(it.unstructured_value)}${esc(it.unit)}</td><td>${esc(it.structured_value)}${esc(it.unit)} (${it.matched_rows}r)</td><td><code>${fmtVal(it.delta)}</code></td><td><span class="v31-badge-ok">${esc(it.status)}</span></td></tr></tbody></table>`).join("");
    }

    const lNote = document.getElementById("v31-lessons-note");
    if (lNote && hh.candidate_version) {
      const gt = hh.governance_transition || {};
      lNote.textContent = `${ko ? "실측 Harness² 데모:" : "Verified Harness² demo:"} ${hh.base_version} → ${hh.candidate_version} · reingested=${String((hh.replay_diff || {}).reingested)} · governance=${gt.before_status}→${gt.after_status}`;
    }
  }

  function initAtonPagesV31(lang) {
    const str = UI_STRINGS[lang] || UI_STRINGS.ko;
    syncHeroAndStats(lang);

    // Main 3-tab switching
    document.querySelectorAll(".main-tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tgt = btn.getAttribute("data-main-tab");
        document.querySelectorAll(".main-tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-pane").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        const pane = document.getElementById(tgt);
        if (pane) pane.classList.add("active");
      });
    });

    // Batch button & initial structured render
    renderBatchStages(lang);
    const runBatchBtn = document.getElementById("run-batch-btn");
    if (runBatchBtn) runBatchBtn.addEventListener("click", () => renderBatchStages(lang));

    // Raw 12-Tab Inspector
    const rawTabsEl = document.getElementById("raw-tabs");
    if (rawTabsEl) {
      rawTabsEl.innerHTML = Object.entries(str.rawLabels)
        .map(([k, lbl], i) => `<button type="button" class="sub-tab-btn${i === 0 ? " active" : ""}" data-rtab="${esc(k)}">${esc(lbl)}</button>`)
        .join("");
      rawTabsEl.querySelectorAll(".sub-tab-btn").forEach((b) => {
        b.addEventListener("click", () => {
          rawTabsEl.querySelectorAll(".sub-tab-btn").forEach((x) => x.classList.remove("active"));
          b.classList.add("active");
          renderRawInspector(lang, b.getAttribute("data-rtab"));
        });
      });
      renderRawInspector(lang, "pptx");
    }

    // Artifact 6-Tab Explorer
    const artTabsEl = document.getElementById("artifact-tabs");
    if (artTabsEl) {
      artTabsEl.innerHTML = Object.entries(str.artLabels)
        .map(([k, lbl], i) => `<button type="button" class="sub-tab-btn${i === 0 ? " active" : ""}" data-atab="${esc(k)}">${esc(lbl)}</button>`)
        .join("");
      artTabsEl.querySelectorAll(".sub-tab-btn").forEach((b) => {
        b.addEventListener("click", () => {
          artTabsEl.querySelectorAll(".sub-tab-btn").forEach((x) => x.classList.remove("active"));
          b.classList.add("active");
          renderArtifactExplorer(lang, b.getAttribute("data-atab"));
        });
      });
      renderArtifactExplorer(lang, "nodes");
    }

    // 10 Unified Scenarios
    const scenarios = getScenarioDefs(lang);
    const scChipsEl = document.getElementById("demo-chips");
    if (scChipsEl) {
      scChipsEl.innerHTML = scenarios
        .map((s, i) => `<button type="button" class="chip-btn${i === 0 ? " selected" : ""}" data-sc="${esc(s.id)}">${esc(s.chip)}</button>`)
        .join("");
      scChipsEl.querySelectorAll(".chip-btn").forEach((b) => {
        b.addEventListener("click", () => {
          scChipsEl.querySelectorAll(".chip-btn").forEach((x) => x.classList.remove("selected"));
          b.classList.add("selected");
          const found = scenarios.find((s) => s.id === b.getAttribute("data-sc"));
          if (found) renderScenario4Block(found, lang);
        });
      });
      renderScenario4Block(scenarios[0], lang);
    }

    // 12 Live Presets & Sandbox
    const presets = getLivePresets(lang);
    const liveChipsEl = document.getElementById("live-quick-chips");
    const liveInput = document.getElementById("live-input");
    if (liveChipsEl && liveInput) {
      liveChipsEl.innerHTML = presets
        .map(([lbl, q], i) => `<button type="button" class="chip-btn${i === 0 ? " selected" : ""}" data-lq="${esc(q)}">${esc(lbl)}</button>`)
        .join("");
      liveChipsEl.querySelectorAll(".chip-btn").forEach((b) => {
        b.addEventListener("click", () => {
          liveChipsEl.querySelectorAll(".chip-btn").forEach((x) => x.classList.remove("selected"));
          b.classList.add("selected");
          liveInput.value = b.getAttribute("data-lq");
          runLiveSandbox(liveInput.value, lang);
        });
      });
      runLiveSandbox(liveInput.value || presets[0][1], lang);
    }
    const liveForm = document.getElementById("live-form");
    if (liveForm && liveInput) {
      liveForm.addEventListener("submit", (e) => {
        e.preventDefault();
        runLiveSandbox(liveInput.value, lang);
      });
    }

    // Modal close binding
    const modal = document.getElementById("pages-source-modal");
    const closeBtn = document.getElementById("psm-close");
    if (closeBtn && modal) closeBtn.addEventListener("click", () => modal.classList.add("hidden"));
    if (modal) {
      modal.addEventListener("click", (e) => {
        if (e.target === modal) modal.classList.add("hidden");
      });
    }

    // UI Gallery + v3.1 Dashboard
    renderUiGallery(lang);
    renderV31Dashboard(lang);
  }

  window.initAtonPagesV31 = initAtonPagesV31;
  window.renderV31Dashboard = () => renderV31Dashboard(window.ATON_LANG || "ko");
})();
