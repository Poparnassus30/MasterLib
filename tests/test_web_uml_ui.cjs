/* Le vrai script UML dans une fixture DOM minimale ; pas de dépendance npm. */
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const script = fs.readFileSync(path.join(__dirname, "../src/masterihm/web/uml.js"), "utf8");
const flush = () => new Promise(resolve => setImmediate(resolve));

class Element {
  constructor(tag = "") {
    this.tag = tag; this.children = []; this.listeners = {};
    this.value = ""; this.textContent = ""; this.disabled = false;
  }
  append(...children) {
    this.children.push(...children);
    if (!this.value && this.tag === "select" && children[0]) this.value = children[0].value;
  }
  replaceChildren(...children) {
    this.children = []; if (this.tag === "select") this.value = "";
    this.append(...children);
  }
  addEventListener(name, fn) { this.listeners[name] = fn; }
  setAttribute(name, value) { this[name] = value; }
}

function setup() {
  const elements = new Map(), listeners = {}, calls = [];
  const doc = {
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, new Element(id === "uml-job" ? "select" : ""));
      return elements.get(id);
    },
    createElement: tag => new Element(tag),
    createElementNS: (_, tag) => new Element(tag),
    addEventListener: (name, fn) => { listeners[name] = fn; },
    dispatchEvent: event => { if (listeners[event.type]) listeners[event.type](event); }
  };
  const get = id => doc.getElementById("uml-" + id);
  get("panel").open = true;
  get("links").value = "classes";
  get("refresh").disabled = true;
  let nextId = "job-new";
  let postResolve = null;
  let graphFailure = null;
  let graphDelay = false, graphResolve = null;
  vm.runInNewContext(script, {
    document: doc, sessionStorage: {getItem: () => "secret"},
    AbortController, setTimeout, clearTimeout, Event,
    CustomEvent: class { constructor(type, options) { this.type = type; this.detail = options.detail; } },
    fetch: async (url, opts) => {
      calls.push({url, opts});
      if (opts.method === "POST") {
        await new Promise(resolve => { postResolve = resolve; });
        return {ok: true, json: async () => ({accepted: true, job_id: nextId})};
      }
      const id = decodeURIComponent(url.split("=")[1]);
      if (graphDelay) await new Promise(resolve => { graphResolve = resolve; });
      return {ok: id !== graphFailure, json: async () => ({
        job_id: id, error: "Rapport indisponible", classes: [],
        packages: [{id:"p:example", name:"example"}], relations: [], sources: [],
      })};
    },
  });
  const entry = (id, status, action = false) => ({
    type: "job", module_id: "pyreverse", job_id: id, status,
    state: status === "completed" || status === "cancelled" ? "STOPPED" : status === "failed" ? "ERROR" : "RUNNING",
    action: action ? "uml.refresh" : undefined, created_at: id, finished_at: id,
    artifacts: status === "completed" ? [
      {name:"classes_example-full.dot",format:"dot"}, {name:"packages_example-full.dot",format:"dot"},
    ] : []
  });
  function snapshot(entries, stale = false) {
    doc.dispatchEvent({type:"masterlib:snapshot", detail:{
      availability:{connected:!stale,stale}, snapshot:{kernel:{pid:1},registry:{
        entries:Object.fromEntries(entries.map(e=>[e.job_id,e])),
      }},
    }});
  }
  return {get, calls, entry, snapshot, resolve: () => postResolve(), next: id => {nextId = id;},
    graphFailure: id => {graphFailure = id;}, unavailable: () => doc.dispatchEvent({type:"masterlib:snapshot-unavailable"}),
    toggle: open => {get("panel").open = open; get("panel").listeners.toggle();},
    delayGraph: value => {graphDelay = value;}, resolveGraph: () => graphResolve() };
}

