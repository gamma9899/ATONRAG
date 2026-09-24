// SIGA-RAG Frontend App Controller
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

  // Chip prompts click handler
  document.querySelectorAll(".prompt-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      input.value = chip.getAttribute("data-prompt");
      input.focus();
    });
  });

  // Submit handler
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const query = input.value.trim();
    if (!query) return;

    input.value = "";
    appendMessage("user", query);

    // Prepare assistant bubble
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
      body: jsonBody({ message, agent_id: agentId }),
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
      buffer = lines.pop(); // keep last incomplete line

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

  function formatMarkdown(text) {
    if (!text) return "";
    let html = text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");

    // Headers
    html = html.replace(/^### (.*$)/gim, "<h3>$1</h3>");
    html = html.replace(/^## (.*$)/gim, "<h2>$1</h2>");
    html = html.replace(/^# (.*$)/gim, "<h1>$1</h1>");

    // Bold
    html = html.replace(/\*\*(.*?)\*\*/gim, "<strong>$1</strong>");
    html = html.replace(/\*(.*?)\*/gim, "<em>$1</em>");

    // Simple table parser
    html = html.replace(/((?:\|[^\n]+\|\r?\n)+)/g, (match) => {
      const rows = match.trim().split("\n");
      if (rows.length < 2) return match;

      let tableHtml = "<table>";
      rows.forEach((r, idx) => {
        if (r.includes("---")) return; // skip divider
        const cells = r.split("|").slice(1, -1).map((c) => c.trim());
        const tag = idx === 0 ? "th" : "td";
        tableHtml += "<tr>" + cells.map((c) => `<${tag}>${c}</${tag}>`).join("") + "</tr>";
      });
      tableHtml += "</table>";
      return tableHtml;
    });

    return html.replace(/\n\n/g, "<br><br>");
  }

  function renderScorecard(scorecard) {
    if (!scorecard || !scorecard.summary) {
      scorecardContent.innerHTML = "<p class='empty-hint'>스코어카드 정보 없음</p>";
      return;
    }
    const s = scorecard.summary;
    const isPass = s.quality_pass;

    let html = `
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
    scorecardContent.innerHTML = html;
  }

  function renderWarnings(warnings) {
    if (!warnings || warnings.length === 0) {
      warningsContent.innerHTML = "<p class='empty-hint' style='color: var(--accent-green);'>특이 경고 없음 (클린)</p>";
      return;
    }
    let html = "<ul style='padding-left: 18px; font-size: 0.82rem; color: var(--accent-amber);'>";
    warnings.forEach((w) => {
      html += `<li>${typeof w === 'object' ? JSON.stringify(w) : w}</li>`;
    });
    html += "</ul>";
    warningsContent.innerHTML = html;
  }

  function jsonBody(obj) {
    return JSON.stringify(obj);
  }
});
