const state = {
  currentAnalogy: null,
  apiKey: localStorage.getItem("analogy_gemini_key") || "",
  serverApiConfigured: false,
};

const $ = (id) => document.getElementById(id);

function showToast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  setTimeout(() => el.classList.add("hidden"), 2800);
}

function getHeaders(isJson = true) {
  const headers = {};
  if (isJson) headers["Content-Type"] = "application/json";
  if (state.apiKey) headers["X-Gemini-Key"] = state.apiKey;
  return headers;
}

function updateEngineBadge() {
  const active = Boolean(state.apiKey || state.serverApiConfigured);
  $("sidebarEngineStatus").textContent = active ? "Gemini AI Connected" : "Offline Demo Ready";
  const pill = $("activeEnginePill");
  pill.textContent = active ? "Mode: Gemini 2.5 Flash" : "Mode: Offline Fallback";
  pill.className = "pill " + (active ? "pill-gemini" : "pill-offline");
}

function switchView(viewName) {
  document.querySelectorAll(".view-section").forEach((s) => s.classList.remove("active"));
  document.querySelectorAll(".nav-item[data-view]").forEach((b) => b.classList.remove("active"));
  $(`view-${viewName}`).classList.add("active");
  const btn = document.querySelector(`.nav-item[data-view="${viewName}"]`);
  if (btn) btn.classList.add("active");

  if (viewName === "library") loadLibrary();
  if (viewName === "mappings") loadMappings();
}

async function loadStats() {
  const res = await fetch("/api/stats");
  const data = await res.json();
  state.serverApiConfigured = Boolean(data.server_api_configured);
  $("statTotalAnalogies").textContent = data.total_analogies;
  $("statTotalMappings").textContent = data.total_mappings;
  $("statAvgClarity").textContent = `${data.avg_clarity}%`;
  $("statStarred").textContent = data.starred_analogies;
  $("sidebarCountBadge").textContent = data.total_analogies;
  updateEngineBadge();
}

async function loadPresets() {
  const res = await fetch("/api/samples");
  const data = await res.json();
  const container = $("presetsList");
  container.innerHTML = data.samples
    .map(
      (s) => `
      <div class="preset-item" data-concept="${s.title}" data-hobby="${s.hobby}" data-depth="${s.depth}">
        <div>
          <div class="preset-title">${s.title}</div>
          <div class="preset-sub">${s.subtitle}</div>
        </div>
        <span class="hobby-tag">${s.hobby}</span>
      </div>
    `
    )
    .join("");

  container.querySelectorAll(".preset-item").forEach((el) => {
    el.addEventListener("click", () => {
      $("conceptInput").value = el.dataset.concept;
      $("hobbyInput").value = el.dataset.hobby;
      $("depthSelect").value = el.dataset.depth;
      $("conceptInput").focus();
      showToast(`Loaded preset: ${el.dataset.concept} × ${el.dataset.hobby}`);
    });
  });
}

function renderAnalogy(item) {
  state.currentAnalogy = item;
  $("resultContainer").classList.remove("hidden");
  $("resHobby").textContent = `${item.hobby} Lens`;
  $("resClarity").textContent = `Clarity: ${item.clarity_score}/100`;
  $("resHeadline").textContent = item.headline;
  $("resStory").textContent = item.analogy_story;
  $("resStarBtn").textContent = item.is_starred ? "★" : "☆";

  $("resMappings").innerHTML = (item.mappings || [])
    .map(
      (m) => `
      <div class="mapping-item">
        <div class="mapping-pair">${m.technical_term} ➔ ${m.hobby_equivalent}</div>
        <div class="mapping-exp">${m.explanation}</div>
      </div>
    `
    )
    .join("");

  $("resTakeaways").innerHTML = (item.key_takeaways || []).map((t) => `<li>${t}</li>`).join("");
  $("resLimits").innerHTML = (item.limits_of_analogy || []).map((l) => `<li>${l}</li>`).join("");
  $("resQuiz").textContent = item.quiz_question || "Try explaining this back to a friend using your hobby!";
}

async function loadRecent() {
  const res = await fetch("/api/analogies");
  const data = await res.json();
  const tbody = $("recentTableBody");
  const rows = data.analogies.slice(0, 5);

  if (rows.length > 0 && !state.currentAnalogy) {
    const firstRes = await fetch(`/api/analogies/${rows[0].id}`);
    const firstData = await firstRes.json();
    if (firstData.analogy) renderAnalogy(firstData.analogy);
  }

  tbody.innerHTML = rows
    .map(
      (a) => `
      <tr>
        <td><strong>${a.concept}</strong></td>
        <td><span class="hobby-tag">${a.hobby}</span></td>
        <td><span class="pill ${a.engine === "gemini" ? "pill-gemini" : "pill-soft"}">${a.engine}</span></td>
        <td>${a.clarity_score}%</td>
        <td>
          <button class="btn-icon" onclick="openAnalogy(${a.id})" title="View">👁️</button>
          <button class="btn-icon" onclick="toggleStar(${a.id})" title="Star">${a.is_starred ? "★" : "☆"}</button>
          <button class="btn-icon" onclick="removeAnalogy(${a.id})" title="Delete">🗑️</button>
        </td>
      </tr>
    `
    )
    .join("");
}

