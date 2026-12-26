// ATON-RAG v3.1 Frontend App Controller (QueryFrame/RRF + SVG KG + Workflow DAG + Citations + Feedback + HITL)
const STAGES_ORDER = ["accepted", "prepare", "plan", "extract", "derive", "synthesize", "check", "done"];

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("chat-form");
  const input = document.getElementById("query-input");
  const container = document.getElementById("messages-container");
  const agentSelect = document.getElementById("agent-select");
  const aclInput = document.getElementById("acl-groups-input");
  const piiToggle = document.getElementById("mask-pii-toggle");
  const newSessionBtn = document.getElementById("new-session-btn");
  const timeline = document.getElementById("timeline-tracker");
  const stageBadge = document.getElementById("current-stage-badge");
  const scorecardContent = document.getElementById("scorecard-content");
  const warningsContent = document.getElementById("warnings-content");
  const expansionContent = document.getElementById("expansion-content");
  const ontologyContent = document.getElementById("ontology-content");
  const hopsContent = document.getElementById("hops-content");
  const governanceContent = document.getElementById("governance-content");
  const governanceRefreshBtn = document.getElementById("governance-refresh-btn");

  const sourceModal = document.getElementById("source-modal");
  const sourceModalTitle = document.getElementById("source-modal-title");
  const sourceModalMeta = document.getElementById("source-modal-meta");
  const sourceModalBody = document.getElementById("source-modal-body");
  const sourceModalClose = document.getElementById("source-modal-close");

  let sessionId = `sess_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
  const renderedHops = [];

  function buildAuthHeaders() {
    const headers = { "Content-Type": "application/json" };
    const rawAcl = (aclInput ? aclInput.value : "").trim();
    if (rawAcl) {
      headers.Authorization = `Bearer group:${rawAcl}`;
    }
    return headers;
  }

  function closeSourceModal() {
    if (sourceModal) sourceModal.classList.add("hidden");
  }

  if (sourceModalClose) sourceModalClose.addEventListener("click", closeSourceModal);
  if (sourceModal) {
    sourceModal.addEventListener("click", (e) => {
      if (e.target === sourceModal) closeSourceModal();
    });
  }

  if (newSessionBtn) {
    newSessionBtn.addEventListener("click", () => {
      sessionId = `sess_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
      appendMessage("assistant", `새 멀티턴 세션이 시작되었습니다 (${sessionId}).`);
    });
  }

  if (governanceRefreshBtn) {
    governanceRefreshBtn.addEventListener("click", () => loadGovernanceProposals(agentSelect.value));
  }
  if (agentSelect) {
    agentSelect.addEventListener("change", () => loadGovernanceProposals(agentSelect.value));
  }

  document.querySelectorAll(".prompt-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      const targetAgent = chip.getAttribute("data-agent");
      if (targetAgent && agentSelect) {
        agentSelect.value = targetAgent;
        loadGovernanceProposals(targetAgent);
      }
      input.value = chip.getAttribute("data-prompt");
      input.focus();
    });
  });

  loadGovernanceProposals(agentSelect ? agentSelect.value : "neovolt");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const query = input.value.trim();
    if (!query) return;

    input.value = "";
    appendMessage("user", query);

    renderedHops.length = 0;
    if (expansionContent) expansionContent.innerHTML = "<p class='empty-hint'>QueryFrame &amp; RRF 분석 중...</p>";
    if (ontologyContent) ontologyContent.innerHTML = "<p class='empty-hint'>온톨로지 서브그래프 생성 중...</p>";
    if (hopsContent) hopsContent.innerHTML = "<p class='empty-hint'>워크플로우 DAG 구성 중...</p>";

    const assistantBubble = appendMessage("assistant", "분석을 준비 중입니다...");
    timeline.classList.remove("hidden");
    updateStage("accepted");

    try {
      await streamChat(query, agentSelect.value, assistantBubble);
    } catch (err) {
      assistantBubble.innerText = "요청 처리 중 오류가 발생했습니다: " + err.message;
    }
  });

  function updateStage(currentStage) {
    stageBadge.innerText = currentStage;
    const stageIdx = STAGES_ORDER.indexOf(currentStage);

    document.querySelectorAll(".stage-step").forEach((el) => {
      const s = el.getAttribute("data-stage");
      const idx = STAGES_ORDER.indexOf(s);
      el.classList.remove("active", "completed");

      if (idx < stageIdx) {
        el.classList.add("completed");
      } else if (idx === stageIdx) {
        el.classList.add("active");
      }
    });
  }

  function appendMessage(role, text) {
    const div = document.createElement("div");
    div.className = `message ${role}`;
    div.innerText = text;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
    return div;
  }

  async function streamChat(message, agentId, bubbleEl) {
    const res = await fetch("/chat/stream", {
      method: "POST",
      headers: buildAuthHeaders(),
      body: JSON.stringify({
        message,
        agent_id: agentId,
        session_id: sessionId,
        mask_pii: Boolean(piiToggle && piiToggle.checked),
      }),
    });

    if (!res.ok) {
      throw new Error(`Server returned ${res.status}`);
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";
    let accumulatedTokens = "";
    let isFirstToken = true;

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop();

      let currentEvent = "message";

      for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();
        if (line.startsWith("event:")) {
          currentEvent = line.replace("event:", "").trim();
        } else if (line.startsWith("data:")) {
          const dataStr = line.replace("data:", "").trim();
          if (!dataStr) continue;

          try {
            const data = JSON.parse(dataStr);

            if (currentEvent === "status") {
              if (data.stage) updateStage(data.stage);
            } else if (currentEvent === "query_frame") {
              renderQueryFrameAndRrf(data, [], [], []);
            } else if (currentEvent === "keyword_expand") {
              renderQueryFrameAndRrf({}, data.query_keywords || [], data.derived_keywords || [], []);
            } else if (currentEvent === "ontology_network") {
              renderOntologyNetwork(data, [], []);
            } else if (currentEvent === "hop_result") {
              renderedHops.push(data);
              renderWorkflowDag(renderedHops, null, 0);
            } else if (currentEvent === "token") {
              if (isFirstToken) {
                bubbleEl.innerHTML = "";
                isFirstToken = false;
              }
              accumulatedTokens += data.token || "";
              bubbleEl.innerHTML = formatMarkdown(accumulatedTokens);
              container.scrollTop = container.scrollHeight;
            } else if (currentEvent === "done") {
              updateStage("done");
              if (data.final_answer) {
                bubbleEl.innerHTML = formatMarkdown(data.final_answer);
              }
              attachMessageFooter(bubbleEl, agentId, data);
              renderQueryFrameAndRrf(
                data.query_frame || {},
                data.query_keywords || [],
                data.derived_keywords || [],
                data.matched_clusters || []
              );
              renderOntologyNetwork(
                data.network_trace || {},
                data.superseded_facts || [],
                data.active_clauses || []
              );
              renderWorkflowDag(
                data.hops || renderedHops,
                data.fidelity_report || null,
                Number(data.sub_query_count || 0),
                Boolean(data.abstained)
              );
              renderScorecard(data.scorecard, data);
              renderWarnings(data.warnings);
            } else if (currentEvent === "error") {
              bubbleEl.innerHTML = `<span style="color: var(--accent-rose);">오류 발생: ${escapeHtml(data.error || "알 수 없는 오류")}</span>`;
            }
          } catch (e) {
            console.error("Failed to parse SSE payload", line, e);
          }
        }
      }
    }
  }

  function renderQueryFrameAndRrf(qf, queryKeywords, derivedKeywords, matchedClusters) {
    if (!expansionContent) return;
    const intents = qf.intents || [];
    const timeScopes = qf.time_scopes || [];
    const derivedConcepts = qf.derived_query_concepts || [];
    const subQueries = qf.sub_queries || [];

    const hasAnything =
      intents.length || timeScopes.length || derivedConcepts.length || subQueries.length ||
      (queryKeywords || []).length || (derivedKeywords || []).length || (matchedClusters || []).length;
    if (!hasAnything) {
      expansionContent.innerHTML = "<p class='empty-hint'>v1 고정 파이프라인 모드 (QueryFrame 미사용)</p>";
      return;
    }

    const intentHtml = intents.map((it) => `<span class="qf-pill intent">${escapeHtml(it)}</span>`).join("");
    const tsHtml = timeScopes.map((t) => `<span class="qf-pill">${escapeHtml(t)}</span>`).join("");
    const subqBadge = subQueries.length >= 2
      ? `<span class="qf-pill subq">Map-Reduce ${subQueries.length}분기</span>`
      : "";
    const qTags = (queryKeywords || []).slice(0, 5).map((k) => `<span class="kw-chip kw-core">${escapeHtml(k)}</span>`).join("");
    const dPool = Array.from(new Set([...(derivedConcepts || []), ...(derivedKeywords || [])])).slice(0, 6);
    const dTags = dPool.map((k) => `<span class="kw-chip kw-derived">${escapeHtml(k)}</span>`).join("");

    let rrfHtml = "";
    if (matchedClusters && matchedClusters.length > 0) {
      const top = matchedClusters.slice(0, 4);
      const getRrf = (c) => Number((c.scores && c.scores.rrf != null ? c.scores.rrf : (c.rrf_score != null ? c.rrf_score : c.score)) || 0);
      const maxScore = Math.max(...top.map((c) => getRrf(c)), 0.001);
      rrfHtml = `<div class="rrf-list">${top.map((c) => {
        const sc = getRrf(c);
        const pct = Math.max(8, Math.min(100, Math.round((sc / maxScore) * 100)));
        const label = c.canonical_label || c.label || c.cluster_id || "";
        const sig = c.scores ? `A:${Number(c.scores.alias || 0).toFixed(2)} · B:${Number(c.scores.bm25 || 0).toFixed(2)} · D:${Number(c.scores.dense || 0).toFixed(2)}` : "";
        return `<div class="rrf-item">
          <div class="rrf-head"><span>${escapeHtml(label)}</span><strong>${sc.toFixed(4)}</strong></div>
          <div class="rrf-bar-track"><div class="rrf-bar-fill" style="width:${pct}%"></div></div>
          ${sig ? `<div style="font-size:0.64rem;color:var(--text-secondary);margin-top:2px;">${sig}</div>` : ""}
        </div>`;
      }).join("")}</div>`;
    }

    expansionContent.innerHTML = `
      <div class="qf-row">${intentHtml}${tsHtml}${subqBadge}</div>
      ${qTags ? `<div class="kw-group"><span class="kw-title">핵심:</span> ${qTags}</div>` : ""}
      ${dTags ? `<div class="kw-group"><span class="kw-title">파생:</span> ${dTags}</div>` : ""}
      ${rrfHtml}
    `;
  }

  function renderMiniSvgKg(nodes, edges, supersededIds) {
    const shown = nodes.slice(0, 10);
    if (shown.length === 0) return "";
    const w = 360;
    const h = 190;
    const cx = w / 2;
    const cy = h / 2;
    const pos = {};
    shown.forEach((n, idx) => {
      if (idx === 0) {
        pos[n.node_id] = { x: cx, y: cy };
      } else {
        const angle = ((idx - 1) / Math.max(1, shown.length - 1)) * Math.PI * 2 - Math.PI / 2;
        const rx = 132;
        const ry = 66;
        pos[n.node_id] = { x: Math.round(cx + Math.cos(angle) * rx), y: Math.round(cy + Math.sin(angle) * ry) };
      }
    });

    const colorMap = {
      concept: "#38bdf8",
      a_fact: "#10b981",
      a_table: "#a78bfa",
      clause: "#f59e0b",
      b_chunk: "#06b6d4",
      superseded: "#f43f5e",
    };

    const shortRel = (r) => {
      const s = String(r || "");
      if (s === "derived_from") return "derived";
      if (s === "has_exception") return "exception";
      if (s === "supersedes") return "supersedes";
      if (s === "caused_by") return "cause";
      return s.slice(0, 10);
    };
    const visEdges = edges.filter((e) => pos[e.src] && pos[e.dst]).slice(0, 14);
    const edgeSvg = visEdges
      .map((e, idx) => {
        const p1 = pos[e.src];
        const p2 = pos[e.dst];
        const mx = Math.round((p1.x + p2.x) / 2);
        const my = Math.round((p1.y + p2.y) / 2);
        const stroke = e.relation === "supersedes" ? "#f43f5e" : (e.relation === "has_exception" ? "#f59e0b" : "#475569");
        const dash = e.relation === "supersedes" ? ' stroke-dasharray="3,2"' : "";
        const showLbl = e.relation !== "derived_from" || idx < 4;
        return `<line x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}" stroke="${stroke}" stroke-width="1.3"${dash}/>`
          + (showLbl ? `<text x="${mx}" y="${my - 2}" fill="#94a3b8" font-size="6.8" text-anchor="middle">${escapeHtml(shortRel(e.relation))}</text>` : "");
      })
      .join("");

    const nodeSvg = shown.map((n) => {
      const p = pos[n.node_id];
      const isSup = supersededIds.has(n.node_id);
      const col = isSup ? colorMap.superseded : (colorMap[n.kind] || "#94a3b8");
      const rawLabel = String(n.label || n.node_id || "");
      const lbl = rawLabel.length > 10 ? rawLabel.slice(0, 10) + "…" : rawLabel;
      return `<g>`
        + `<rect x="${p.x - 42}" y="${p.y - 12}" width="84" height="24" rx="5" fill="#0f172a" stroke="${col}" stroke-width="1.6"/>`
        + `<text x="${p.x}" y="${p.y + 3}" fill="#f1f5f9" font-size="8.2" text-anchor="middle"${isSup ? ' text-decoration="line-through"' : ""}>${escapeHtml(lbl)}</text>`
        + `</g>`;
    }).join("");

    return `<div class="mini-kg-wrap">
      <svg class="mini-kg-svg" viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">${edgeSvg}${nodeSvg}</svg>
      <div class="kg-legend">
        <span style="color:#38bdf8;">● concept</span>
        <span style="color:#10b981;">● a_fact</span>
        <span style="color:#f59e0b;">● clause</span>
        <span style="color:#a78bfa;">● a_table</span>
        <span style="color:#06b6d4;">● b_chunk</span>
        <span style="color:#f43f5e;">● superseded</span>
      </div>
    </div>`;
  }

  function renderOntologyNetwork(trace, superseded, activeClauses) {
    if (!ontologyContent) return;
    const nodes = trace.nodes || [];
    const edges = trace.edges || [];
    if (nodes.length === 0 && (!activeClauses || activeClauses.length === 0)) {
      ontologyContent.innerHTML = "<p class='empty-hint'>온톨로지 네트워크 데이터 없음</p>";
      return;
    }
    const counts = { concept: 0, a_fact: 0, a_table: 0, clause: 0, b_chunk: 0 };
    nodes.forEach((n) => {
      if (counts[n.kind] !== undefined) counts[n.kind] += 1;
    });
    const supIds = new Set((superseded || []).map((s) => s.node_id).filter(Boolean));
    const svgHtml = renderMiniSvgKg(nodes, edges, supIds);

    let supHtml = "";
    if (superseded && superseded.length > 0) {
      supHtml = `<div class="superseded-box">격리(supersedes): ${superseded.slice(0, 3).map((s) => `${escapeHtml(s.key)}=${escapeHtml(s.value)}`).join(", ")}</div>`;
    }

    const edgeItems = edges.slice(0, 4).map((e) =>
      `<li><code>${escapeHtml(e.relation)}</code>: ${escapeHtml(String(e.src).slice(0, 12))} → ${escapeHtml(String(e.dst).slice(0, 12))}</li>`
    ).join("");

    ontologyContent.innerHTML = `
      <div class="ont-stats">
        <span>C:<strong>${counts.concept}</strong></span>
        <span>A:<strong>${counts.a_fact}</strong></span>
        <span>T:<strong>${counts.a_table}</strong></span>
        <span>CL:<strong>${Math.max(counts.clause, (activeClauses || []).length)}</strong></span>
        <span>B:<strong>${counts.b_chunk}</strong></span>
      </div>
      ${svgHtml}
      ${supHtml}
      <ul class="ont-edge-list">${edgeItems}</ul>
    `;
  }

  function renderWorkflowDag(hops, fidelityReport, subQueryCount, abstained) {
    if (!hopsContent) return;
    if (!hops || hops.length === 0) {
      hopsContent.innerHTML = "<p class='empty-hint'>단일 패스 실행</p>";
      return;
    }
    const parts = [`<div class="dag-node"><strong>QueryFrame &amp; Planner</strong><div style="color:var(--text-secondary);font-size:0.7rem;">의도/제약/파생 개념 파싱 &amp; RRF</div></div>`];

    hops.forEach((h) => {
      const stepsHtml = (h.steps || []).map((s) => `<span class="hop-tool">${escapeHtml(s.tool)}</span>`).join("");
      parts.push(`<div class="dag-arrow">↓</div>`);
      parts.push(`<div class="dag-node"><strong>Hop ${h.hop}</strong><div class="dag-tools">${stepsHtml}</div></div>`);
    });

    if (subQueryCount >= 2) {
      parts.push(`<div class="dag-arrow">↓</div>`);
      parts.push(`<div class="dag-node branch"><strong>sub_queries Map-Reduce</strong><div style="color:var(--text-secondary);font-size:0.7rem;">${subQueryCount}개 병렬 분기 탐색 및 증거 병합</div></div>`);
    }

    parts.push(`<div class="dag-arrow">↓</div>`);
    const gateLabel = abstained
      ? "Abstention Gate (보류)"
      : (fidelityReport && fidelityReport.fidelity_pass === false ? "Fidelity Fallback" : "CrossCheck & Fidelity PASS");
    parts.push(`<div class="dag-node gate"><strong>${escapeHtml(gateLabel)}</strong></div>`);
    hopsContent.innerHTML = `<div class="dag-flow">${parts.join("")}</div>`;
  }

  function extractCitations(doneData) {
    const out = [];
    const seen = new Set();
    (doneData.file_inspect_results || []).forEach((fi) => {
      (fi.hits || []).forEach((h) => {
        if (!h.source_doc) return;
        const ls = Number(h.line_start || 1);
        const le = Number(h.line_end || ls + 20);
        const key = `${h.source_doc}:${ls}:${le}`;
        if (!seen.has(key)) {
          seen.add(key);
          out.push({ source_doc: h.source_doc, line_start: ls, line_end: le });
        }
      });
    });
    const rows = (doneData.scorecard && doneData.scorecard.rows) || [];
    rows.forEach((r) => {
      (r.sources || []).forEach((src) => {
        if (!src || seen.has(`${src}:1:40`)) return;
        seen.add(`${src}:1:40`);
        out.push({ source_doc: src, line_start: 1, line_end: 40 });
      });
    });
    (doneData.active_clauses || []).forEach((cl) => {
      const src = cl.source_doc || "";
      if (!src || seen.has(`${src}:1:30`)) return;
      seen.add(`${src}:1:30`);
      out.push({ source_doc: src, line_start: 1, line_end: 30 });
    });
    return out.slice(0, 6);
  }

  function attachMessageFooter(bubbleEl, agentId, doneData) {
    const traceId = doneData.trace_id || "";
    const citations = extractCitations(doneData);
    const latency = Number(doneData.total_latency_ms || 0).toFixed(1);
    const cost = Number(doneData.cost_usd || 0).toFixed(5);
    const piiCount = Number(doneData.pii_masked_count || 0);

    const footer = document.createElement("div");
    footer.className = "msg-footer";

    if (citations.length > 0) {
      const citWrap = document.createElement("div");
      citWrap.className = "msg-citations";
      citations.forEach((c) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "citation-btn";
        btn.textContent = `📄 ${c.source_doc} (L${c.line_start}-L${c.line_end})`;
        btn.addEventListener("click", () => openSourceLineJump(agentId, c.source_doc, c.line_start, c.line_end));
        citWrap.appendChild(btn);
      });
      footer.appendChild(citWrap);
    }

    const row = document.createElement("div");
    row.className = "msg-footer-row";
    const metaSpan = document.createElement("span");
    metaSpan.textContent = `Trace: ${traceId || "N/A"} · ${latency}ms · Cost $${cost}${piiCount > 0 ? ` · PII 마스킹 ${piiCount}건` : ""}`;
    row.appendChild(metaSpan);

    if (traceId) {
      const fbWrap = document.createElement("div");
      fbWrap.className = "feedback-actions";

      const upBtn = document.createElement("button");
      upBtn.type = "button";
      upBtn.className = "fb-btn";
      upBtn.textContent = "👍 도움됨";
      upBtn.addEventListener("click", async () => {
        await submitTraceFeedback(agentId, traceId, false, 1, "");
        upBtn.textContent = "✓ 기록됨";
        upBtn.classList.add("fb-sent");
      });

      const downBtn = document.createElement("button");
      downBtn.type = "button";
      downBtn.className = "fb-btn";
      downBtn.textContent = "👎 오류 신고";
      downBtn.addEventListener("click", async () => {
        const comment = window.prompt("오류 내용 또는 기대 답변을 간단히 입력하세요 (선택):", "") || "";
        await submitTraceFeedback(agentId, traceId, true, -1, comment);
        downBtn.textContent = "✓ 실패 신호 기록됨";
        downBtn.classList.add("fb-sent");
      });

      fbWrap.appendChild(upBtn);
      fbWrap.appendChild(downBtn);
      row.appendChild(fbWrap);
    }

    footer.appendChild(row);
    bubbleEl.appendChild(footer);
  }

  async function submitTraceFeedback(agentId, traceId, thumbsDown, rating, comment) {
    try {
      await fetch(`/traces/${encodeURIComponent(traceId)}/feedback`, {
        method: "POST",
        headers: buildAuthHeaders(),
        body: JSON.stringify({
          agent_id: agentId,
          thumbs_down: thumbsDown,
          rating,
          comment,
        }),
      });
    } catch (err) {
      console.error("Feedback submit failed:", err);
    }
  }

  async function openSourceLineJump(agentId, sourceDoc, lineStart, lineEnd) {
    if (!sourceModal || !sourceModalBody) return;
    sourceModal.classList.remove("hidden");
    sourceModalTitle.textContent = `원문 출처: ${sourceDoc}`;
    sourceModalMeta.textContent = `에이전트: ${agentId} · 요청 구간: L${lineStart}-L${lineEnd}`;
    sourceModalBody.innerHTML = "<p class='empty-hint'>원문 줄 번호 로딩 중...</p>";

    const qStart = Math.max(1, Number(lineStart || 1) - 5);
    const qEnd = Math.max(qStart + 20, Number(lineEnd || 30) + 5);
    try {
      const res = await fetch(
        `/corpus/source/${encodeURIComponent(sourceDoc)}?agent_id=${encodeURIComponent(agentId)}&line_start=${qStart}&line_end=${qEnd}`,
        { headers: buildAuthHeaders() }
      );
      if (res.status === 403) {
        sourceModalBody.innerHTML = "<p style='color: var(--accent-rose);'>접근 거부 (403 Forbidden): 현재 ACL 그룹으로는 이 원문을 열람할 수 없습니다.</p>";
        return;
      }
      if (!res.ok) {
        sourceModalBody.innerHTML = `<p style='color: var(--accent-rose);'>원문 조회 실패 (HTTP ${res.status})</p>`;
        return;
      }
      const data = await res.json();
      sourceModalMeta.textContent = `에이전트: ${data.agent_id} · 전체 ${data.total_lines}줄 중 L${data.line_start}-L${data.line_end} 표시`;
      sourceModalBody.innerHTML = (data.lines || [])
        .map((ln) => {
          const isHl = ln.line_no >= lineStart && ln.line_no <= lineEnd;
          return `<div class="source-line${isHl ? " hl" : ""}"><span class="source-line-no">${ln.line_no}</span><span>${escapeHtml(ln.text)}</span></div>`;
        })
        .join("");
    } catch (err) {
      sourceModalBody.innerHTML = `<p style='color: var(--accent-rose);'>조회 오류: ${escapeHtml(err.message)}</p>`;
    }
  }

  async function loadGovernanceProposals(agentId) {
    if (!governanceContent) return;
    try {
      const res = await fetch(`/governance/proposals?agent_id=${encodeURIComponent(agentId)}&limit=20`, {
        headers: buildAuthHeaders(),
      });
      if (!res.ok) {
        governanceContent.innerHTML = "<p class='empty-hint'>승인 큐 조회 불가</p>";
        return;
      }
      const data = await res.json();
      const proposals = data.proposals || [];
      if (proposals.length === 0) {
        governanceContent.innerHTML = "<p class='empty-hint'>대기 중인 거버넌스 제안 없음</p>";
        return;
      }
      governanceContent.innerHTML = "";
      proposals.forEach((p) => {
        const card = document.createElement("div");
        card.className = "gov-item";
        card.innerHTML = `
          <div class="gov-item-head">
            <strong>${escapeHtml(p.proposal_type)} · ${escapeHtml(p.candidate_version || p.proposal_id)}</strong>
            <span class="gov-status ${escapeHtml(p.status)}">${escapeHtml(p.status)}</span>
          </div>
          <div style="color: var(--text-secondary);">ID: <code>${escapeHtml(p.proposal_id)}</code></div>
        `;
        if (p.status === "pending") {
          const act = document.createElement("div");
          act.className = "gov-actions";
          const appBtn = document.createElement("button");
          appBtn.type = "button";
          appBtn.className = "gov-approve-btn";
          appBtn.textContent = "승인";
          appBtn.addEventListener("click", () => reviewGovernanceProposal(agentId, p.proposal_id, "approve"));

          const rejBtn = document.createElement("button");
          rejBtn.type = "button";
          rejBtn.className = "gov-reject-btn";
          rejBtn.textContent = "반려";
          rejBtn.addEventListener("click", () => reviewGovernanceProposal(agentId, p.proposal_id, "reject"));

          act.appendChild(appBtn);
          act.appendChild(rejBtn);
          card.appendChild(act);
        }
        governanceContent.appendChild(card);
      });
    } catch (err) {
      governanceContent.innerHTML = "<p class='empty-hint'>승인 큐 연결 대기 중</p>";
    }
  }

  async function reviewGovernanceProposal(agentId, proposalId, action) {
    try {
      await fetch(`/governance/proposals/${encodeURIComponent(proposalId)}/${action}`, {
        method: "POST",
        headers: buildAuthHeaders(),
        body: JSON.stringify({ agent_id: agentId, reviewer: "ui_reviewer", note: `UI ${action}` }),
      });
      await loadGovernanceProposals(agentId);
    } catch (err) {
      console.error("Governance review error:", err);
    }
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function formatMarkdown(text) {
    if (!text) return "";
    let html = escapeHtml(text);

    html = html.replace(/^#### (.*$)/gim, "<h4>$1</h4>");
    html = html.replace(/^### (.*$)/gim, "<h3>$1</h3>");
    html = html.replace(/^## (.*$)/gim, "<h2>$1</h2>");
    html = html.replace(/^# (.*$)/gim, "<h1>$1</h1>");
    html = html.replace(/\*\*(.*?)\*\*/gim, "<strong>$1</strong>");
    html = html.replace(/\*(.*?)\*/gim, "<em>$1</em>");
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");

    html = html.replace(/((?:\|[^\n]+\|(?:\r?\n|$))+)/g, (match) => {
      const rows = match.trim().split(/\r?\n/);
      if (rows.length < 2) return match;

      let tableHtml = "<table>";
      rows.forEach((r, idx) => {
        if (r.includes("---")) return;
        const cells = r.split("|").slice(1, -1).map((c) => c.trim());
        const tag = idx === 0 ? "th" : "td";
        tableHtml += "<tr>" + cells.map((c) => `<${tag}>${c}</${tag}>`).join("") + "</tr>";
      });
      tableHtml += "</table>";
      return tableHtml;
    });

    return html.replace(/\n\n/g, "<br><br>").replace(/\n/g, "<br>");
  }

  function renderScorecard(scorecard, doneData) {
    if (!scorecard || !scorecard.summary) {
      scorecardContent.innerHTML = "<p class='empty-hint'>스코어카드 정보 없음</p>";
      return;
    }
    const s = scorecard.summary;
    const isPass = s.quality_pass;
    const tokens = (doneData && (doneData.prompt_tokens || doneData.completion_tokens))
      ? `${doneData.prompt_tokens || 0} / ${doneData.completion_tokens || 0}`
      : "0 / 0 (결정론)";

    scorecardContent.innerHTML = `
      <div class="scorecard-metric">
        <span>품질 판정 (Quality Pass):</span>
        <span class="${isPass ? "scorecard-badge-pass" : "scorecard-badge-fail"}">
          ${isPass ? "PASS" : "FAIL"}
        </span>
      </div>
      <div class="scorecard-metric">
        <span>Fallback 의존 여부:</span>
        <span>${s.fallback_used ? "TRUE" : "FALSE"}</span>
      </div>
      <div class="scorecard-metric">
        <span>필수 슬롯 확정률:</span>
        <span>${((s.required_rate || 0) * 100).toFixed(1)}% (${s.required_confirmed}/${s.required_total})</span>
      </div>
      <div class="scorecard-metric">
        <span>출처 앵커율 (Anchor Rate):</span>
        <span>${((s.anchor_rate || 0) * 100).toFixed(1)}%</span>
      </div>
      <div class="scorecard-metric">
        <span>토큰 (In/Out) · 비용:</span>
        <span>${escapeHtml(tokens)} · $${Number((doneData && doneData.cost_usd) || 0).toFixed(5)}</span>
      </div>
      <div class="scorecard-metric">
        <span>종료 사유 (Stop Reason):</span>
        <span>${escapeHtml(scorecard.stop_reason || "N/A")}</span>
      </div>
    `;
  }

  function renderWarnings(warnings) {
    if (!warnings || warnings.length === 0) {
      warningsContent.innerHTML = "<p class='empty-hint' style='color: var(--accent-green);'>특이 경고 없음 (클린)</p>";
      return;
    }
    let html = "<ul style='padding-left: 18px; font-size: 0.82rem; color: var(--accent-amber);'>";
    warnings.forEach((w) => {
      html += `<li>${escapeHtml(typeof w === "object" ? JSON.stringify(w) : w)}</li>`;
    });
    html += "</ul>";
    warningsContent.innerHTML = html;
  }
});
