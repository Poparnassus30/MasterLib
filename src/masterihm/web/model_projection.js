"use strict";

// Projection pure : références vérifiées, états inchangés, ni accès réseau ni registre bis.
globalThis.MasterModelProjection = (() => {
  const fixed = new Map([
    ["masterihm.service", "masterihm/service_ihm.py"],
    ["masterihm.metrics", "masterihm/service_ihm.py"],
    ["masterkernel.service.manager.bus", "masterservice/masterservice.py"],
    ["masterkernel.service.manager.forwarder", "masterservice/masterservice.py"],
    ["masterkernel.modules", "mastermodule/controller.py"]
  ]);
  const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;
  const key = (scope, path) => JSON.stringify([scope, path]);

  function build(index, data) {
    const paths = new Map(), rollup = new Map(), unknown = [], dynamic = new Map();
    for (const entry of index.values()) {
      if (["root", "directory", "module", "file"].includes(entry.node.kind)) {
        const k = key(entry.scope, entry.node.path);
        // Une référence ambiguë n'est pas résolue.
        paths.set(k, paths.has(k) ? null : entry.id);
      }
    }
    const lookup = (scope, path) => paths.get(key(scope, path)) || null;
    const instance = data?.snapshot?.app;
    const nodeId = data?.snapshot?.identity?.node_id;
    for (const [id, entry] of Object.entries(data?.snapshot?.registry?.entries || {})) {
      const ref = entry.model_ref;
      const target = ref && lookup(ref.scope, ref.path);
      const row = {id, entry, target, metric: data?.metrics?.processes?.[id]};
      if (target) {
        for (let cursor = target; cursor; cursor = index.get(cursor)?.parent) {
          if (!rollup.has(cursor)) rollup.set(cursor, []);
          rollup.get(cursor).push(row);
        }
      } else unknown.push(row);
      // L'identité de processus/job est celle créée par ModuleController,
      // construite avec l'UUID complet et les métadonnées projetées.
      if (target && typeof instance === "string" && uuid.test(entry.job_id || "")
          && typeof entry.module_id === "string") {
        if (entry.type === "subprocess") {
          const endpoint = instance + ".module." + entry.module_id + "." + entry.job_id;
          dynamic.set(endpoint, dynamic.has(endpoint) ? null : target);
        } else if (entry.type === "job") {
          const endpoint = "masterkernel.module.job." + entry.job_id;
          const controller = lookup("masterlib", "mastermodule/controller.py");
          dynamic.set(endpoint, dynamic.has(endpoint) ? null : controller);
        }
      }
    }
    function endpoint(name, sourceNode) {
      // Ne pas rattacher les identités d'un autre nœud à notre carte.
      if (typeof name !== "string" || !name || !nodeId || sourceNode !== nodeId) return null;
      if (dynamic.has(name)) return dynamic.get(name);
      if (fixed.has(name)) return lookup("masterlib", fixed.get(name));
      if (/^masterboot\.cli\.module\.[1-9][0-9]*\.[a-f0-9]{32}$/.test(name))
        return lookup("masterlib", "masterboot/cli.py");
      if (/^masterihm\.rich\.[1-9][0-9]*$/.test(name))
        return lookup("masterlib", "masterihm/console/kernel_ihm.py");
      if (typeof instance === "string") {
        if (name === instance + ".app_core") return lookup("application", "");
        if (name === instance + ".masterihm.web") return lookup("masterlib", "masterihm/web/snapshot_feed.py");
        if (name === instance + ".masterihm.web.uml" || name === instance + ".masterihm.web.trace.control") return lookup("masterlib", "masterihm/web/actions.py");
      }
      return null;
    }
    function visibleTarget(id, visible) {
      if (!id) return "@unknown";
      for (let cursor = id; cursor; cursor = index.get(cursor)?.parent) {
        if (visible.has(cursor)) return cursor;
      }
      return "@outside";
    }
    return {rollup, unknown, endpoint, lookup, visibleTarget};
  }
  return {build};
})();
