"use strict";

(() => {
  const byId = id => document.getElementById("uml-" + id);
  const job = byId("job"), load = byId("load"), links = byId("links");
  const status = byId("status"), breadcrumb = byId("breadcrumb"), graph = byId("graph");
  const detail = byId("detail"), previous = byId("prev"), next = byId("next");
  const pageLabel = byId("page");
  const external = "@external", pageSize = 36;
  const kinds = {
    inheritance: "Héritage", composition: "Composition", aggregation: "Agrégation",
    association: "Association", import: "Import"
  };
  const ns = "http://www.w3.org/2000/svg";
  let data = null, packages = new Set(), classes = new Map(), scope = "", page = 0;
  let selected = null, jobs = new Set(), request = null, detailLimit = 100;

  function svg(tag, attributes = {}, text = null) {
    const element = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, String(value));
    if (text !== null) element.textContent = text;
    return element;
  }
  function button(label, action) {
    const element = document.createElement("button");
    element.type = "button";
    element.textContent = label;
    element.addEventListener("click", action);
    return element;
  }
  function text(tag, value) {
    const element = document.createElement(tag);
    element.textContent = value;
    return element;
  }
  function nameOf(id) {
    if (id === external) return "Types sans paquet identifié";
    if (id.startsWith("c:") || id.startsWith("p:")) return id.slice(2);
    return id;
  }
  function reset() {
    data = null; packages = new Set(); classes = new Map();
    scope = ""; page = 0; selected = null; detailLimit = 100;
    graph.replaceChildren(); breadcrumb.replaceChildren(); detail.replaceChildren();
    pageLabel.textContent = ""; previous.disabled = true; next.disabled = true;
  }
  function updateJobs(snapshot) {
    const entries = Object.values(snapshot?.registry?.entries || {});
    const found = entries.filter(e => e.type === "job" && e.module_id === "pyreverse"
      && e.status === "completed" && typeof e.job_id === "string"
      && Array.isArray(e.artifacts)
      && e.artifacts.some(a => a.format === "dot" && /^classes_[A-Za-z0-9_.-]+-full\.dot$/.test(a.name))
      && e.artifacts.some(a => a.format === "dot" && /^packages_[A-Za-z0-9_.-]+-full\.dot$/.test(a.name)))
      .sort((a, b) => String(b.finished_at || "").localeCompare(String(a.finished_at || "")));
    const nextJobs = new Set(found.map(e => e.job_id));
    if (nextJobs.size === jobs.size && [...nextJobs].every(id => jobs.has(id))) return;
    const old = job.value;
    jobs = nextJobs;
    job.replaceChildren();
    for (const entry of found) {
      const option = document.createElement("option");
      option.value = entry.job_id;
      option.textContent = entry.job_id.slice(0, 8) + " · " + (entry.finished_at || "date inconnue");
      job.append(option);
    }
    if (jobs.has(old)) job.value = old;
    load.disabled = !jobs.size;
    if (data && !jobs.has(data.job_id)) {
      reset();
      status.textContent = "Le job affiché a quitté le registre courant.";
    } else if (!data) {
      status.textContent = jobs.size ? "Choisir un job et afficher son graphe." :
        "Aucun job Pyreverse full terminé dans le registre courant.";
    }
  }
  function install(graphData) {
    reset();
    data = graphData;
    for (const item of data.packages) {
      let name = item.name;
      while (name) {
        packages.add(name);
        name = name.includes(".") ? name.slice(0, name.lastIndexOf(".")) : "";
      }
    }
    for (const item of data.classes) classes.set(item.id, item);
    render();
  }
  function childOf(name, parent) {
    if (!parent) return name.split(".")[0];
    if (!name.startsWith(parent + ".")) return null;
    return parent + "." + name.slice(parent.length + 1).split(".")[0];
  }
  function itemsAt(parent) {
    const result = [];
    if (parent === external) {
      if (links.value === "classes")
        for (const item of classes.values()) if (!item.module) result.push(item.id);
    } else {
      const children = new Set();
      for (const name of packages) {
        const child = childOf(name, parent);
        if (child) children.add("p:" + child);
      }
      result.push(...children);
      if (parent && links.value === "classes") {
        for (const item of classes.values()) if (item.module === parent) result.push(item.id);
      } else if (!parent && links.value === "classes" && [...classes.values()].some(item => !item.module))
        result.push(external);
    }
    return result.sort((a, b) => {
      const groupA = a.startsWith("p:") || a === external, groupB = b.startsWith("p:") || b === external;
      return groupA !== groupB ? (groupA ? -1 : 1) : nameOf(a).localeCompare(nameOf(b));
    });
  }
  function visibleId(id, parent) {
    if (id.startsWith("c:")) {
      const item = classes.get(id);
      if (!item) return null;
      if (!item.module) return parent === external ? id : (!parent ? external : null);
      if (item.module === parent) return id;
      const child = parent === external ? null : childOf(item.module, parent);
      return child ? "p:" + child : null;
    }
    if (id.startsWith("p:") && parent !== external) {
      const child = childOf(id.slice(2), parent);
      return child ? "p:" + child : null;
    }
    return null;
  }
  function navigate(id) {
    detailLimit = 100;
    if (id === external) { scope = external; selected = null; page = 0; }
    else if (id.startsWith("p:")) { scope = id.slice(2); selected = null; page = 0; }
    else if (classes.has(id)) {
      links.value = "classes";
      scope = classes.get(id).module || external;
      selected = id;
      const index = itemsAt(scope).indexOf(id);
      page = index < 0 ? 0 : Math.floor(index / pageSize);
    }
    render();
  }
  function goScope(parent) { scope = parent; selected = null; page = 0; detailLimit = 100; render(); }
  function renderBreadcrumb() {
    breadcrumb.replaceChildren(button("Ensemble", () => goScope("")));
    if (scope === external) breadcrumb.append(text("span", " / Types sans paquet identifié"));
    else if (scope) {
      const parts = scope.split(".");
      for (let i = 0; i < parts.length; i++) {
        const target = parts.slice(0, i + 1).join(".");
        breadcrumb.append(text("span", " / "), button(parts[i], () => goScope(target)));
      }
    }
  }
  function shortLabel(id) {
    if (id === external) return "Types sans paquet identifié";
    const name = nameOf(id);
    return name.split(".").at(-1);
  }
  function borderPoint(a, b) {
    const dx = b.x - a.x, dy = b.y - a.y;
    if (!dx && !dy) return a;
    const factor = Math.min(dx ? 91 / Math.abs(dx) : Infinity, dy ? 22 / Math.abs(dy) : Infinity);
    return {x: a.x + dx * factor, y: a.y + dy * factor};
  }
  function renderGraph(visible) {
    graph.replaceChildren();
    if (!visible.length) {
      graph.setAttribute("viewBox", "0 0 300 60");
      graph.append(svg("text", {x: 12, y: 30}, "Aucun élément dans ce niveau."));
      return;
    }
    const cols = Math.min(4, Math.max(1, Math.ceil(Math.sqrt(visible.length))));
    const rows = Math.ceil(visible.length / cols), width = cols * 224 + 20, height = rows * 84 + 24;
    graph.setAttribute("viewBox", "0 0 " + width + " " + height);
    const defs = svg("defs");
    const markers = {
      inheritance: "M 1 1 L 11 6 L 1 11 Z",
      composition: "M 1 6 L 6 1 L 11 6 L 6 11 Z",
      aggregation: "M 1 6 L 6 1 L 11 6 L 6 11 Z",
      association: "M 1 1 L 11 6 L 1 11",
      import: "M 1 1 L 11 6 L 1 11"
    };
    for (const [kind, shape] of Object.entries(markers)) {
      const marker = svg("marker", {
        id: "uml-arrow-" + kind, viewBox: "0 0 12 12", refX: 11, refY: 6,
        markerWidth: 8, markerHeight: 8, orient: "auto"
      });
      marker.append(svg("path", {d: shape, class: "uml-marker uml-marker-" + kind}));
      defs.append(marker);
    }
    graph.append(defs);
    const positions = new Map(visible.map((id, i) => [id, {
      x: 122 + (i % cols) * 224, y: 52 + Math.floor(i / cols) * 84
    }]));
    const group = new Map();
    const prefix = links.value === "packages" ? "p:" : "c:";
    for (const edge of data.relations) {
      if (!edge.source.startsWith(prefix)) continue;
      const a = visibleId(edge.source, scope), b = visibleId(edge.target, scope);
      if (!a || !b || a === b || !positions.has(a) || !positions.has(b)) continue;
      const key = JSON.stringify([a, b, edge.kind]);
      if (!group.has(key)) group.set(key, {a, b, kind: edge.kind, count: 0});
      group.get(key).count++;
    }
    for (const edge of group.values()) {
      const a = positions.get(edge.a), b = positions.get(edge.b);
      const start = borderPoint(a, b), end = borderPoint(b, a);
      const line = svg("path", {
        d: "M " + start.x + " " + start.y + " L " + end.x + " " + end.y,
        class: "uml-edge uml-" + edge.kind, "marker-end": "url(#uml-arrow-" + edge.kind + ")"
      });
      line.append(svg("title", {}, kinds[edge.kind] + " · " + edge.count));
      graph.append(line);
    }
    for (const id of visible) {
      const p = positions.get(id), label = shortLabel(id);
      const group = svg("g", {
        class: "uml-node" + (id === selected ? " selected" : ""), role: "button", tabindex: 0,
        "aria-label": nameOf(id)
      });
      group.append(svg("title", {}, nameOf(id)));
      group.append(svg("rect", {x: p.x - 91, y: p.y - 22, width: 182, height: 44, rx: 17,
        class: id.startsWith("c:") ? "uml-class" : "uml-package"}));
      group.append(svg("text", {x: p.x, y: p.y + 5, "text-anchor": "middle"},
        label.length > 23 ? label.slice(0, 21) + "…" : label));
      group.addEventListener("click", () => navigate(id));
      group.addEventListener("keydown", event => {
        if (event.key === "Enter" || event.key === " ") { event.preventDefault(); navigate(id); }
      });
      graph.append(group);
    }
  }
  function renderDetail() {
    detail.replaceChildren();
    if (!data) return;
    if (!selected || !classes.has(selected)) {
      detail.append(text("p", data.classes.length + " classes ou types · " + data.packages.length
        + " paquets · " + data.relations.length + " relations dans le DOT."));
      for (const source of data.sources) {
        detail.append(text("p", source.role + " · Git " + (source.commit || "inconnu")
          + (source.dirty === true ? " · modifications locales" : "")
          + " · SHA-256 " + (source.sha256 || "inconnu")));
      }
      if (data.sources_changed_during_analysis) {
        detail.append(text("p", "Les sources ont changé pendant l’analyse."));
      }
      if (links.value === "packages" && scope && scope !== external) {
        const prefix = "p:" + scope;
        const inside = id => id === prefix || id.startsWith(prefix + ".");
        renderRelations(data.relations.filter(e => e.kind === "import" && (inside(e.source) || inside(e.target))));
      }
      return;
    }
    const item = classes.get(selected);
    detail.append(text("h3", item.name));
    if (!item.declared) detail.append(text("p", "Type référencé sans déclaration dans ce graphe."));
    if (item.ambiguous === true && Array.isArray(item.variants)) {
      detail.append(text("p", "Identifiant synthétique ambigu : " + item.variants.length
        + " déclarations distinctes dans Pyreverse. Les relations ne distinguent pas les variantes."));
      item.variants.forEach((variant, index) => {
        const panel = document.createElement("details");
        panel.append(text("summary", "Déclaration " + (index + 1)));
        renderMembers(panel, variant);
        detail.append(panel);
      });
    } else {
      renderMembers(detail, item);
    }
    renderRelations(data.relations.filter(e => e.source === selected || e.target === selected));
  }
  function renderMembers(parent, item) {
    for (const [label, values] of [["Attributs", item.attributes], ["Méthodes", item.methods]]) {
      if (!values?.length) continue;
      parent.append(text("h4", label));
      const list = document.createElement("ul");
      for (const value of values) list.append(text("li", value));
      parent.append(list);
    }
  }
  function renderRelations(edges) {
    detail.append(text("h4", "Relations · " + edges.length));
    const list = document.createElement("ul");
    for (const edge of edges.slice(0, detailLimit)) {
      const row = document.createElement("li");
      row.append(document.createTextNode(kinds[edge.kind] + " · " + nameOf(edge.source)
        + " → " + nameOf(edge.target) + (edge.label ? " · " + edge.label : "") + " "));
      for (const endpoint of new Set([edge.source, edge.target])) {
        if (endpoint !== selected) row.append(button(nameOf(endpoint), () => navigate(endpoint)));
      }
      list.append(row);
    }
    detail.append(list);
    if (edges.length > detailLimit) detail.append(button("Afficher la suite", () => {
      detailLimit += 100; renderDetail();
    }));
  }
  function render() {
    if (!data) return;
    renderBreadcrumb();
    const all = itemsAt(scope);
    const pages = Math.max(1, Math.ceil(all.length / pageSize));
    page = Math.min(page, pages - 1);
    previous.disabled = page === 0; next.disabled = page >= pages - 1;
    pageLabel.textContent = "Page " + (page + 1) + " / " + pages + " · " + all.length + " éléments";
    renderGraph(all.slice(page * pageSize, (page + 1) * pageSize));
    renderDetail();
  }
  load.addEventListener("click", async () => {
    if (!jobs.has(job.value)) return;
    if (request) request.abort();
    const controller = new AbortController();
    request = controller;
    status.textContent = "Chargement du graphe…";
    try {
      const token = sessionStorage.getItem("masterlib.web.token");
      const response = await fetch("/api/uml?job_id=" + encodeURIComponent(job.value), {
        headers: {Authorization: "Bearer " + token}, credentials: "omit", cache: "no-store",
        signal: controller.signal
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Graphe indisponible.");
      if (request !== controller || !jobs.has(result.job_id)) return;
      install(result);
      status.textContent = "Graphe statique du job " + result.job_id + ".";
    } catch (error) {
      if (request === controller && error.name !== "AbortError") {
        status.textContent = error.message || "Graphe indisponible.";
      }
    } finally { if (request === controller) request = null; }
  });
  links.addEventListener("change", () => {
    selected = null; page = 0; detailLimit = 100;
    if (scope === external) scope = "";
    render();
  });
  previous.addEventListener("click", () => { if (page > 0) { page--; render(); } });
  next.addEventListener("click", () => { page++; render(); });
  job.addEventListener("change", () => {
    if (request) { request.abort(); request = null; }
    status.textContent = data ? "Graphe affiché du job " + data.job_id + "." : "Job sélectionné.";
  });
  document.addEventListener("masterlib:snapshot", event => updateJobs(event.detail.snapshot));
})();
