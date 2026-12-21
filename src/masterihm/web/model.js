"use strict";

(() => {
  const panel = document.getElementById("model-panel");
  const byId = id => document.getElementById("model-" + id);
  const map = byId("map"), breadcrumb = byId("breadcrumb"), details = byId("detail");
  const status = byId("status"), refresh = byId("refresh"), search = byId("search");
  const labels = {root: "Racine", directory: "Brique / dossier", module: "Module",
    file: "Fichier", manifest: "Manifeste", class: "Classe", function: "Fonction", method: "Méthode"};
  const PAGE = 48;
  let model = null, index = new Map(), current = "", page = 0, pending = null;
  let snapshot = null, stale = true, projection = null, cards = new Map();
  let view = {events: [], pulses: [], active: false}, layer = null, flowNote = null, pulseTimer = null;
  const svgNS = "http://www.w3.org/2000/svg";
  const runtime = byId("runtime");

  function element(tag, value = "", className = "") {
    const node = document.createElement(tag);
    node.textContent = value;
    if (className) node.className = className;
    return node;
  }
  function button(label, action, className = "") {
    const node = element("button", label, className);
    node.type = "button";
    node.addEventListener("click", action);
    return node;
  }
  function setTitle(name) {
    if (typeof name !== "string" || !name.trim()) return;
    document.title = name + " — Supervision";
    document.getElementById("app-title").textContent = name + " · Supervision";
  }
  function ancestry(id) {
    const chain = [];
    while (id && index.has(id)) {
      const entry = index.get(id);
      chain.unshift(entry);
      id = entry.parent;
    }
    return chain;
  }
  function indexModel(data) {
    const result = new Map();
    function visit(node, parent, scope, rootName, offset) {
      // Parent et ligne distinguent les homonymes ; pas de rapprochement lexical runtime.
      const id = parent + JSON.stringify([scope, node.kind, node.name, node.line ?? null, offset]);
      const entry = {node, id, parent, scope, rootName, children: []};
      result.set(id, entry);
      const occurrences = new Map();
      for (const child of node.children || []) {
        const signature = JSON.stringify([child.kind, child.name, child.line ?? null]);
        const n = occurrences.get(signature) || 0;
        occurrences.set(signature, n + 1);
        entry.children.push(visit(child, id, scope, rootName, n));
      }
      return id;
    }
    for (const root of data.roots) visit(root, "", root.scope, root.name, 0);
    return result;
  }
  function select(id) {
    current = id;
    search.value = "";
    page = 0;
    render();
  }
  function card(entry, extra = false) {
    const node = entry.node;
    const type = ["class", "method", "function"].includes(node.kind) ? "symbol" : node.kind;
    const control = button("", () => select(entry.id), "model-node " + type);
    control.append(element("span", node.name, "model-node-name"),
      element("small", labels[node.kind] || "Élément"));
    if (node.kind === "module")
      control.append(element("small", node.manifest ? "Manifeste présent" : "Sans manifeste"));
    if (entry.children.length)
      control.append(element("small", entry.children.length + " élément(s) · ouvrir"));
    if (node.line) control.append(element("small", "Ligne " + node.line));
    if (extra) control.append(element("small", entry.rootName + " / " + node.path));
    const badge = element("small", "", "model-registry-state");
    const activity = element("small", "", "model-activity");
    control.append(badge, activity);
    cards.set(entry.id, {control, badge, activity});
    control.title = entry.rootName + " / " + node.path + (node.line ? ":" + node.line : "");
    return control;
  }
  function tiles(ids) {
    const grid = element("div", "", "model-children");
    for (const id of ids) grid.append(card(index.get(id)));
    return grid;
  }
  function showPage(container, items, renderItem) {
    const pages = Math.max(1, Math.ceil(items.length / PAGE));
    page = Math.min(page, pages - 1);
    const grid = element("div", "", "model-children");
    for (const item of items.slice(page * PAGE, (page + 1) * PAGE)) grid.append(renderItem(item));
    container.append(grid);
    if (pages > 1) {
      const controls = element("div", "", "controls");
      const prev = button("Précédent", () => { page--; render(); });
      const next = button("Suivant", () => { page++; render(); });
      prev.disabled = page === 0;
      next.disabled = page >= pages - 1;
      controls.append(prev, element("span", "Page " + (page + 1) + " / " + pages
        + " · " + items.length + " éléments"), next);
      container.append(controls);
    }
  }
  function render() {
    map.replaceChildren();
    cards = new Map();
    layer = null;
    breadcrumb.replaceChildren(button("Ensemble", () => select("")));
    details.textContent = "";
    if (!model) return;
    for (const entry of ancestry(current)) breadcrumb.append(button(entry.node.name, () => select(entry.id)));
    const query = search.value.trim().toLocaleLowerCase();
    if (query) {
      const matches = [...index.values()].filter(e =>
        [e.node.name, e.node.path, e.rootName].some(value => value.toLocaleLowerCase().includes(query)));
      details.textContent = matches.length + " résultat(s) dans l’inventaire.";
      showPage(map, matches, e => card(e, true));
      finishRender();
      return;
    }
    if (!current || !index.has(current)) {
      const library = [...index.values()].find(e => !e.parent && e.scope === "masterlib");
      const app = [...index.values()].find(e => !e.parent && e.scope === "application");
      const children = library ? library.children.map(id => index.get(id)) : [];
      const overview = element("div", "", "model-overview");
      if (library) overview.append(card(library));
      const actors = element("div", "", "model-actors");
      for (const name of ["masterboot", "masterihm"]) {
        const entry = children.find(e => e.node.name === name);
        if (entry) {
          const item = card(entry);
          item.append(element("small", name === "masterboot" ? "Utilisateur · CLI" : "Utilisateur · interfaces"));
          actors.append(item);
        }
      }
      if (app) {
        const item = card(app);
        item.append(element("small", "APP_CORE"));
        actors.append(item);
      }
      overview.append(actors);
      const bus = children.find(e => e.node.name === "masterbus");
      if (bus) {
        const hub = card(bus);
        hub.append(element("small", "Broker · échanges observés"));
        overview.append(hub);
      }
      const others = children.filter(e => !["masterboot", "masterihm", "masterbus"].includes(e.node.name));
      if (others.length) overview.append(tiles(others.map(e => e.id)));
      map.append(overview);
      finishRender();
      return;
    }
    const entry = index.get(current);
    const branch = element("div", "", "model-branch model-focused");
    branch.append(card(entry));
    if (entry.children.length) showPage(branch, entry.children, id => card(index.get(id)));
    else branch.append(element("p", entry.node.detail || "Aucun sous-élément recensé."));
    map.append(branch);
    const node = entry.node;
    details.textContent = entry.rootName + " / " + node.path + (node.line ? " · ligne " + node.line : "")
      + (node.detail ? " · " + node.detail : "");
    finishRender();
  }

  function svg(tag, attrs = {}) {
    const n = document.createElementNS(svgNS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    return n;
  }
  function finishRender() {
    const aux = element("div", "", "model-aux");
    for (const [id, label] of [["@outside", "Hors branche"], ["@unknown", "Non associés"]]) {
      const control = element("div", "", "model-node model-aux-node");
      const activity = element("small", "", "model-activity");
      control.append(element("span", label, "model-node-name"), activity);
      control.hidden = true;
      cards.set(id, {control, activity});
      aux.append(control);
    }
    map.append(aux);
    layer = svg("svg", {class: "model-flows", "aria-hidden": "true"});
    map.append(layer);
    flowNote = element("p", "", "model-flow-note");
    map.append(flowNote);
    updateLive();
  }
  function updateLive() {
    if (!model || !layer || !panel.open || document.hidden) return;
    projection = MasterModelProjection.build(index, snapshot);
    for (const [id, card] of cards) {
      if (!card.badge) continue;
      const rows = projection.rollup.get(id) || [];
      const states = new Map();
      for (const {entry} of rows) {
        if (typeof entry.state === "string")
          states.set(entry.state, (states.get(entry.state) || 0) + 1);
      }
      card.badge.textContent = rows.length
        ? (stale ? "Dernier état · " : "") + [...states].sort().map(([s,n])=>s+" × "+n).join(" · ")
        : "";
    }
    renderRuntime();
    renderFlows();
  }
  function renderRuntime() {
    runtime.replaceChildren();
    runtime.append(element("p", !snapshot ? "Registre en attente." :
      (stale ? "Dernier registre reçu (connexion interrompue)." : "Registre · " + new Date(snapshot.snapshot.generated_at).toLocaleString()),
      "model-runtime-status"));
    if (!snapshot) return;
    const rows = current ? projection.rollup.get(current) || [] :
      [...projection.rollup.entries()].filter(([id]) => !index.get(id)?.parent).flatMap(([,r]) => r);
    const section = element("details", "", "model-runtime-list");
    section.append(element("summary", "Entrées du registre dans la branche ("+rows.length+")"));
    const entries = snapshot.snapshot.registry.entries;
    function describe(row) {
      const e = row.entry, parent = entries[e.parent_entry_id], m = row.metric;
      const parts = [e.nom, e.type, e.state, e.desired_state ? "souhaité : "+e.desired_state : "",
        parent ? "supervisé par : "+parent.nom : "", e.job_id ? "job : "+e.job_id : "",
        e.type === "job" && e.status ? "résultat du registre : "+e.status : "",
        e.pid != null ? "PID : "+e.pid : "", e.tid != null ? "TID : "+e.tid : "",
        m?.cpu_percent != null ? "CPU : "+m.cpu_percent+" %" : "",
        m?.memory_rss_bytes != null ? "RSS : "+(m.memory_rss_bytes/1048576).toFixed(1)+" Mio" : ""];
      return element("li", parts.filter(Boolean).join(" · "));
    }
    function appendRows(container, list) {
      const items = element("ul");
      for (const row of list.slice(0,40)) items.append(describe(row));
      container.append(items);
      if (list.length > 40) container.append(element("p", "40 premières entrées · voir le registre complet ci-dessus."));
    }
    appendRows(section, rows);
    const unknown = element("details", "", "model-runtime-list");
    unknown.append(element("summary", "Entrées sans association structurelle ("+projection.unknown.length+")"));
    appendRows(unknown, projection.unknown);
    // Garder les détails ouverts lors des mises à jour successives.
    section.open = runtimeOpen[0]; unknown.open = runtimeOpen[1];
    section.addEventListener("toggle", () => {runtimeOpen[0] = section.open;});
    unknown.addEventListener("toggle", () => {runtimeOpen[1] = unknown.open;});
    runtime.append(section, unknown);
  }
  const runtimeOpen = [false, false];

  function renderFlows(pulses = []) {
    if (!layer || !projection) return;
    clearTimeout(pulseTimer);
    pulseTimer = null;
    layer.replaceChildren();
    const visible = new Set([...cards.keys()].filter(id => !id.startsWith("@")));
    const hub = projection.lookup("masterlib", "masterbus");
    const target = (name, event) => projection.visibleTarget(projection.endpoint(name, event.source_node_id), visible);
    const groups = new Map(), counts = new Map();
    const events = view.active && panel.open && !document.hidden ? view.events : [];
    function mark(id) { if (id) counts.set(id, (counts.get(id) || 0) + 1); }
    for (const event of events) {
      const a = event.source ? target(event.source, event) : null;
      const b = event.recipient ? target(event.recipient, event) : null;
      // Toute observation provient du broker ; aucun appel interne n'est déduit.
      for (const id of new Set([a,b,visible.has(hub) ? hub : null])) mark(id);
      if (a && b && a !== b) {
        const key = JSON.stringify([a,b]);
        groups.delete(key);
        groups.set(key, {a,b,event});
      }
    }
    for (const [id, item] of cards) {
      const count = counts.get(id) || 0;
      if (id.startsWith("@")) item.control.hidden = !count;
      item.activity.textContent = count ? count+" événement(s) récent(s)" : "";
      item.control.classList.toggle("model-observed", count > 0);
      item.control.classList.toggle("model-pulsing", false);
    }
    flowNote.textContent = view.active ? events.length+" événements récents ("+(view.seconds || 30)+" s) · "
      +Math.min(40,groups.size)+"/"+groups.size+" flux distincts affichés" : "Échanges non observés dans cette vue.";
    if (!events.length) return;
    const rect = map.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    layer.setAttribute("viewBox", "0 0 "+rect.width+" "+rect.height);
    function geometry(id) {
      const r = cards.get(id)?.control.getBoundingClientRect();
      return r ? {x:r.left-rect.left+r.width/2,y:r.top-rect.top+r.height/2,w:r.width/2,h:r.height/2} : null;
    }
    function boundary(a,b) {
      const dx=b.x-a.x,dy=b.y-a.y;
      const t=Math.min(dx ? a.w/Math.abs(dx) : Infinity,dy ? a.h/Math.abs(dy) : Infinity,1);
      return (a.x+dx*t)+" "+(a.y+dy*t);
    }
    function path(a,b) {
      const first=geometry(a),last=geometry(b);
      if (!first || !last) return null;
      const middle=visible.has(hub) && a!==hub && b!==hub ? geometry(hub) : null;
      if (!middle && Math.abs(first.y-last.y) < Math.min(first.h,last.h)) {
        const y = Math.max(first.y+first.h,last.y+last.h)+9;
        return "M "+first.x+" "+(first.y+first.h)+" L "+first.x+" "+y+
          " L "+last.x+" "+y+" L "+last.x+" "+(last.y+last.h);
      }
      return "M "+boundary(first,middle||last)+(middle ? " L "+middle.x+" "+middle.y : "")+" L "+boundary(last,middle||first);
    }
    const defs=svg("defs");
    const colors={queued:"#9a6300",processing:"#315eb3",handled:"#168153",failed:"#ad3434",rejected:"#ad3434",discarded:"#ad3434"};
    const defaultColor="#607d92";
    for (const [i,color] of [...new Set([defaultColor,...Object.values(colors)])].entries()) {
      const marker=svg("marker",{id:"model-arrow-"+i,markerWidth:8,markerHeight:8,refX:8,refY:4,orient:"auto"});
      marker.append(svg("path",{d:"M0 0 L8 4 L0 8 Z",fill:color}));
      defs.append(marker);
    }
    layer.append(defs);
    const palette=[...new Set([defaultColor,...Object.values(colors)])];
    for (const {a,b,event} of [...groups.values()].slice(-40)) {
      const d=path(a,b); if (!d) continue;
      const color=colors[event.state]||defaultColor;
      const edge=svg("path",{d,fill:"none",stroke:color,"stroke-width":2,
        "marker-end":"url(#model-arrow-"+palette.indexOf(color)+")",
        "stroke-dasharray":["queued","rejected","discarded","failed"].includes(event.state) ? "6 3" : "none"});
      layer.append(edge);
    }
    const animated=svg("g"), pulsing = new Set();
    const animationMs = [250,500,800].includes(view.animationMs) ? view.animationMs : 800;
    for (const event of (globalThis.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches ? [] : pulses.slice(-30))) {
      if (!event.source || !event.recipient || event.state!=="queued") continue;
      const a=target(event.source,event), b=target(event.recipient,event);
      for (const id of [a,b,hub]) if (cards.has(id)) pulsing.add(cards.get(id).control);
      const d=a!==b ? path(a,b) : null;
      if (!d) continue;
      const dot=svg("circle",{r:4,fill:"#e49816",stroke:"white"});
      dot.append(svg("animateMotion",{path:d,dur:(animationMs/1000)+"s",fill:"freeze"}));
      animated.append(dot);
    }
    layer.append(animated);
    for (const control of pulsing) control.classList.toggle("model-pulsing", true);
    if (pulses.length) pulseTimer=setTimeout(()=>{
      animated.replaceChildren();
      for (const control of pulsing) control.classList.toggle("model-pulsing", false);
      pulseTimer=null;
    },animationMs+50);
  }

  function accept(data) {
    if (data.schema_version !== 1 || !Array.isArray(data.roots) || data.roots.length !== 2)
      throw new Error("Inventaire incompatible.");
    const previousPath = ancestry(current).map(e => e.id).reverse();
    const next = indexModel(data);
    model = data;
    index = next;
    current = previousPath.find(id => index.has(id)) || "";
    setTitle(data.app_name);
    const counts = data.counts || {};
    const omissions = Object.entries(data.omissions || {}).map(([why, n]) => why + " : " + n);
    status.textContent = (data.complete ? "Inventaire recensé" : "Inventaire partiel")
      + " · " + (counts.file || 0) + " fichiers de code · " + (counts.class || 0) + " classes · "
      + ((counts.function || 0) + (counts.method || 0)) + " fonctions et méthodes"
      + " · " + new Date(data.generated_at).toLocaleString()
      + (omissions.length ? " · Omissions : " + omissions.join(" ; ") : "");
    render();
  }
  async function load() {
    if (pending || !panel.open || document.hidden) return;
    const token = sessionStorage.getItem("masterlib.web.token");
    if (!token) { status.textContent = "Ouvrir avec le lien master web."; return; }
    const request = new AbortController();
    pending = request;
    refresh.disabled = true;
    const timeout = setTimeout(() => request.abort(), 8000);
    status.textContent = "Inventaire des sources…" + (model ? " Vue précédente conservée." : "");
    try {
      const response = await fetch("/api/model", {headers: {Authorization: "Bearer " + token},
        credentials: "omit", cache: "no-store", signal: request.signal});
      if (!response.ok) throw new Error("Inventaire indisponible (HTTP " + response.status + ").");
      const data = await response.json();
      if (pending === request && panel.open && !document.hidden) accept(data);
    } catch (error) {
      if (pending === request)
        status.textContent = (error.name === "AbortError" ? "Inventaire interrompu." : error.message)
          + (model ? " Dernière structure conservée." : "");
    } finally {
      clearTimeout(timeout);
      if (pending === request) { pending = null; refresh.disabled = false; }
    }
  }
  function visibility() {
    if (!panel.open || document.hidden) {
      if (pending) {
        pending.abort();
        pending = null;
        refresh.disabled = false;
        status.textContent = model ? "Dernière structure conservée." : "Inventaire en pause.";
      }
      view = {events: [], pulses: [], active: false};
      renderFlows();
    } else if (!model) load();
    else updateLive();
  }
  refresh.addEventListener("click", load);
  search.addEventListener("input", () => { page = 0; render(); });
  panel.addEventListener("toggle", visibility);
  document.addEventListener("visibilitychange", visibility);
  document.addEventListener("masterlib:snapshot", event => {
    snapshot = event.detail;
    stale = snapshot?.availability?.stale === true;
    if (!model) setTitle(snapshot?.snapshot?.app);
    updateLive();
  });
  document.addEventListener("masterlib:snapshot-unavailable", () => { stale = true; updateLive(); });
  document.addEventListener("masterlib:trace-view", event => {
    view = event.detail;
    renderFlows(view.pulses);
  });
  globalThis.addEventListener?.("resize", () => renderFlows());
  document.addEventListener("DOMContentLoaded", visibility);
})();
