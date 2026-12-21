"use strict";

const fragment = location.hash.slice(1);
if (/^[0-9a-f]{64}$/.test(fragment)) {
  sessionStorage.setItem("masterlib.web.token", fragment);
  history.replaceState(null, "", "/");
}
const token = sessionStorage.getItem("masterlib.web.token");
const statusLine = document.getElementById("status");
const summary = document.getElementById("summary");
const registry = document.querySelector("#registry tbody");
const incidents = document.querySelector("#incidents tbody");
const refresh = document.getElementById("refresh");
const automatic = document.getElementById("automatic");
const registryPanel = document.getElementById("registry-panel");
const modelPanel = document.getElementById("model-panel");
const umlPanel = document.getElementById("uml-panel");
const incidentsPanel = document.getElementById("incidents-panel");
const performancePanel = document.getElementById("performance-panel");
const registryStatus = document.getElementById("registry-status");
const incidentsStatus = document.getElementById("incidents-status");
const performanceStatus = document.getElementById("performance-status");
const performanceOverview = document.getElementById("performance");
const panels = [registryPanel, modelPanel, umlPanel, incidentsPanel, performancePanel];
const collapsed = new Set();
const metricCells = new Map();
let lastData = null;
let registryData = null;
let registryPosition = null;
let incidentsPosition = null;
let registryRequested = true; // premier relevé, puis demande manuelle éventuelle
let etag = null;
let timer = null;
let loading = false;
let failures = 0;
let registryIssue = null;

const display = value => value === null || value === undefined || value === "" ? "—" : String(value);
function cell(value, tag = "td") {
  const element = document.createElement(tag);
  element.textContent = display(value);
  return element;
}
function dateLabel(value) {
  if (!value) return "—";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? display(value) : date.toLocaleString();
}
function percent(value) {
  return typeof value === "number" && Number.isFinite(value) ? value.toFixed(1) + " %" : "—";
}
function memory(value) {
  return typeof value === "number" && Number.isFinite(value) ? (value / 1048576).toFixed(1) + " MiB" : "—";
}

function renderGrid(target, values) {
  target.replaceChildren();
  for (const [label, value] of values) {
    const item = document.createElement("div");
    item.append(cell(label, "dt"), cell(value, "dd"));
    target.append(item);
  }
}

function renderSummary(data) {
  const snapshot = data.snapshot;
  const resources = data.metrics?.system || {};
  const values = [
    ["Application", snapshot.app], ["Noyau", snapshot.kernel?.state],
    ["PID du noyau", snapshot.kernel?.pid], ["Nœud", snapshot.identity?.node_id],
    ["PID actifs connus", snapshot.process_summary?.active_pid_count],
    ["Moniteurs Rich", snapshot.process_summary?.rich_monitor_count],
    ["CPU système", percent(resources.cpu_percent)],
    ["RAM utilisée", memory(resources.memory_used_bytes)],
    ["RAM totale", memory(resources.memory_total_bytes)],
    ["Révision", data.revision], ["Mesures reçues", dateLabel(data.metrics?.sampled_at)]
  ];
  renderGrid(summary, values);
}

