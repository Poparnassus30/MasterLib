"use strict";

(() => {
  const byId = id => document.getElementById("trace-" + id);
  const enabled = byId("enabled"), supervision = byId("supervision"), latest = byId("latest");
  const clear = byId("clear-filter"), status = byId("status"), filter = byId("filter");
  const table = document.querySelector("#trace-table tbody");
  const panel = document.getElementById("model-panel");
  const visible = () => enabled.checked && !document.hidden && panel.open;
  const labels = {
    queued: "En attente", dequeued: "Retiré de la boîte", processing: "Traitement",
    handled: "Gestionnaire terminé", failed: "Échec du gestionnaire",
    ignored: "Ignoré", rejected: "Routage refusé", discarded: "Retiré de la boîte",
    no_subscribers: "Aucun abonné"
  };
  const noise = new Set(["ihm.snapshot", "ihm.snapshot.changed", "ihm.metrics"]);
  let session = null, cursor = null, events = [], gaps = 0, selectedTrace = null;
  let selectedComponent = null, selectedEvent = null, timer = null, controller = null;
  let generation = 0, available = false;

  function text(tag, value) {
    const node = document.createElement(tag);
    node.textContent = value || "—";
    return node;
  }
  function button(value, action) {
    const node = document.createElement("button");
    node.type = "button";
    node.textContent = value;
    node.addEventListener("click", action);
    return node;
  }
  function timeLabel(value) {
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? "—" : date.toLocaleTimeString();
  }
  function isVisible(event) {
    return (supervision.checked || !noise.has(event.topic))
      && (!selectedTrace || event.trace_id === selectedTrace)
      && (!selectedComponent || event.source === selectedComponent || event.recipient === selectedComponent);
  }
  function publishView(incoming = []) {
    const recent = visible() && available ? events.filter(isVisible).filter(event => {
      const age = Date.now() - Date.parse(event.timestamp);
      return Number.isFinite(age) && age >= -5000 && age <= 30000;
    }).slice(-250) : [];
    const pulses = visible() && available ? incoming.filter(event => {
      const age = Date.now() - Date.parse(event.timestamp);
      return event.state === "queued" && event.source && event.recipient && isVisible(event)
        && Number.isFinite(age) && age >= -1000 && age <= 3000;
    }).slice(-30) : [];
    document.dispatchEvent(new CustomEvent("masterlib:trace-view", {
      detail: {events: recent, pulses, active: visible() && available}
    }));
  }
  function clearView() {
    available = false;
    document.dispatchEvent(new CustomEvent("masterlib:trace-view", {
      detail: {events: [], pulses: [], active: false}
    }));
  }
  function cancelRequest() {
    generation++;
    clearTimeout(timer);
    timer = null;
    if (controller) controller.abort();
    controller = null;
    clearView();
  }
  function reset() {
    session = null; cursor = null; events = []; gaps = 0;
    selectedTrace = null; selectedComponent = null; selectedEvent = null;
    table.replaceChildren(); filter.replaceChildren();
    clear.disabled = true;
  }
  function renderTable() {
    table.replaceChildren();
    let shown = events.filter(isVisible).slice().reverse();
    if (latest.checked) {
      const seen = new Set();
      shown = shown.filter(event => {
        const key = JSON.stringify([event.message_id, event.recipient]);
        if (seen.has(key)) return false;
        seen.add(key);
        return true;
      });
    }
    shown = shown.slice(0, 120);
    for (const event of shown) {
      const row = document.createElement("tr");
      const endpointCell = name => {
        const cell = text("td", "");
        cell.replaceChildren();
        if (name) cell.append(button(name, () => { selectedComponent = name; render(); }));
        else cell.textContent = "—";
        return cell;
      };
      row.append(text("td", timeLabel(event.timestamp)), text("td", String(event.sequence)),
        endpointCell(event.source), endpointCell(event.recipient), text("td", event.topic),
        text("td", labels[event.state] || event.state));
      const trace = document.createElement("td");
      if (event.trace_id) trace.append(button(event.trace_id.slice(0, 8), () => {
        selectedTrace = event.trace_id; selectedEvent = event; latest.checked = false; render();
      }));
      else trace.textContent = "—";
      row.append(trace);
      table.append(row);
    }
    filter.replaceChildren();
    if (selectedTrace) filter.append(text("span", "Trace " + selectedTrace + " "));
    if (selectedComponent) filter.append(text("span", "Composant " + selectedComponent + " "));
    if (selectedEvent) {
      filter.append(text("span", " · Message " + (selectedEvent.message_id || "—")
        + " · Cause " + (selectedEvent.causation_id || "—")
        + " · Corrélation " + (selectedEvent.correlation_id || "—")
        + " · Job " + (selectedEvent.job_id || "—")
        + " · Type " + (selectedEvent.kind || "—")
        + " · Code " + (selectedEvent.code || "—")));
    }
    clear.disabled = !selectedTrace && !selectedComponent;
  }
  function render() { renderTable(); publishView(); }
  function accept(page) {
    const changed = session !== null && session !== page.session_id;
    if (changed) {
      events = []; selectedTrace = null; selectedComponent = null; selectedEvent = null;
      clearView();
    }
    if (page.gap || changed) gaps++;
    session = page.session_id;
    cursor = page.next_cursor;
    const incoming = Array.isArray(page.events) ? page.events : [];
    events = events.concat(incoming).slice(-600);
    renderTable();
    if (page.enabled) { available = true; publishView(!page.gap && !changed ? incoming : []); }
    else clearView();
    const suffix = gaps ? " · " + gaps + " interruption(s) ou perte(s) d’historique" : "";
    status.textContent = page.enabled
      ? "Observation active · séquence " + cursor + suffix
      : "Journal MasterBus désactivé." + suffix;
    return page.has_more === true;
  }
  async function poll() {
    if (!visible() || controller) return;
    const current = generation, request = new AbortController();
    controller = request;
    const timeout = setTimeout(() => request.abort(), 8000);
    let more = false;
    try {
      const query = session === null ? "" : "?after=" + encodeURIComponent(cursor)
        + "&session=" + encodeURIComponent(session);
      const token = sessionStorage.getItem("masterlib.web.token");
      const response = await fetch("/api/trace" + query, {
        headers: {Authorization: "Bearer " + token}, credentials: "omit", cache: "no-store",
        signal: request.signal
      });
      if (!response.ok) throw new Error("Trace indisponible (HTTP " + response.status + ").");
      const page = await response.json();
      if (current !== generation || !enabled.checked) return;
      more = accept(page);
    } catch (error) {
      if (current === generation && enabled.checked) {
        status.textContent = (error.message || "Trace indisponible.") + " Nouvelle tentative.";
        clearView();
      }
    } finally {
      clearTimeout(timeout);
      if (controller === request) controller = null;
      if (current === generation && visible()) {
        timer = setTimeout(poll, more ? 750 : 1000);
      }
    }
  }
  enabled.addEventListener("change", () => {
    cancelRequest();
    reset();
    byId("results").hidden = !enabled.checked;
    if (visible()) {
      status.textContent = "Connexion au journal…";
      poll();
    } else status.textContent = enabled.checked ? "Observation en pause." : "Observation désactivée.";
  });
  supervision.addEventListener("change", render);
  latest.addEventListener("change", renderTable);
  clear.addEventListener("click", () => {
    selectedTrace = null; selectedComponent = null; selectedEvent = null; render();
  });
  document.addEventListener("visibilitychange", () => {
    if (!enabled.checked) return;
    cancelRequest();
    if (!visible()) status.textContent = "Observation en pause.";
    else { status.textContent = "Reprise de l’observation…"; poll(); }
  });
  panel.addEventListener("toggle", () => {
    if (!enabled.checked) return;
    cancelRequest();
    if (visible()) { status.textContent = "Reprise de l’observation…"; poll(); }
    else status.textContent = "Observation en pause (panneau replié).";
  });
})();