test("actualisation avec suivi, double clic neutralisé et remplacement automatique", async () => {
  const ui = setup();
  ui.snapshot([]);
  assert.equal(ui.get("refresh").disabled, false);
  const pending = ui.get("refresh").listeners.click();
  await ui.get("refresh").listeners.click();
  assert.equal(ui.calls.length, 1);
  assert.equal(ui.calls[0].opts.body, "{}");
  ui.resolve(); await pending;
  assert.equal(ui.get("refresh").disabled, true);
  ui.snapshot([ui.entry("job-new","running",true)]);
  assert.match(ui.get("refresh-status").textContent, /en cours/);
  ui.snapshot([ui.entry("job-new","completed",true)]);
  await flush();
  assert.match(ui.get("status").textContent, /Graphe statique du job job-new/);
  assert.equal(ui.get("refresh").disabled, false);
  assert.ok(ui.get("graph").children.length);
});

test("relecture d'un graphe précédent et conservation si nouveau job échoue", async () => {
  const ui = setup();
  const old = ui.entry("job-old","completed",true);
  ui.snapshot([old]); await flush();
  assert.match(ui.get("status").textContent, /job-old/);
  ui.next("job-zzz");
  const pending = ui.get("refresh").listeners.click();
  ui.resolve(); await pending;
  ui.snapshot([old,ui.entry("job-zzz","failed",true)]);
  await flush();
  assert.match(ui.get("refresh-status").textContent, /échouée/);
  assert.match(ui.get("status").textContent, /job-old/);
  ui.unavailable();
  assert.equal(ui.get("refresh").disabled, true);
  ui.snapshot([old,ui.entry("job-zzz","failed",true)]);
  assert.equal(ui.get("refresh").disabled, false);
});

test("échec de lecture du nouveau DOT : ancien graphe et sélection conservés", async () => {
  const ui = setup();
  const old = ui.entry("job-old","completed",true);
  ui.snapshot([old]); await flush();
  ui.graphFailure("job-zzz");
  ui.snapshot([old,ui.entry("job-zzz","completed",true)]); await flush();
  assert.match(ui.get("status").textContent, /Graphe précédent conservé/);
  assert.equal(ui.get("job").value, "job-old");
  assert.ok(ui.get("graph").children.length);
});

test("à l'ouverture, un rapport manuel plus récent reste le premier choix", async () => {
  const ui = setup();
  ui.snapshot([ui.entry("job-old","completed",true),ui.entry("job-zzz","completed")]);
  await flush();
  assert.match(ui.get("status").textContent, /job-zzz/);
  assert.equal(ui.get("job").value, "job-zzz");
});


test("repli UML pendant une demande : pas d'annulation, reprise sur le registre réel", async () => {
  const ui = setup();
  ui.snapshot([]);
  const pending = ui.get("refresh").listeners.click();
  ui.toggle(false);
  ui.resolve(); await pending;
  const done = ui.entry("job-new","completed",true);
  ui.snapshot([done]); await flush();
  assert.equal(ui.calls.length,1);
  assert.equal(ui.get("refresh").disabled,true);
  ui.toggle(true); ui.snapshot([done]); await flush();
  assert.equal(ui.calls.length,2);
  assert.match(ui.get("status").textContent,/Graphe statique du job job-new/);
  assert.equal(ui.get("refresh").disabled,false);
});

test("repli UML : interrompre uniquement la lecture du DOT et la reprendre", async () => {
  const ui = setup();
  const old = ui.entry("job-old","completed");
  ui.delayGraph(true); ui.snapshot([old]); await flush();
  assert.equal(ui.calls.length,1);
  ui.toggle(false);
  assert.equal(ui.calls[0].opts.signal.aborted,true);
  ui.resolveGraph(); await flush();
  assert.match(ui.get("status").textContent,/pause/);
  ui.delayGraph(false); ui.toggle(true); ui.snapshot([old]); await flush();
  assert.equal(ui.calls.length,2);
  assert.match(ui.get("status").textContent,/Graphe statique du job job-old/);
});