function renderRegistry(data) {
  const entries = data.snapshot.registry?.entries || {};
  const children = new Map();
  const roots = [];
  for (const [id, entry] of Object.entries(entries)) {
    const parent = entry.parent_entry_id;
    if (parent && parent !== id && Object.hasOwn(entries, parent)) {
      if (!children.has(parent)) children.set(parent, []);
      children.get(parent).push(id);
    } else roots.push(id);
  }
  registry.replaceChildren();
  metricCells.clear();
  const visited = new Set();
  function visit(start) {
    const stack = [[start, 0, true]];
    while (stack.length) {
      const [id, depth, visible] = stack.pop();
      if (visited.has(id)) continue;
      visited.add(id);
      const entry = entries[id];
      const descendants = children.get(id) || [];
      if (visible) {
        const row = document.createElement("tr");
        const name = document.createElement("td");
        name.className = "tree-cell depth-" + Math.min(depth, 8);
        if (descendants.length) {
          const button = document.createElement("button");
          button.type = "button";
          button.className = "tree-toggle";
          button.textContent = collapsed.has(id) ? "▸" : "▾";
          button.setAttribute("aria-expanded", String(!collapsed.has(id)));
          button.setAttribute("aria-label", "Déplier ou replier " + display(entry.nom));
          button.addEventListener("click", () => {
            if (collapsed.has(id)) collapsed.delete(id); else collapsed.add(id);
            renderRegistry(registryData);
            metricCellsUpdate(registryData);
          });
          name.append(button);
        } else {
          const spacer = document.createElement("span");
          spacer.className = "tree-leaf";
          name.append(spacer);
        }
        name.append(document.createTextNode("[" + display(entry.type) + "] " + display(entry.nom)
          + (entry.execution_mode ? " (" + entry.execution_mode + ")" : "")));
        const cpu = cell("—"), ram = cell("—");
        metricCells.set(id, [cpu, ram]);
        const state = cell(entry.state);
        if (/^[A-Z_]+$/.test(entry.state || "")) state.className = "state-" + entry.state;
        if (entry.last_error_code) state.textContent += " · " + entry.last_error_code;
        const relations = (Array.isArray(entry.relations) ? entry.relations : [])
          .filter(rel => rel !== entry.parent_entry_id && !(descendants || []).includes(rel))
          .map(rel => entries[rel] ? display(entries[rel].nom) : display(rel)).join(", ");
        row.append(name, cell(entry.pid), cell(entry.tid), cell(entry.ppid), cpu, ram,
          state, cell(entry.desired_state), cell(relations));
        registry.append(row);
      }
      for (let i = descendants.length - 1; i >= 0; i--) {
        stack.push([descendants[i], depth + 1, visible && !collapsed.has(id)]);
      }
    }
  }
  for (const id of roots) visit(id);
  // Les entrées cycliques ou orphelines restent visibles.
  for (const id of Object.keys(entries)) if (!visited.has(id)) visit(id);
}

function metricCellsUpdate(data) {
  for (const [id, [cpu, ram]] of metricCells) {
    const metrics = data.metrics?.processes?.[id] || {};
    cpu.textContent = percent(metrics.cpu_percent);
    ram.textContent = memory(metrics.memory_rss_bytes);
  }
}

function renderIncidents(data) {
  incidents.replaceChildren();
  const errors = Array.isArray(data.snapshot.errors) ? data.snapshot.errors : [];
  if (!errors.length) {
    const row = document.createElement("tr");
    const item = cell("Aucun incident récent");
    item.colSpan = 4;
    row.append(item);
    incidents.append(row);
    return;
  }
  for (const error of [...errors].reverse()) {
    const row = document.createElement("tr");
    row.append(cell(dateLabel(error.occurred_at)), cell(error.code), cell(error.component), cell(error.message));
    incidents.append(row);
  }
}

