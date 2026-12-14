// SIGA-RAG v2 Frontend App Controller
const STAGES_ORDER = ["accepted", "prepare", "plan", "extract", "derive", "synthesize", "check", "done"];

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("chat-form");
  const input = document.getElementById("query-input");
  const container = document.getElementById("messages-container");
  const agentSelect = document.getElementById("agent-select");
  const timeline = document.getElementById("timeline-tracker");
  const stageBadge = document.getElementById("current-stage-badge");
  const scorecardContent = document.getElementById("scorecard-content");
  const warningsContent = document.getElementById("warnings-content");
  const expansionContent = document.getElementById("expansion-content");
  const ontologyContent = document.getElementById("ontology-content");
  const hopsContent = document.getElementById("hops-content");

  const renderedHops = [];

  document.querySelectorAll(".prompt-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      input.value = chip.getAttribute("data-prompt");
      input.focus();
    });
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const query = input.value.trim();
    if (!query) return;

    input.value = "";
    appendMessage("user", query);

    renderedHops.length = 0;
    if (expansionContent) expansionContent.innerHTML = "<p class='empty-hint'>키워드 분석 중...</p>";
    if (ontologyContent) ontologyContent.innerHTML = "<p class='empty-hint'>온톨로지 탐색 중...</p>";
    if (hopsContent) hopsContent.innerHTML = "<p class='empty-hint'>멀티홉 플래닝 중...</p>";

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
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, agent_id: agentId }),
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
            } else if (currentEvent === "keyword_expand") {
              renderExpansions(data.query_keywords, data.derived_keywords);
            } else if (currentEvent === "ontology_network") {
              renderOntologyNetwork(data, []);
            } else if (currentEvent === "hop_result") {
              renderedHops.push(data);
              renderHops(renderedHops);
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
              if (data.query_keywords || data.derived_keywords) {
                renderExpansions(data.query_keywords || [], data.derived_keywords || []);
              }
              if (data.network_trace && (data.network_trace.nodes || []).length > 0) {
                renderOntologyNetwork(data.network_trace, data.superseded_facts || []);
              }
              if (data.hops && data.hops.length > 0) {
                renderHops(data.hops);
              }
              renderScorecard(data.scorecard);
              renderWarnings(data.warnings);
            } else if (currentEvent === "error") {
              bubbleEl.innerHTML = `<span style="color: var(--accent-rose);">오류 발생: ${data.error || "알 수 없는 오류"}</span>`;
            }
          } catch (e) {
            console.error("Failed to parse SSE payload", line, e);
          }
        }
      }
    }
  }

  function renderExpansions(queryKeywords, derivedKeywords) {
    if (!expansionContent) return;
    if ((!queryKeywords || queryKeywords.length === 0) && (!derivedKeywords || derivedKeywords.length === 0)) {
      expansionContent.innerHTML = "<p class='empty-hint'>v1 고정 파이프라인 모드 (파생어 전개 미사용)</p>";
      return;
    }
    const qTags = (queryKeywords || []).map((k) => `<span class="kw-chip kw-core">${escapeHtml(k)}</span>`).join("");
    const dTags = (derivedKeywords || []).map((k) => `<span class="kw-chip kw-derived">${escapeHtml(k)}</span>`).join("");
    expansionContent.innerHTML = `
      <div class="kw-group"><span class="kw-title">핵심 키워드:</span> ${qTags}</div>
      <div class="kw-group"><span class="kw-title">파생어 전개:</span> ${dTags}</div>
    `;
  }

  function renderOntologyNetwork(trace, superseded) {
    if (!ontologyContent) return;
    const nodes = trace.nodes || [];
    const edges = trace.edges || [];
    if (nodes.length === 0) {
      ontologyContent.innerHTML = "<p class='empty-hint'>온톨로지 네트워크 데이터 없음</p>";
      return;
    }
    const counts = { concept: 0, a_fact: 0, a_table: 0, b_chunk: 0 };
    nodes.forEach((n) => {
      if (counts[n.kind] !== undefined) counts[n.kind] += 1;
    });

    let supHtml = "";
    if (superseded && superseded.length > 0) {
      supHtml = `<div class="superseded-box">배제된 잠정 데이터: ${superseded.map((s) => `${escapeHtml(s.key)}=${escapeHtml(s.value)} (${escapeHtml(s.source_doc)})`).join(", ")}</div>`;
    }

    const sampleEdges = edges.slice(0, 6).map((e) =>
      `<li><code>${escapeHtml(e.relation)}</code> (${escapeHtml(e.origin || "exp")}): ${escapeHtml(e.src)} → ${escapeHtml(e.dst)}</li>`
    ).join("");

    ontologyContent.innerHTML = `
      <div class="ont-stats">
        <span>Concept: <strong>${counts.concept}</strong></span>
        <span>A-Fact: <strong>${counts.a_fact}</strong></span>
        <span>A-Table: <strong>${counts.a_table}</strong></span>
        <span>B-Chunk: <strong>${counts.b_chunk}</strong></span>
      </div>
      ${supHtml}
      <ul class="ont-edge-list">${sampleEdges}</ul>
    `;
  }

  function renderHops(hops) {
    if (!hopsContent) return;
    if (!hops || hops.length === 0) {
      hopsContent.innerHTML = "<p class='empty-hint'>단일 패스 실행</p>";
      return;
    }
    let html = "<div class='hop-timeline'>";
    hops.forEach((h) => {
      const stepsStr = (h.steps || []).map((s) => `<span class="hop-tool">${escapeHtml(s.tool)}</span>`).join(" ");
      html += `<div class="hop-item"><strong>Hop ${h.hop}</strong>: ${stepsStr}</div>`;
    });
    html += "</div>";
    hopsContent.innerHTML = html;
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

    html = html.replace(/((?:\|[^\n]+\|\r?\n)+)/g, (match) => {
      const rows = match.trim().split("\n");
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

  function renderScorecard(scorecard) {
    if (!scorecard || !scorecard.summary) {
      scorecardContent.innerHTML = "<p class='empty-hint'>스코어카드 정보 없음</p>";
      return;
    }
    const s = scorecard.summary;
    const isPass = s.quality_pass;

    scorecardContent.innerHTML = `
      <div class="scorecard-metric">
        <span>품질 판정 (Quality Pass):</span>
        <span class="${isPass ? 'scorecard-badge-pass' : 'scorecard-badge-fail'}">
          ${isPass ? 'PASS' : 'FAIL'}
        </span>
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
        <span>종료 사유 (Stop Reason):</span>
        <span>${scorecard.stop_reason || 'N/A'}</span>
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
      html += `<li>${escapeHtml(typeof w === 'object' ? JSON.stringify(w) : w)}</li>`;
    });
    html += "</ul>";
    warningsContent.innerHTML = html;
  }
});
