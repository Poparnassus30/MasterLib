"use strict";

(() => {
  const byId = id => document.getElementById("trace-" + id);
  const enabled = byId("enabled"), supervision = byId("supervision"), latest = byId("latest");
  const clear = byId("clear-filter"), status = byId("status"), filter = byId("filter");
  const graph = byId("graph"), table = document.querySelector("#trace-table tbody");
  const panel = document.getElementById("model-panel");
  const visible = () => enabled.checked && !document.hidden && panel.open;
  const ns = "http://www.w3.org/2000/svg";
  const labels = {
    queued: "En attente", dequeued: "Retiré de la boîte", processing: "Traitement",
    handled: "Gestionnaire terminé", failed: "Échec du gestionnaire",
    ignored: "Ignoré", rejected: "Routage refusé", discarded: "Retiré de la boîte",
    no_subscribers: "Aucun abonné"
  };
  const noise = new Set(["ihm.snapshot", "ihm.snapshot.changed", "ihm.metrics"]);
  let session = null, cursor = null, events = [], gaps = 0, selectedTrace = null;
  let selectedComponent = null, selectedEvent = null, timer = null, controller = null;
  let generation = 0, frame = null, pulses = [], positions = new Map(), pulseLayer = null;

  function svg(tag, attrs = {}, value = null) {
    const node = document.createElementNS(ns, tag);
    for (const [key, val] of Object.entries(attrs)) node.setAttribute(key, String(val));
    if (value !== null) node.textContent = value;
    return node;
  }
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
  function stopFrame() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null; pulses = [];
    if (pulseLayer) pulseLayer.replaceChildren();
  }
  function cancelRequest() {
    generation++;
    clearTimeout(timer);
    timer = null;
    if (controller) controller.abort();
    controller = null;
    stopFrame();
  }
  function reset() {
    session = null; cursor = null; events = []; gaps = 0;
    selectedTrace = null; selectedComponent = null; selectedEvent = null;
    positions = new Map(); pulseLayer = null;
    graph.replaceChildren(); table.replaceChildren(); filter.replaceChildren();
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
      row.append(text("td", timeLabel(event.timestamp)), text("td", String(event.sequence)),
        text("td", event.source), text("td", event.recipient), text("td", event.topic),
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
  function clip(a, b) {
    const dx = b.x - a.x, dy = b.y - a.y;
    if (!dx && !dy) return a;
    const k = Math.min(dx ? 72 / Math.abs(dx) : Infinity, dy ? 19 / Math.abs(dy) : Infinity);
    return {x: a.x + dx * k, y: a.y + dy * k};
  }
  function shortName(name) {
    const parts = name.split(".");
    const label = parts.slice(-2).join(".");
    return label.length > 23 ? label.slice(0, 20) + "…" : label;
  }
  function drawGraph() {
    graph.replaceChildren();
    positions = new Map();
    graph.setAttribute("viewBox", "0 0 1000 540");
    const relevant = events.filter(isVisible).slice(-250);
    const recent = relevant.filter(e => {
      const age = Date.now() - Date.parse(e.timestamp);
      return Number.isFinite(age) && age >= -5000 && age <= 30000;
    });
    const components = new Set();
    for (const event of [...recent].reverse()) {
      if (event.source && components.size < 16) components.add(event.source);
      if (event.recipient && components.size < 16) components.add(event.recipient);
    }
    if (!components.size) {
      graph.append(svg("text", {x: 500, y: 270, "text-anchor": "middle", class: "trace-empty"},
        "En attente d’échanges observés"));
      pulseLayer = null;
      return;
    }
    const names = [...components].sort();
    names.forEach((name, i) => {
      const angle = -Math.PI / 2 + i * 2 * Math.PI / names.length;
      positions.set(name, names.length === 1 ? {x: 500, y: 270} :
        {x: 500 + 405 * Math.cos(angle), y: 270 + 210 * Math.sin(angle)});
    });
    const defs = svg("defs"), marker = svg("marker", {
      id: "trace-arrow", viewBox: "0 0 10 10", refX: 9, refY: 5,
      markerWidth: 6, markerHeight: 6, orient: "auto"
    });
    marker.append(svg("path", {d: "M 0 0 L 10 5 L 0 10 Z", class: "trace-arrow"}));
    defs.append(marker); graph.append(defs);
    const edges = new Map();
    for (const event of recent) {
      if (event.source && event.recipient && event.source !== event.recipient
          && positions.has(event.source) && positions.has(event.recipient)) {
        edges.set(JSON.stringify([event.source, event.recipient]), event);
      }
    }
    for (const event of edges.values()) {
      const a = positions.get(event.source), b = positions.get(event.recipient);
      const start = clip(a, b), end = clip(b, a);
      const path = svg("path", {
        d: "M " + start.x + " " + start.y + " L " + end.x + " " + end.y,
        class: "trace-edge trace-state-" + (Object.hasOwn(labels, event.state) ? event.state : "unknown"),
        "marker-end": "url(#trace-arrow)"
      });
      path.append(svg("title", {}, event.source + " → " + event.recipient + " · "
        + (labels[event.state] || event.state)));
      graph.append(path);
    }
    pulseLayer = svg("g", {class: "trace-pulses"});
    graph.append(pulseLayer);
    for (const [name, point] of positions) {
      const group = svg("g", {
        class: "trace-node" + (selectedComponent === name ? " selected" : ""),
        role: "button", tabindex: 0, "aria-label": "Filtrer " + name
      });
      group.append(svg("title", {}, name), svg("rect", {
        x: point.x - 72, y: point.y - 19, width: 144, height: 38, rx: 17
      }), svg("text", {x: point.x, y: point.y + 4, "text-anchor": "middle"}, shortName(name)));
      const choose = () => { selectedComponent = name; render(); };
      group.addEventListener("click", choose);
      group.addEventListener("keydown", event => {
        if (event.key === "Enter" || event.key === " ") { event.preventDefault(); choose(); }
      });
      graph.append(group);
    }
  }
  function animate() {
    frame = null;
    if (!visible() || !pulseLayer) { stopFrame(); return; }
    const now = performance.now();
    pulses = pulses.filter(p => now - p.start < 800
      && positions.has(p.source) && positions.has(p.recipient));
    pulseLayer.replaceChildren();
    for (const pulse of pulses) {
      const a = positions.get(pulse.source), b = positions.get(pulse.recipient);
      const progress = Math.max(0, (now - pulse.start) / 800);
      pulseLayer.append(svg("circle", {
        cx: a.x + (b.x - a.x) * progress, cy: a.y + (b.y - a.y) * progress,
        r: 5, class: "trace-pulse"
      }));
    }
    if (pulses.length) frame = requestAnimationFrame(animate);
  }
  function render() { renderTable(); drawGraph(); }
  function accept(page) {
    const changed = session !== null && session !== page.session_id;
    if (changed) {
      events = []; selectedTrace = null; selectedComponent = null; selectedEvent = null;
      stopFrame();
    }
    if (page.gap || changed) gaps++;
    session = page.session_id;
    cursor = page.next_cursor;
    const incoming = Array.isArray(page.events) ? page.events : [];
    events = events.concat(incoming).slice(-600);
    render();
    if (!page.gap && !changed) {
      for (const event of incoming) {
        const age = Date.now() - Date.parse(event.timestamp);
        if (event.state === "queued" && event.source && event.recipient && isVisible(event)
            && Number.isFinite(age) && age >= -1000 && age <= 3000) {
          pulses.push({source: event.source, recipient: event.recipient, start: performance.now()});
        }
      }
      pulses = pulses.slice(-30);
      if (pulses.length && frame === null) frame = requestAnimationFrame(animate);
    }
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
        stopFrame();
        drawGraph();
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
    for (const id of ["canvas", "legend", "results"]) byId(id).hidden = !enabled.checked;
    if (visible()) {
      status.textContent = "Connexion au journal…";
      poll();
    } else status.textContent = enabled.checked ? "Observation en pause." : "Observation désactivée.";
  });
  supervision.addEventListener("change", () => { stopFrame(); render(); });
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
  drawGraph();
})();
