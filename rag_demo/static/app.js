const form = document.getElementById("query-form");
const questionInput = document.getElementById("question");
const submitButton = document.getElementById("submit");
const errorBox = document.getElementById("error");
const resultPanel = document.getElementById("result");
const sourcesPanel = document.getElementById("sources-panel");
const answerBox = document.getElementById("answer");
const citationsList = document.getElementById("citations");
const sourcesBox = document.getElementById("sources");
const generatorBadge = document.getElementById("generator-badge");

function setError(message) {
  if (!message) {
    errorBox.hidden = true;
    errorBox.textContent = "";
    return;
  }
  errorBox.hidden = false;
  errorBox.textContent = message;
}

async function loadHealth() {
  const api = document.getElementById("status-api");
  try {
    const response = await fetch("/api/health");
    if (!response.ok) {
      throw new Error("Health check failed");
    }
    const data = await response.json();
    api.textContent = data.status;
    document.getElementById("status-docs").textContent = String(data.documents);
    document.getElementById("status-chunks").textContent = String(data.chunks);
    document.getElementById("status-generator").textContent = data.llm_enabled
      ? "LLM if available"
      : "Extractive (local)";
  } catch (error) {
    api.textContent = "Unavailable";
  }
}

function renderCitations(citations) {
  citationsList.innerHTML = "";
  if (!citations.length) {
    const item = document.createElement("li");
    item.textContent = "No citations. The knowledge base did not return a matching passage.";
    citationsList.appendChild(item);
    return;
  }
  for (const citation of citations) {
    const item = document.createElement("li");
    item.textContent = `${citation.marker} ${citation.title} — ${citation.heading} (${citation.source})`;
    citationsList.appendChild(item);
  }
}

function renderSources(sources) {
  sourcesBox.innerHTML = "";
  if (!sources.length) {
    const empty = document.createElement("p");
    empty.textContent = "No chunks scored above zero for this question.";
    sourcesBox.appendChild(empty);
    return;
  }
  for (const source of sources) {
    const card = document.createElement("article");
    card.className = "source";
    const meta = document.createElement("div");
    meta.className = "source-meta";
    meta.innerHTML = `<span>[${source.rank}] ${source.title} — ${source.heading}</span><span>score ${source.score}</span>`;
    const text = document.createElement("p");
    text.textContent = source.text;
    card.appendChild(meta);
    card.appendChild(text);
    sourcesBox.appendChild(card);
  }
}

async function ask(question) {
  setError("");
  submitButton.disabled = true;
  submitButton.textContent = "Retrieving…";
  try {
    const response = await fetch("/api/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = data.detail;
      const message = Array.isArray(detail)
        ? detail.map((item) => item.msg).join(" ")
        : detail || "Query failed";
      throw new Error(message);
    }
    resultPanel.hidden = false;
    sourcesPanel.hidden = false;
    generatorBadge.textContent = data.generator;
    answerBox.textContent = data.answer;
    renderCitations(data.citations || []);
    renderSources(data.sources || []);
  } catch (error) {
    setError(error.message || "Query failed");
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Ask the knowledge base";
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  ask(questionInput.value.trim());
});

for (const button of document.querySelectorAll(".examples button")) {
  button.addEventListener("click", () => {
    questionInput.value = button.dataset.question;
    ask(button.dataset.question);
  });
}

loadHealth();
