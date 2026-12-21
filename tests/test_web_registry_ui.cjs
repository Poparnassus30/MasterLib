/* D05f.4a : script réellement livré et DOM minimal, sans dépendance npm. */
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const read = name => fs.readFileSync(path.join(__dirname,"../src/masterihm/web",name),"utf8");
const flush = () => new Promise(resolve => setImmediate(resolve));
class Element {
  constructor(tag = "") {
    this.tag = tag; this.children = []; this.textContent = ""; this.listeners = {};
    this.classList = {toggle: (name, value) => {this[name] = value;}};
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  addEventListener(name, fn) { this.listeners[name] = fn; }
  setAttribute(name, value) { this[name] = value; }
}
const fixture = (revision, cpu = 7, stream_id = "stream", stale = false) => ({
  stream_id, revision, availability:{stale,connected:!stale},
  snapshot:{app:"ReineRouge",kernel:{pid:42,state:"RUNNING"},identity:{node_id:"local"},
    generated_at:"2026-12-21T11:00:00Z",process_summary:{active_pid_count:2,rich_monitor_count:1},
    registry:{entries:{parent:{nom:"Kernel",type:"process",pid:42,state:"RUNNING"},
      child:{nom:"Brique " + revision,type:"subprocess",pid:43,parent_entry_id:"parent",state:"RUNNING"}}},
    errors:[{occurred_at:"2026-12-21T11:00:00Z",code:"E"+revision,component:"App",message:"Incident"}]},
  metrics:{sampled_at:"2026-12-21T11:00:01Z",system:{cpu_percent:cpu,memory_used_bytes:1048576,
    memory_total_bytes:2097152,memory_available_bytes:1048576,memory_percent:50},
    processes:{child:{cpu_percent:cpu,memory_rss_bytes:1048576}}}
});
function setup() {
  const elements = new Map(), listeners = {}, calls = [], events = [], timers = new Map();
  const get = id => { if (!elements.has(id)) elements.set(id,new Element()); return elements.get(id); };
  const doc = {hidden:false,getElementById:get,querySelector:get,createElement: tag=>new Element(tag),
    createTextNode: value=>({textContent:value,children:[]}),
    addEventListener:(name,fn)=>{listeners[name]=fn;},
    dispatchEvent:event=>{events.push(event);listeners[event.type]?.(event);}};
  get("registry-panel").open = true; get("model-panel").open = true; get("uml-panel").open = true;
  get("automatic").checked = true;
  let response = fixture(1), status = 200, nextTimer = 0;
  const context = vm.createContext({document:doc,location:{hash:""},sessionStorage:{getItem:()=>"secret"},
    Event:class{constructor(type){this.type=type;}},CustomEvent:class{constructor(type,opts){this.type=type;this.detail=opts.detail;}},
    AbortController, setTimeout:(fn,delay)=>{timers.set(++nextTimer,{fn,delay});return nextTimer;},clearTimeout:id=>timers.delete(id),
    fetch:async(url,opts)=>{calls.push({url,opts});return {status,ok:status===200,json:async()=>response,headers:{get:()=> '"tag"'}};}});
  vm.runInContext(read("app.js"),context);
  return {get,doc,calls,events,timers,reply:(data,code=200)=>{response=data;status=code;},
    toggle:(id,open)=>{get(id+"-panel").open=open;get(id+"-panel").listeners.toggle();},
    auto:checked=>{get("automatic").checked=checked;get("automatic").listeners.change();},
    tick:async()=>{const t=[...timers.values()].find(t=>t.delay!==8000);assert.ok(t);await t.fn();await flush();}};
}
const grid = el => Object.fromEntries(el.children.map(item=>item.children.map(child=>child.textContent)));
const text = el => [el.textContent,...el.children.flatMap(child=>text(child))].join(" ");

test("HTML : rubriques, diagnostic sans action fictive, contrôles et ordre",()=>{
  const html = read("index.html");
  const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(new Set(ids).size,ids.length);
  const order=["diagnostic-title","registry-panel","model-panel","uml-panel","incidents-panel","performance-panel"];
  assert.ok(order.every((id,i)=>!i||ids.indexOf(order[i-1])<ids.indexOf(id)));
  assert.match(html,/<section class="diagnostic-summary"[\s\S]*?Non disponible[\s\S]*?<\/section>/);
  assert.ok(html.indexOf('id="trace-enabled"')<html.indexOf('id="diagnostic-title"'));
  assert.match(html,/<details class="panel" id="registry-panel" open>[\s\S]*?id="refresh"[\s\S]*?id="automatic"[\s\S]*?id="summary"[\s\S]*?id="registry"/);
});
test("registre : synthèse complète, arbre, gel manuel indépendant et actualisation sur cache 304",async()=>{
  const ui=setup(); await flush();
  assert.equal(ui.calls.length,1);
  assert.deepEqual(Object.keys(grid(ui.get("summary"))),["Application","Noyau","PID du noyau","Nœud","PID actifs connus","Moniteurs Rich","CPU système","RAM utilisée","RAM totale","Révision","Mesures reçues"]);
  assert.equal(grid(ui.get("summary"))["CPU système"],"7.0 %");
  assert.match(text(ui.get("#registry tbody")),/Brique 1/);
  ui.auto(false); ui.reply(fixture(2,20)); await ui.tick();
  assert.equal(grid(ui.get("summary"))["Révision"],"1");
  assert.match(text(ui.get("#registry tbody")),/Brique 1/);
  assert.match(ui.get("registry-status").textContent,/Mode manuel/);
  // Le modèle et l'UML reçoivent la révision 2 même en mode manuel du registre.
  assert.equal(ui.events.filter(e=>e.type==="masterlib:snapshot").at(-1).detail.revision,2);
  ui.reply(null,304); ui.get("refresh").listeners.click(); await flush();
  assert.equal(ui.calls.at(-1).opts.headers["If-None-Match"],'"tag"');
  assert.equal(grid(ui.get("summary"))["Révision"],"2");
  assert.match(text(ui.get("#registry tbody")),/Brique 2/);
  ui.get("#registry tbody").children[0].children[0].children[0].listeners.click();
  assert.doesNotMatch(text(ui.get("#registry tbody")),/Brique 2/);
  ui.auto(true); ui.reply(fixture(3,30)); await flush(); await ui.tick();
  assert.equal(grid(ui.get("summary"))["Révision"],"3");
  assert.doesNotMatch(text(ui.get("#registry tbody")),/Brique 3/);
});
test("panneaux indépendants : pas de rendu replié, une lecture partagée, reprise, visibilité",async()=>{
  const ui=setup(); await flush();
  ui.toggle("registry",false); ui.toggle("model",false); ui.toggle("uml",false);
  assert.equal(ui.timers.size,0);
  assert.match(ui.get("status").textContent,/pause/);
  ui.reply(fixture(4,44)); ui.toggle("performance",true); await flush();
  assert.equal(grid(ui.get("performance"))["CPU système"],"44.0 %");
  assert.equal(grid(ui.get("summary"))["Révision"],"1");
  assert.equal(ui.get("#incidents tbody").children.length,0);
  ui.reply(null,304); ui.toggle("incidents",true); await flush();
  assert.match(text(ui.get("#incidents tbody")),/E4/);
  ui.reply(fixture(4,45,"new-stream")); ui.toggle("registry",true); await flush();
  assert.equal(grid(ui.get("summary"))["CPU système"],"45.0 %");
  assert.match(text(ui.get("#registry tbody")),/Brique 4/);
  assert.equal(ui.timers.size,1);
  ui.doc.hidden=true; ui.doc.dispatchEvent({type:"visibilitychange"});
  assert.equal(ui.timers.size,0);
  ui.doc.hidden=false; ui.reply(fixture(5,55)); ui.doc.dispatchEvent({type:"visibilitychange"}); await flush();
  assert.equal(grid(ui.get("summary"))["Révision"],"5");
  assert.equal(grid(ui.get("performance"))["CPU système"],"55.0 %");
  assert.ok(ui.calls.every(call=>call.url==="/api/snapshot" && !call.opts.method));
});
test("perte HTTP, état périmé et retour 304 : pas de valeurs inventées",async()=>{
  const ui=setup(); await flush();
  ui.toggle("incidents",true); await flush();
  ui.reply(fixture(2),503); await ui.tick();
  assert.match(ui.get("status").textContent,/503/);
  assert.equal(ui.get("registry-status").stale,true);
  assert.equal(grid(ui.get("summary"))["Révision"],"1");
  ui.reply(fixture(2,9,"stream",true)); await ui.tick();
  assert.match(ui.get("registry-status").textContent,/Dernier état conservé/);
  assert.equal(ui.get("incidents-status").stale,true);
  ui.reply(fixture(2,9),200); await ui.tick();
  ui.reply(null,304); await ui.tick();
  assert.equal(ui.get("registry-status").stale,false);
  assert.equal(ui.get("status").stale,false);
});
