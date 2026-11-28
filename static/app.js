const $ = (selector) => document.querySelector(selector);

const exampleHistory = [
  "Learn Python FastAPI basics",
  "Build a REST API with SQLite",
  "What is LangGraph state and nodes",
  "Run a local model with Ollama",
  "Read about RAG and vector databases",
  "Practice SQL SELECT queries",
];

function escapeHtml(value) {
  return String(value).replace(/[&<>'"]/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
  })[char]);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((item) => item.msg).join(", ")
      : data.detail || "Request failed";
    throw new Error(detail);
  }
  return data;
}

function payloadFromForm() {
  return {
    name: $("#name").value.trim(),
    synthetic_history: $("#history").value.split("\n").map((x) => x.trim()).filter(Boolean),
    provider: $("#provider").value,
    model: $("#model").value.trim(),
    topic_count: Number($("#topicCount").value),
    days: Number($("#days").value),
    actions_per_day: Number($("#actions").value),
    run_local_model: $("#runLocalModel").checked,
    model_sample_limit: Number($("#sampleLimit").value),
  };
}

function renderResult(result) {
  $("#results").classList.remove("hidden");
  $("#resultTitle").textContent = result.name;
  $("#providerBadge").textContent = `${result.provider} • ${result.status}`;
  const metrics = result.metrics;
  $("#beforeScore").textContent = metrics.baseline_diversity.toFixed(3);
  $("#afterScore").textContent = metrics.simulated_diversity.toFixed(3);
  $("#gainScore").textContent = `${metrics.diversity_gain >= 0 ? "+" : ""}${metrics.diversity_gain.toFixed(3)}`;
  $("#actionCount").textContent = metrics.simulated_action_count;
  requestAnimationFrame(() => {
    $("#beforeBar").style.width = `${metrics.baseline_diversity * 100}%`;
    $("#afterBar").style.width = `${metrics.simulated_diversity * 100}%`;
  });
  $("#profileSummary").textContent = result.inferred_profile.summary || "Synthetic profile analyzed.";
  $("#profileTags").innerHTML = (result.inferred_profile.categories || []).map((item) =>
    `<span>${escapeHtml(item.name)} · ${Math.round((item.share || 0) * 100)}%</span>`
  ).join("");
  $("#topicList").innerHTML = result.noise_topics.map((topic, index) => `
    <div class="topic"><b>${String(index + 1).padStart(2, "0")}</b><div>${escapeHtml(topic.name)}<span>${escapeHtml(topic.description)}</span></div></div>
  `).join("");
  const modelPanel = $("#modelPanel");
  if (result.model_results && result.model_results.length) {
    modelPanel.classList.remove("hidden");
    $("#modelName").textContent = result.model_results[0].model;
    $("#modelResults").innerHTML = result.model_results.map((item) => `
      <div class="model-result">
        <small>${escapeHtml(item.topic)} · sample ${item.sample}</small>
        <p class="question">${escapeHtml(item.question)}</p>
        <p class="answer">${escapeHtml(item.answer)}</p>
        <button class="chatgpt-button" data-chatgpt-question="${encodeURIComponent(item.question)}">Copy &amp; open ChatGPT ↗</button>
      </div>
    `).join("");
  } else {
    modelPanel.classList.add("hidden");
    $("#modelResults").innerHTML = "";
  }
  $("#dailyPlan").innerHTML = result.daily_plan.map((day, index) => `
    <details class="day" ${index === 0 ? "open" : ""}>
      <summary>Day ${day.day} — focus: ${escapeHtml(day.focus_topic)}</summary>
      <ul>${day.actions.map((action) => `<li class="action-row"><span><b>${escapeHtml(action.type.replace("simulated_", ""))}:</b> ${escapeHtml(action.content)}</span>${action.type === "simulated_query" ? `<button class="chatgpt-button" data-chatgpt-question="${encodeURIComponent(action.content)}">Copy &amp; open ChatGPT ↗</button>` : ""}</li>`).join("")}</ul>
    </details>
  `).join("");
  $("#results").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function loadHistory() {
  const list = await api("/api/experiments");
  const container = $("#historyList");
  if (!list.length) {
    container.innerHTML = '<p class="empty">No experiments yet.</p>';
    return;
  }
  container.innerHTML = list.map((item) => `
    <div class="history-item">
      <div><h4>${escapeHtml(item.name)}</h4><small>${new Date(item.created_at).toLocaleString()} · ${escapeHtml(item.provider)}</small></div>
      <button class="ghost open-result" data-id="${item.id}">Open</button>
      <span class="history-score">${item.diversity_gain >= 0 ? "+" : ""}${item.diversity_gain.toFixed(3)}</span>
      <button class="delete" data-id="${item.id}" aria-label="Delete experiment">Delete</button>
    </div>
  `).join("");
}

$("#experimentForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = $("#runButton");
  const message = $("#formMessage");
  button.disabled = true;
  button.textContent = $("#runLocalModel").checked ? "Waiting for local model…" : "Running workflow…";
  message.textContent = "";
  try {
    const result = await api("/api/experiments", { method: "POST", body: JSON.stringify(payloadFromForm()) });
    renderResult(result);
    await loadHistory();
  } catch (error) {
    message.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Run research workflow";
  }
});

$("#loadExample").addEventListener("click", () => { $("#history").value = exampleHistory.join("\n"); });
$("#refreshHistory").addEventListener("click", loadHistory);
$("#historyList").addEventListener("click", async (event) => {
  const id = event.target.dataset.id;
  if (!id) return;
  if (event.target.classList.contains("open-result")) {
    renderResult(await api(`/api/experiments/${id}`));
  }
  if (event.target.classList.contains("delete")) {
    await api(`/api/experiments/${id}`, { method: "DELETE" });
    await loadHistory();
  }
});

document.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-chatgpt-question]");
  if (!button) return;
  const question = decodeURIComponent(button.dataset.chatgptQuestion);
  const chatTab = window.open("https://chatgpt.com/", "_blank", "noopener");
  try {
    await navigator.clipboard.writeText(question);
    button.textContent = "Copied — paste with Ctrl+V";
    setTimeout(() => { button.textContent = "Copy & open ChatGPT ↗"; }, 4000);
  } catch (_) {
    button.textContent = "Copy failed — select the question manually";
  }
  if (!chatTab) {
    button.textContent = "Popup blocked — allow popups and try again";
  }
});

loadHistory().catch((error) => { $("#historyList").innerHTML = `<p class="message">${escapeHtml(error.message)}</p>`; });

