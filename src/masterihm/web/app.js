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
const collapsed = new Set();
const metricCells = new Map();
let lastData = null;
let position = null;
let etag = null;
let timer = null;
let loading = false;
let umlFollowing = false;
let failures = 0;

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
  summary.replaceChildren();
  for (const [label, value] of values) summary.append(cell(label, "dt"), cell(value, "dd"));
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
            renderRegistry(lastData);
            metricCellsUpdate(lastData);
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

function render(data) {
  const next = data.stream_id + ":" + data.revision;
  lastData = data;
  if (next !== position) {
    renderRegistry(data);
    renderIncidents(data);
    position = next;
  }
  renderSummary(data);
  metricCellsUpdate(data);
  document.dispatchEvent(new CustomEvent("masterlib:snapshot", {detail: data}));
}
function showStatus(message, stale = false) {
  statusLine.textContent = message;
  statusLine.classList.toggle("stale", stale);
}
function schedule() {
  clearTimeout(timer);
  if ((automatic.checked || umlFollowing) && !document.hidden && token) {
    const delay = Math.min(30000, 5000 * (2 ** Math.min(failures, 3)));
    timer = setTimeout(loadSnapshot, delay);
  }
}
async function loadSnapshot() {
  clearTimeout(timer);
  if (loading) return;
  if (!token) {
    showStatus("Ouvrir cette page avec le lien fourni par master web.", true);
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
      // La confirmation conditionnelle peut rétablir les commandes après
      // une erreur HTTP même si la projection n'a pas encore changé.
      document.dispatchEvent(new CustomEvent("masterlib:snapshot", {detail: lastData}));
    }
    failures = 0;
    const stale = lastData?.availability?.stale === true;
    const label = automatic.checked ? "État reçu" : umlFollowing ? "Suivi UML" : "Actualisation manuelle";
    showStatus(stale ? "Connexion interrompue · dernier état conservé." : label + " · " + dateLabel(lastData?.metrics?.sampled_at), stale);
  } catch (error) {
    document.dispatchEvent(new Event("masterlib:snapshot-unavailable"));
    failures++;
    showStatus((error.message || "Connexion indisponible.") + (lastData ? " Dernier état conservé." : ""), true);
  } finally {
    clearTimeout(timeout);
    loading = false;
    refresh.disabled = false;
    schedule();
  }
}
document.addEventListener("masterlib:uml-follow", event => {
  umlFollowing = event.detail === true;
  if (umlFollowing && !document.hidden) loadSnapshot();
  else if (!automatic.checked) clearTimeout(timer);
});
document.addEventListener("masterlib:uml-request-snapshot", () => loadSnapshot());
refresh.addEventListener("click", loadSnapshot);
automatic.addEventListener("change", () => {
  clearTimeout(timer);
  if ((automatic.checked || umlFollowing) && !document.hidden) loadSnapshot();
  else if (!automatic.checked && lastData) {
    showStatus("Actualisation manuelle · dernier relevé " + dateLabel(lastData.metrics?.sampled_at),
      lastData.availability?.stale === true);
  }
});
document.addEventListener("visibilitychange", () => {
  clearTimeout(timer);
  if (!document.hidden && (automatic.checked || umlFollowing)) loadSnapshot();
});
loadSnapshot();
