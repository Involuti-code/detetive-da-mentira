const state = {
  currentCase: null,
  sessionId: null,
  messages: [],
  notes: "",
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

function showScreen(id) {
  $$(".screen").forEach((s) => s.classList.remove("active"));
  $(`#screen-${id}`).classList.add("active");
}

function showLoading(text = "Processando...") {
  $("#loading-text").textContent = text;
  $("#loading").classList.add("active");
}

function hideLoading() {
  $("#loading").classList.remove("active");
}

async function api(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Erro ${res.status}`);
  }
  return res.json();
}

async function checkHealth() {
  try {
    const data = await api("/health");
    const el = $("#llm-status");
    el.innerHTML = `
      <span class="status-dot online"></span>
      <span>LLM: ${data.llm_provider} (${data.model})</span>
    `;
  } catch {
    $("#llm-status").innerHTML = `
      <span class="status-dot"></span>
      <span>Servidor offline</span>
    `;
  }
}

async function loadCases() {
  const cases = await api("/cases");
  const grid = $("#cases-grid");
  grid.innerHTML = cases
    .map(
      (c) => `
    <article class="case-card" data-id="${c.id}">
      <span class="difficulty difficulty-${c.difficulty.toLowerCase()}">${c.difficulty}</span>
      <h3>${c.title}</h3>
      <p>${c.briefing_preview}</p>
    </article>
  `
    )
    .join("");

  grid.querySelectorAll(".case-card").forEach((card) => {
    card.addEventListener("click", () => openBriefing(card.dataset.id));
  });
}

async function openBriefing(caseId) {
  showLoading("Carregando caso...");
  try {
    const data = await api(`/cases/${caseId}`);
    state.currentCase = data;

    $("#briefing-content").innerHTML = `
      <h2>${data.title}</h2>
      <p>${data.briefing}</p>
      <dl class="briefing-meta">
        <div><dt>Vítima</dt><dd>${data.victim}</dd></div>
        <div><dt>Objeto</dt><dd>${data.stolen_item}</dd></div>
        <div><dt>Local</dt><dd>${data.crime_location}</dd></div>
        <div><dt>Horário</dt><dd>${data.crime_time}</dd></div>
        <div><dt>Dificuldade</dt><dd>${data.difficulty}</dd></div>
      </dl>
      <div class="suspect-profile">
        <h3>Suspeito: ${data.suspect.name}</h3>
        <p><strong>Idade:</strong> ${data.suspect.age} anos</p>
        <p><strong>Ocupação:</strong> ${data.suspect.occupation}</p>
        <p><strong>Relação:</strong> ${data.suspect.relationship}</p>
      </div>
    `;

    showScreen("briefing");
  } finally {
    hideLoading();
  }
}

async function startInterrogation() {
  showLoading("Preparando sala de interrogatório...");
  try {
    const session = await api("/sessions", {
      method: "POST",
      body: JSON.stringify({ case_id: state.currentCase.id }),
    });

    state.sessionId = session.id;
    state.messages = [{ role: "suspect", content: session.opening_message }];
    state.notes = "";

    setupInterrogationUI();
    renderMessages();
    showScreen("interrogation");
    await refreshHints();
  } finally {
    hideLoading();
  }
}

function setupInterrogationUI() {
  const c = state.currentCase;
  $("#suspect-name").textContent = c.suspect.name;
  $("#case-info-panel").innerHTML = `
    <h3>${c.title}</h3>
    <p><strong>Vítima:</strong> ${c.victim}</p>
    <p><strong>Objeto:</strong> ${c.stolen_item}</p>
    <p><strong>Local:</strong> ${c.crime_location}</p>
    <p><strong>Horário:</strong> ${c.crime_time}</p>
  `;
  $("#notes-area").value = "";
  $("#chat-input").value = "";
  $("#chat-input").focus();
}

function renderMessages() {
  const container = $("#chat-messages");
  container.innerHTML = state.messages
    .map(
      (m) => `
    <div class="message ${m.role}">
      <div class="role-label">${m.role === "detective" ? "Você (Detetive)" : state.currentCase.suspect.name}</div>
      ${escapeHtml(m.content)}
    </div>
  `
    )
    .join("");
  container.scrollTop = container.scrollHeight;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML.replace(/\n/g, "<br>");
}

async function sendMessage(text) {
  if (!text.trim() || !state.sessionId) return;

  state.messages.push({ role: "detective", content: text.trim() });
  renderMessages();

  const typing = document.createElement("div");
  typing.className = "message suspect typing";
  typing.innerHTML = `<div class="role-label">${state.currentCase.suspect.name}</div> Pensando...`;
  $("#chat-messages").appendChild(typing);
  $("#chat-messages").scrollTop = $("#chat-messages").scrollHeight;

  $("#btn-send").disabled = true;
  $("#chat-input").disabled = true;

  try {
    const data = await api(`/sessions/${state.sessionId}/chat`, {
      method: "POST",
      body: JSON.stringify({ message: text.trim() }),
    });
    state.messages.push({ role: "suspect", content: data.reply });
    renderMessages();
    await refreshHints();
  } catch (err) {
    state.messages.pop();
    renderMessages();
    alert(err.message);
  } finally {
    $("#btn-send").disabled = false;
    $("#chat-input").disabled = false;
    $("#chat-input").focus();
  }
}

async function refreshHints() {
  if (!state.sessionId) return;
  try {
    const data = await api(`/sessions/${state.sessionId}/hints`);
    const list = $("#hints-list");
    if (data.hints.length === 0) {
      list.innerHTML = "<li>Faça perguntas para receber dicas...</li>";
    } else {
      list.innerHTML = data.hints.map((h) => `<li>${h}</li>`).join("");
    }
  } catch {
    /* ignore */
  }
}

async function saveNotes() {
  if (!state.sessionId) return;
  const notes = $("#notes-area").value;
  try {
    await api(`/sessions/${state.sessionId}/notes`, {
      method: "PUT",
      body: JSON.stringify({ notes }),
    });
    state.notes = notes;
    const btn = $("#btn-save-notes");
    btn.textContent = "Salvo!";
    setTimeout(() => (btn.textContent = "Salvar notas"), 1500);
  } catch (err) {
    alert(err.message);
  }
}

async function submitVerdict() {
  const accusation = $("#accusation-text").value.trim();
  if (accusation.length < 10) {
    alert("Escreva uma acusação mais detalhada (mínimo 10 caracteres).");
    return;
  }

  showLoading("O Juiz IA está avaliando sua acusação...");
  try {
    const data = await api(`/sessions/${state.sessionId}/verdict`, {
      method: "POST",
      body: JSON.stringify({ accusation }),
    });
    renderVerdict(data.verdict);
    showScreen("verdict");
  } catch (err) {
    alert(err.message);
  } finally {
    hideLoading();
  }
}

function renderVerdict(v) {
  const checks = [
    { label: "Culpa/Inocência", ok: v.guilty_correct },
    { label: "Método", ok: v.method_correct },
    { label: "Motivo", ok: v.motive_correct },
  ];

  $("#verdict-content").innerHTML = `
    <div class="verdict-grade grade-${v.grade}">${v.grade}</div>
    <div class="verdict-score">${v.score}/100 pontos</div>
    <div class="verdict-title">${v.title}</div>
    <div class="verdict-checks">
      ${checks
        .map(
          (c) =>
            `<span class="check-item ${c.ok ? "correct" : "wrong"}">${c.ok ? "✓" : "✗"} ${c.label}</span>`
        )
        .join("")}
    </div>
    <div class="verdict-feedback">${v.feedback}</div>
    <div class="verdict-solution">
      <strong>Solução verdadeira:</strong>
      ${v.revealed_solution}
    </div>
    ${
      v.clues_missed?.length
        ? `<div class="verdict-clues"><strong>Pistas importantes:</strong><ul>${v.clues_missed.map((c) => `<li>${c}</li>`).join("")}</ul></div>`
        : ""
    }
  `;
}

function initEvents() {
  $("#btn-back-cases").addEventListener("click", () => showScreen("cases"));
  $("#btn-start-interrogation").addEventListener("click", startInterrogation);

  $("#chat-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const input = $("#chat-input");
    sendMessage(input.value);
    input.value = "";
  });

  $("#btn-save-notes").addEventListener("click", saveNotes);
  $("#btn-accuse").addEventListener("click", () => showScreen("accusation"));
  $("#btn-back-interrogation").addEventListener("click", () => showScreen("interrogation"));
  $("#btn-submit-verdict").addEventListener("click", submitVerdict);

  $("#btn-new-case").addEventListener("click", () => {
    state.sessionId = null;
    state.messages = [];
    showScreen("cases");
  });

  $("#btn-review-chat").addEventListener("click", () => showScreen("interrogation"));
}

async function init() {
  initEvents();
  await checkHealth();
  try {
    await loadCases();
  } catch (err) {
    $("#cases-grid").innerHTML = `<p style="color:var(--danger)">Erro ao carregar casos: ${err.message}</p>`;
  }
}

init();
