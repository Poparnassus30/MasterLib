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
    this.classList = {toggle: (name, value) => {this[name] = value;}};
    this.rect = {left:20,top:20,width:100,height:50};
  }
  getBoundingClientRect() { return this.rect; }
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
    dispatch: (event, detail) => listeners[event]?.({detail}),
    dispatchEvent: event => listeners[event.type]?.(event)
  };
  const get = id => doc.getElementById(id);
  get("model-panel").open = true;
  let nextTimer = 0;
  const timers = new Map();
  const context = vm.createContext({
    document: doc, sessionStorage: {getItem: () => "private"},
    CustomEvent: class {constructor(type, options) {this.type=type;this.detail=options.detail;}},
    AbortController, setTimeout: fn => {timers.set(++nextTimer, fn); return nextTimer;},
    clearTimeout: id => timers.delete(id),
    performance: {now: () => 0},
    requestAnimationFrame: () => 1, cancelAnimationFrame: () => {},
    fetch: async (url, opts) => {calls.push({url, opts}); return fetch(url, opts);}
  });
  vm.runInContext(script("model_projection.js"), context);
  vm.runInContext(script(name), context);
  return {get, doc, calls, timers, context};
}
const node = (kind, name, children = [], extra = {}) => ({kind, name, path:name, children, ...extra});
const data = (more = []) => ({
  schema_version:1, app_name:"App réelle", generated_at:"2026-12-20T14:00:00Z",
  counts:{file:1,class:1,method:1}, complete:true, omissions:{}, roots:[
    node("root", "MasterLib", [node("directory", "masterbus", [
      node("file", "broker.py", [node("class", "Broker", [node("method", "route", [], {line:9})])], {path:"masterbus/broker.py"}),
      ...more],{path:"masterbus"}), node("directory","mastermodule", [node("file","controller.py",[],{path:"mastermodule/controller.py"}),node("directory","module",[node("module","module_nouveau",[],{path:"mastermodule/module/module_nouveau"})],{path:"mastermodule/module"})],{path:"mastermodule"})], {scope:"masterlib",path:""}),
    node("root", "App réelle", [node("file", "main.py")], {scope:"application",path:""})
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
  ui.doc.dispatch("DOMContentLoaded"); await flush();
  assert.equal(enabled.checked,true);
  assert.equal(ui.calls.length, 1);
  panel.open = false; panel.listeners.toggle();
  assert.equal(ui.timers.size, 0);
  assert.match(ui.get("trace-status").textContent, /pause/);
  panel.open = true; panel.listeners.toggle(); await flush();
  assert.equal(ui.calls.length, 2);
  assert.match(ui.calls[1].url, /after=123&session=bus/);
});

test("carte unique : registre réel, module dynamique, flux, états inconnus et pause", async () => {
  const ui = setup("model.js", async () => ({ok:true,json:async()=>data()}));
  ui.doc.dispatch("DOMContentLoaded"); await flush();
  const job = "12345678-1234-1234-1234-123456789abc";
  const ref = (scope,path) => ({scope,path});
  const entries = {
    broker:{nom:"masterbus",type:"subprocess",state:"RUNNING",model_ref:ref("masterlib","masterbus/broker.py")},
    module:{nom:"Nouveau",type:"module",state:"STOPPED",model_ref:ref("masterlib","mastermodule/module/module_nouveau")},
    job:{nom:"nouveau:job",type:"job",state:"STOPPED",job_id:job,module_id:"nouveau",parent_entry_id:"module",model_ref:ref("masterlib","mastermodule/module/module_nouveau")},
    proc:{nom:"processus",type:"subprocess",state:"RUNNING",job_id:job,module_id:"nouveau",parent_entry_id:"module",model_ref:ref("masterlib","mastermodule/module/module_nouveau")},
    app:{nom:"App",type:"subprocess",state:"RUNNING",model_ref:ref("application","")},
    other:{nom:"Inconnu",type:"thread",state:"CRASHED"}
  };
  const payload = {snapshot:{app:"App réelle",identity:{node_id:"local"},generated_at:new Date().toISOString(),registry:{entries}},availability:{stale:false}};
  ui.doc.dispatch("masterlib:snapshot",payload);
  const items = () => all(ui.get("model-map"));
  assert.ok(items().some(n=>n.textContent==="RUNNING × 1 · STOPPED × 2"));
  assert.ok(all(ui.get("model-runtime")).some(n=>n.textContent.includes("Inconnu · thread · CRASHED")));
  const flow = {source:"App réelle.app_core",recipient:"App réelle.module.nouveau."+job,source_node_id:"local",state:"queued"};
  ui.doc.dispatch("masterlib:trace-view",{events:[flow,{...flow,source_node_id:"distant"}],pulses:[flow],active:true});
  assert.ok(items().some(n=>n.tag==="animateMotion"));
  assert.ok(items().some(n=>n.textContent==="2 événement(s) récent(s)"));
  const app = items().find(n=>n.children.some(c=>c.textContent==="App réelle") && n.tag==="button");
  assert.ok(app["model-observed"]);
  choose(ui,"mastermodule"); choose(ui,"module"); choose(ui,"module_nouveau");
  assert.ok(items().some(n=>n.textContent==="RUNNING × 1 · STOPPED × 2"));
  assert.ok(items().some(n=>n.textContent==="Hors branche"));
  ui.doc.dispatch("masterlib:snapshot-unavailable");
  assert.ok(items().some(n=>n.textContent.startsWith("Dernier état · ")));
  ui.doc.dispatch("masterlib:trace-view",{events:[],pulses:[],active:false});
  assert.ok(!items().some(n=>n.tag==="animateMotion"));
  assert.ok(!items().some(n=>n["model-observed"]));
});


test("trace : lecture de l'état réel et demande ON/OFF explicite, sans POST lors du repli", async () => {
  let enabled = false, session = "off", fail = false;
  const ui = setup("trace.js", async (url, opts) => {
    if (opts.method==="POST") {
      if (fail) return {ok:false,status:503};
      enabled=JSON.parse(opts.body).enabled; session=enabled?"on":"off2";
      return {ok:true,json:async()=>({accepted:true,enabled,session_id:session})};
    }
    return {ok:true,json:async()=>({enabled,session_id:session,next_cursor:0,events:[],has_more:false})};
  });
  const control = ui.get("trace-enabled");
  ui.doc.dispatch("DOMContentLoaded"); await flush();
  assert.equal(control.checked,false);
  assert.match(ui.get("trace-status").textContent,/OFF/);
  control.checked=true; await control.listeners.change(); await flush();
  assert.equal(ui.calls[1].opts.method,"POST");
  assert.equal(ui.calls[1].opts.body,'{"enabled":true}');
  assert.equal(control.checked,true);
  fail=true;
  control.checked=false; await control.listeners.change(); await flush();
  assert.equal(control.checked,true); // le GET constate que la demande n'a pas abouti
  ui.get("model-panel").open=false; ui.get("model-panel").listeners.toggle();
  assert.equal(ui.calls.filter(call=>call.opts.method==="POST").length,2);
  assert.equal(ui.timers.size,0);
});


test("trace globale en en-tête : repli pendant l'action, aucun nouveau POST ni lecture", async () => {
  let confirm, enabled = false;
  const ui = setup("trace.js", async (url, opts) => {
    if (opts.method === "POST") {
      await new Promise(resolve=>{confirm=resolve;});
      enabled = true;
      return {ok:true,json:async()=>({accepted:true,enabled})};
    }
    return {ok:true,json:async()=>({enabled,session_id:enabled?"on":"off",next_cursor:0,events:[],has_more:false})};
  });
  ui.doc.dispatch("DOMContentLoaded"); await flush();
  const control = ui.get("trace-enabled");
  control.checked = true; const pending = control.listeners.change();
  ui.get("model-panel").open = false; ui.get("model-panel").listeners.toggle();
  confirm(); await pending; await flush();
  assert.equal(control.checked,true);
  assert.equal(control.disabled,true);
  assert.equal(ui.calls.length,2);
  assert.equal(ui.timers.size,0);
  assert.match(ui.get("trace-status").textContent,/pause/);
  ui.get("model-panel").open = true; ui.get("model-panel").listeners.toggle(); await flush();
  assert.equal(control.disabled,false);
  assert.equal(ui.calls.filter(call=>call.opts.method==="POST").length,1);
});