function setStatus(element, message, stale = false) {
  element.textContent = message;
  element.classList.toggle("stale", stale);
}
function snapshotLabel(data) {
  return "Révision " + display(data.revision) + " · état " + dateLabel(data.snapshot.generated_at)
    + " · mesures " + dateLabel(data.metrics?.sampled_at);
}
function renderPerformance(data) {
  const resources = data.metrics?.system || {};
  renderGrid(performanceOverview, [
    ["CPU système", percent(resources.cpu_percent)],
    ["RAM utilisée", memory(resources.memory_used_bytes)],
    ["RAM totale", memory(resources.memory_total_bytes)],
    ["RAM disponible", memory(resources.memory_available_bytes)],
    ["Occupation RAM", percent(resources.memory_percent)]
  ]);
}
function registryActive() {
  return registryPanel.open && (automatic.checked || registryRequested);
}
function observing() {
  return !document.hidden && (registryActive() || modelPanel.open || umlPanel.open
    || incidentsPanel.open || performancePanel.open);
}
function render(data) {
  lastData = data;
  const next = data.stream_id + ":" + data.revision;
  const stale = data.availability?.stale === true;
  const prefix = stale ? "Dernier état conservé · " : "";
  if (!document.hidden && registryActive()) {
    registryData = data;
    registryIssue = null;
    if (next !== registryPosition) {
      renderRegistry(data);
      registryPosition = next;
    }
    renderSummary(data);
    metricCellsUpdate(data);
    registryRequested = false;
    setStatus(registryStatus, prefix + (automatic.checked ? "" : "Mode manuel · ") + snapshotLabel(data), stale);
  }
  if (!document.hidden && incidentsPanel.open) {
    if (next !== incidentsPosition) {
      renderIncidents(data);
      incidentsPosition = next;
    }
    setStatus(incidentsStatus, prefix + "Révision " + display(data.revision) + " · " + dateLabel(data.snapshot.generated_at), stale);
  }
  if (!document.hidden && performancePanel.open) {
    renderPerformance(data);
    setStatus(performanceStatus, prefix + "Mesures reçues · " + dateLabel(data.metrics?.sampled_at), stale);
  }
  // Un seul instantané HTTP partagé ; les vues repliées ne rendent pas le DOM.
  document.dispatchEvent(new CustomEvent("masterlib:snapshot", {detail: data}));
}
function showPause() {
  if (registryPanel.open && !automatic.checked && !registryRequested) {
    const message = registryIssue ? registryIssue + " · " : "";
    setStatus(registryStatus, message + (registryData ? "Mode manuel · dernier relevé · " + snapshotLabel(registryData)
      : "Mode manuel · aucun relevé reçu."), Boolean(registryIssue) || registryData?.availability?.stale === true);
  }
  if (token && !observing()) setStatus(statusLine, "Lectures locales en pause" + (failures ? " · dernière connexion en échec" : "")
    + (lastData ? " · " + snapshotLabel(lastData) : ""), failures > 0 || lastData?.availability?.stale === true);
}
function schedule() {
  clearTimeout(timer);
  if (observing() && token) {
    const delay = Math.min(30000, 5000 * (2 ** Math.min(failures, 3)));
    timer = setTimeout(loadSnapshot, delay);
  }
}
async function loadSnapshot() {
  clearTimeout(timer);
  if (loading) return;
  if (!token) {
    setStatus(statusLine, "Ouvrir cette page avec le lien fourni par master web.", true);
    return;
  }
  loading = true;
  refresh.disabled = true;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 8000);
  try {
    const headers = {Authorization: "Bearer " + token};
    if (etag) headers["If-None-Match"] = etag;
    const response = await fetch("/api/snapshot", {
      headers, cache: "no-store", credentials: "omit", signal: controller.signal
    });
    if (response.status !== 304) {
      if (!response.ok) throw new Error("État indisponible (HTTP " + response.status + ").");
      const data = await response.json();
      render(data);
      etag = response.headers.get("ETag");
    } else if (lastData) {
      // Une vue rouverte ou rafraîchie manuellement doit aussi recevoir le cache confirmé.
      render(lastData);
    }
    failures = 0;
    const stale = lastData?.availability?.stale === true;
    setStatus(statusLine, stale ? "Connexion interrompue · dernier état conservé." :
      "État reçu · " + dateLabel(lastData?.metrics?.sampled_at), stale);
    if (!observing()) showPause();
  } catch (error) {
    document.dispatchEvent(new Event("masterlib:snapshot-unavailable"));
    failures++;
    const message = (error.message || "Connexion indisponible.");
    if (registryActive()) {
      registryRequested = false;
      registryIssue = message;
      setStatus(registryStatus, message + (registryData ? " · dernier relevé conservé · " + snapshotLabel(registryData) : ""), true);
    }
    for (const [panel, line] of [[incidentsPanel, incidentsStatus], [performancePanel, performanceStatus]]) {
      if (panel.open) setStatus(line, message + (lastData ? " · dernière vue conservée si disponible." : ""), true);
    }
    setStatus(statusLine, message + (lastData ? " Dernier état conservé." : ""), true);
  } finally {
    clearTimeout(timeout);
    loading = false;
    refresh.disabled = false;
    schedule();
  }
}
// UML garde son suivi lorsqu'il est visible, indépendamment du mode du registre.
document.addEventListener("masterlib:uml-follow", event => {
  if (event.detail === true && umlPanel.open && !document.hidden) loadSnapshot();
});
document.addEventListener("masterlib:uml-request-snapshot", () => {
  if (umlPanel.open && !document.hidden) loadSnapshot();
});
refresh.addEventListener("click", () => { registryRequested = true; loadSnapshot(); });
automatic.addEventListener("change", () => {
  if (automatic.checked && registryPanel.open && !document.hidden) loadSnapshot();
  else { showPause(); schedule(); }
});
for (const panel of panels) panel.addEventListener("toggle", () => {
  if (panel === registryPanel && panel.open && !registryData) registryRequested = true;
  if (panel.open && observing()) loadSnapshot();
  else { showPause(); schedule(); }
});
document.addEventListener("visibilitychange", () => {
  if (observing()) loadSnapshot();
  else { showPause(); schedule(); }
});
loadSnapshot();
