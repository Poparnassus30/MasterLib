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
      return;
    }
    if (!current || !index.has(current)) {
      const branches = element("div", "", "model-branches");
      for (const entry of index.values()) {
        if (entry.parent) continue;
        const branch = element("div", "", "model-branch");
        branch.append(card(entry));
        if (entry.children.length) branch.append(tiles(entry.children.slice(0, PAGE)));
        if (entry.children.length > PAGE) branch.append(button("Voir toute la branche", () => select(entry.id)));
        if (!entry.children.length) branch.append(element("p", "Aucune source recensée dans ce périmètre."));
        branches.append(branch);
      }
      map.append(branches);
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
    } else if (!model) load();
  }
  refresh.addEventListener("click", load);
  search.addEventListener("input", () => { page = 0; render(); });
  panel.addEventListener("toggle", visibility);
  document.addEventListener("visibilitychange", visibility);
  document.addEventListener("masterlib:snapshot", event => {
    if (!model) setTitle(event.detail?.snapshot?.app);
  });
  document.addEventListener("DOMContentLoaded", visibility);
})();
