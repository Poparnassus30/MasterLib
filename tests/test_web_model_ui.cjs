/* Le vrai script model.js et le script trace.js dans une fixture DOM minimale. */
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const script = name => fs.readFileSync(path.join(__dirname, "../src/masterihm/web/", name), "utf8");
const flush = () => new Promise(resolve => setImmediate(resolve));

class Element {
  constructor(tag = "") {
    this.tag = tag; this.children = []; this.listeners = {};
    this.value = ""; this.textContent = ""; this.disabled = false;
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  addEventListener(name, fn) { this.listeners[name] = fn; }
  setAttribute(name, value) { this[name] = value; }
}
const all = node => [node, ...node.children.flatMap(all)];
function setup(name, fetch) {
  const elements = new Map(), listeners = {}, calls = [];
  const doc = {
    hidden: false,
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, new Element());
      return elements.get(id);
    },
    querySelector: id => doc.getElementById(id),
    createElement: tag => new Element(tag),
    createElementNS: (_, tag) => new Element(tag),
    addEventListener: (event, fn) => {listeners[event] = fn;},
    dispatch: (event, detail) => listeners[event]?.({detail})
  };
  const get = id => doc.getElementById(id);
  get("model-panel").open = true;
  let nextTimer = 0;
  const timers = new Map();
  vm.runInNewContext(script(name), {
    document: doc, sessionStorage: {getItem: () => "private"},
    AbortController, setTimeout: fn => {timers.set(++nextTimer, fn); return nextTimer;},
    clearTimeout: id => timers.delete(id),
    performance: {now: () => 0},
    requestAnimationFrame: () => 1, cancelAnimationFrame: () => {},
    fetch: async (url, opts) => {calls.push({url, opts}); return fetch(url, opts);}
  });
  return {get, doc, calls, timers};
}
const node = (kind, name, children = [], extra = {}) => ({kind, name, path:name, children, ...extra});
const data = (more = []) => ({
  schema_version:1, app_name:"App réelle", generated_at:"2026-12-20T14:00:00Z",
  counts:{file:1,class:1,method:1}, complete:true, omissions:{}, roots:[
    node("root", "MasterLib", [node("directory", "masterbus", [
      node("file", "broker.py", [node("class", "Broker", [node("method", "route", [], {line:9})])]),
      ...more])], {scope:"masterlib"}),
    node("root", "App réelle", [node("file", "main.py")], {scope:"application"})
  ]
});
const choose = (ui, name) => {
  const button = all(ui.get("model-map")).find(n => n.tag === "button" &&
    n.children.some(c => c.textContent === name));
  assert.ok(button, "Missing " + name);
  button.listeners.click();
};
test("carte au repos, titre, navigation, recherche et actualisation sans réinitialiser la branche", async () => {
  const ui = setup("model.js", async () => ({ok:true,json:async()=>data()}));
  ui.doc.dispatch("DOMContentLoaded");
  await flush();
  assert.equal(ui.doc.title, "App réelle — Supervision");
  assert.equal(ui.calls[0].url, "/api/model");
  assert.equal(ui.calls[0].opts.headers.Authorization, "Bearer private");
  assert.equal(ui.calls[0].opts.method, undefined);
  choose(ui, "masterbus");
  choose(ui, "broker.py");
  choose(ui, "Broker");
  assert.ok(all(ui.get("model-map")).some(n => n.textContent === "route"));
  await ui.get("model-refresh").listeners.click();
  assert.ok(all(ui.get("model-map")).some(n => n.textContent === "route"));
  ui.get("model-search").value = "main.py";
  ui.get("model-search").listeners.input();
  choose(ui, "main.py");
  assert.match(ui.get("model-detail").textContent, /App réelle.*main.py/);
});
test("échec de rafraîchissement conserve la carte et panneau fermé ne relit pas", async () => {
  let failed = false;
  const ui = setup("model.js", async () => ({ok:!failed,status:503,json:async()=>data()}));
  ui.doc.dispatch("DOMContentLoaded");
  await flush();
  choose(ui, "masterbus");
  failed = true;
  await ui.get("model-refresh").listeners.click();
  assert.match(ui.get("model-status").textContent, /Dernière structure conservée/);
  assert.ok(all(ui.get("model-map")).some(n => n.textContent === "broker.py"));
  ui.get("model-panel").open = false;
  ui.get("model-panel").listeners.toggle();
  await ui.get("model-refresh").listeners.click();
  assert.equal(ui.calls.length, 2);
  ui.get("model-panel").open = true;
  ui.get("model-panel").listeners.toggle();
  assert.equal(ui.calls.length, 2);
});
test("pagination sans masquer définitivement les composants", async () => {
  const more = Array.from({length:60}, (_, i) => node("file", "file" + i + ".py"));
  const ui = setup("model.js", async () => ({ok:true,json:async()=>data(more)}));
  ui.doc.dispatch("DOMContentLoaded"); await flush();
  choose(ui, "masterbus");
  const next = all(ui.get("model-map")).find(n => n.textContent === "Suivant");
  assert.ok(next && !next.disabled);
  next.listeners.click();
  choose(ui, "file59.py");
  assert.match(ui.get("model-detail").textContent, /file59.py/);
});
test("trace : fermer le panneau suspend le polling et la réouverture reprend le curseur", async () => {
  const ui = setup("trace.js", async () => ({ok:true,json:async()=>({
    session_id:"bus", next_cursor:123, events:[], enabled:true, has_more:false
  })}));
  const enabled = ui.get("trace-enabled"), panel = ui.get("model-panel");
  enabled.checked = true; enabled.listeners.change(); await flush();
  assert.equal(ui.calls.length, 1);
  panel.open = false; panel.listeners.toggle();
  assert.equal(ui.timers.size, 0);
  assert.match(ui.get("trace-status").textContent, /pause/);
  panel.open = true; panel.listeners.toggle(); await flush();
  assert.equal(ui.calls.length, 2);
  assert.match(ui.calls[1].url, /after=123&session=bus/);
});