async function loadLibrary() {
  const q = encodeURIComponent($("librarySearch").value || "");
  const starred = $("libraryStarredOnly").checked ? "1" : "0";
  const res = await fetch(`/api/analogies?q=${q}&starred=${starred}`);
  const data = await res.json();
  $("libraryTableBody").innerHTML = data.analogies
    .map(
      (a) => `
      <tr>
        <td><strong>${a.concept}</strong></td>
        <td><span class="hobby-tag">${a.hobby}</span></td>
        <td>${a.headline}</td>
        <td>${a.clarity_score}%</td>
        <td>
          <button class="btn-icon" onclick="openAnalogy(${a.id})">👁️</button>
          <button class="btn-icon" onclick="toggleStar(${a.id})">${a.is_starred ? "★" : "☆"}</button>
          <button class="btn-icon" onclick="removeAnalogy(${a.id})">🗑️</button>
        </td>
      </tr>
    `
    )
    .join("");
}

async function loadMappings() {
  const q = encodeURIComponent($("mappingSearch").value || "");
  const res = await fetch(`/api/mappings?q=${q}`);
  const data = await res.json();
  $("mappingBankGrid").innerHTML = data.mappings
    .map(
      (m) => `
      <div class="bank-card">
        <div class="bank-card-top">
          <span class="hobby-tag">${m.hobby}</span>
          <button class="btn-icon" onclick="removeMapping(${m.id})">✕</button>
        </div>
        <div class="mapping-pair">${m.technical_term} ➔ ${m.hobby_equivalent}</div>
        <div class="mapping-exp">${m.explanation}</div>
      </div>
    `
    )
    .join("");
}

window.openAnalogy = async (id) => {
  const res = await fetch(`/api/analogies/${id}`);
  const data = await res.json();
  if (data.analogy) {
    renderAnalogy(data.analogy);
    switchView("dashboard");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
};

window.toggleStar = async (id) => {
  const res = await fetch(`/api/analogies/${id}/star`, { method: "PATCH" });
  const data = await res.json();
  if (state.currentAnalogy && state.currentAnalogy.id === id) {
    state.currentAnalogy.is_starred = data.is_starred;
    $("resStarBtn").textContent = data.is_starred ? "★" : "☆";
  }
  await loadStats();
  await loadRecent();
  if ($("view-library").classList.contains("active")) loadLibrary();
};

window.removeAnalogy = async (id) => {
  await fetch(`/api/analogies/${id}`, { method: "DELETE" });
  showToast("Analogy deleted.");
  await loadStats();
  await loadRecent();
  if ($("view-library").classList.contains("active")) loadLibrary();
};

window.removeMapping = async (id) => {
  await fetch(`/api/mappings/${id}`, { method: "DELETE" });
  showToast("Mapping removed.");
  await loadStats();
  loadMappings();
};

// Event Listeners
$("analogyForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = $("btnGenerate");
  btn.disabled = true;
  btn.textContent = "⏳ Crafting Analogy...";

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: getHeaders(true),
      body: JSON.stringify({
        concept: $("conceptInput").value.trim(),
        hobby: $("hobbyInput").value.trim(),
        depth: $("depthSelect").value,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Failed to generate analogy.");
    renderAnalogy(data.analogy);
    await loadStats();
    await loadRecent();
    showToast("Analogy generated and saved!");
  } catch (err) {
    showToast(err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = "✨ Generate Analogy";
  }
});

$("resStarBtn").addEventListener("click", () => {
  if (state.currentAnalogy) window.toggleStar(state.currentAnalogy.id);
});

$("resCopyBtn").addEventListener("click", () => {
  if (!state.currentAnalogy) return;
  navigator.clipboard.writeText(`${state.currentAnalogy.headline}\n\n${state.currentAnalogy.analogy_story}`);
  showToast("Analogy copied to clipboard!");
});

$("btnNewAnalogy").addEventListener("click", () => {
  switchView("dashboard");
  $("conceptInput").value = "";
  $("conceptInput").focus();
});

$("viewAllLibraryBtn").addEventListener("click", () => switchView("library"));

document.querySelectorAll(".nav-item[data-view]").forEach((btn) => {
  btn.addEventListener("click", () => switchView(btn.dataset.view));
});

document.querySelectorAll(".hobby-shortcut").forEach((btn) => {
  btn.addEventListener("click", () => {
    switchView("dashboard");
    $("hobbyInput").value = btn.dataset.hobby;
    $("conceptInput").focus();
    showToast(`Switched lens to ${btn.dataset.hobby}`);
  });
});

$("librarySearch").addEventListener("input", loadLibrary);
$("libraryStarredOnly").addEventListener("change", loadLibrary);
$("mappingSearch").addEventListener("input", loadMappings);

// File Upload
$("btnUploadTrigger").addEventListener("click", () => $("fileUploadInput").click());
$("fileUploadInput").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch("/api/upload", { method: "POST", body: fd });
  const data = await res.json();
  if (!res.ok) return showToast(data.error || "Upload failed");
  switchView("dashboard");
  $("conceptInput").value = data.text;
  showToast(`Extracted text from ${file.name}`);
});

// Settings Modal
const openSettings = () => {
  $("apiKeyInput").value = state.apiKey;
  $("settingsModal").classList.remove("hidden");
};
$("btnApiSettings").addEventListener("click", openSettings);
$("openSettingsNav").addEventListener("click", openSettings);
$("closeSettingsModal").addEventListener("click", () => $("settingsModal").classList.add("hidden"));

$("saveApiKeyBtn").addEventListener("click", () => {
  state.apiKey = $("apiKeyInput").value.trim();
  localStorage.setItem("analogy_gemini_key", state.apiKey);
  updateEngineBadge();
  $("settingsModal").classList.add("hidden");
  showToast("Gemini API key saved!");
});

$("clearApiKeyBtn").addEventListener("click", () => {
  state.apiKey = "";
  localStorage.removeItem("analogy_gemini_key");
  $("apiKeyInput").value = "";
  updateEngineBadge();
  showToast("API key cleared (Offline Mode active).");
});

// Initial Boot
(async function init() {
  await loadStats();
  await loadPresets();
  await loadRecent();
})();
