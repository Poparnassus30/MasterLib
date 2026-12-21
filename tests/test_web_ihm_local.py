"""D05a : noyau, broker et serveur HTTP locaux réels, isolés dans un dossier temporaire."""

import http.client
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from masterihm.web.endpoint import endpoint_path, read_endpoint


class WebIhmLocalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="master-web-")
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.project = base / "webtest"
        (self.project / "config").mkdir(parents=True)
        (self.project / "config" / "config.ini").write_text(
            f"[system]\napp_path = {self.project}\nvenv_path =\n[node]\n[metier]\n"
        )
        self.runtime = base / "runtime"
        self.runtime.mkdir(mode=0o700)
        self.env = os.environ.copy()
        source = Path(__file__).resolve().parents[1] / "src"
        self.env.update(XDG_RUNTIME_DIR=str(self.runtime), MASTERSTRUCT_WORKSPACE="local")
        self.env["PYTHONPATH"] = os.pathsep.join(
            part for part in (str(source), self.env.get("PYTHONPATH", "")) if part
        )
        bus = self.runtime / "webtest" / "sockets" / "webtest.bus.endpoint.json"
        self.endpoint = endpoint_path(bus)

    def cli(self, *args, check=True):
        result = subprocess.run(
            [sys.executable, "-m", "masterboot.cli", *args], cwd=self.project,
            env=self.env, capture_output=True, text=True, timeout=40,
        )
        if check:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def wait_endpoint(self, old_pid=None):
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            try:
                data = read_endpoint(self.endpoint)
                if data["pid"] != old_pid:
                    return data
            except (OSError, ValueError):
                pass
            time.sleep(0.1)
        log = self.project / "data/logs/masterkernel.log"
        self.fail("Serveur web absent. Journal : " + (log.read_text()[-5000:] if log.exists() else "absent"))

    def request(self, data, path, headers=None, method="GET", body=None):
        connection = http.client.HTTPConnection("127.0.0.1", data["port"], timeout=8)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return response.status, response.read(), dict(response.getheaders())
        finally:
            connection.close()

    def get(self, data, path, headers=None, method="GET"):
        status, body, _headers = self.request(data, path, headers, method)
        return status, body

    @unittest.skipUnless(os.name == "posix", "Supervision des processus POSIX")
    def test_benchmark_registry_projection_real_http(self):
        import psutil
        from mastermodule.module.module_benchmark.masterlib_profile import (
            MasterLibSnapshotProbe, summarize_snapshot,
        )

        try:
            self.cli("start")
            data = self.wait_endpoint()
            headers = {"Authorization": "Bearer " + data["token"]}
            status, body = self.get(data, "/api/snapshot", headers)
            self.assertEqual(status, 200)
            payload = json.loads(body)
            count = len(payload["snapshot"]["registry"]["entries"])
            self.assertGreater(count, 0)
            self.assertEqual(summarize_snapshot(payload)["registry_entries"], count)

            # Exercise the actual authenticated Benchmark HTTP probe as well.
            process = psutil.Process(data["pid"])
            sample = MasterLibSnapshotProbe(self.endpoint).sample([{
                "pid": process.pid, "created_at_epoch": process.create_time(),
            }])
            self.assertEqual(sample["status"], 200)
            self.assertIsNone(sample["error"])
            self.assertGreater(sample["snapshot"]["registry_entries"], 0)
            if sample["snapshot"]["revision"] == payload["revision"]:
                self.assertEqual(sample["snapshot"]["registry_entries"], count)
        finally:
            self.cli("stop", check=False)
        self.assertFalse(self.endpoint.exists())

    @unittest.skipUnless(os.name == "posix", "Supervision des processus POSIX")
    def test_structure_real_http(self):
        (self.project / "src").mkdir()
        (self.project / "src" / "brain.py").write_text(
            "raise RuntimeError('DO_NOT_IMPORT')\nclass Cortex:\n    def think(self): pass\n"
        )
        try:
            self.cli("start")
            data = self.wait_endpoint()
            headers = {"Authorization": "Bearer " + data["token"]}
            self.assertEqual(self.get(data, "/api/model")[0], 401)
            self.assertEqual(self.get(data, "/api/model", {**headers, "Origin": "https://example.org"})[0], 403)
            self.assertEqual(self.get(data, "/api/model?path=/etc", headers)[0], 400)
            self.assertEqual(self.get(data, "/api/model", headers, method="POST")[0], 405)
            self.assertEqual(self.get(data, "/model.js")[0], 200)
            status, body = self.get(data, "/api/model", headers)
            self.assertEqual(status, 200, body)
            model = json.loads(body)
            self.assertEqual(model["app_name"], "webtest")
            def names(nodes):
                for node in nodes:
                    yield node["name"]
                    yield from names(node["children"])
            found = set(names(model["roots"]))
            for name in ("mastercontext", "masterbus", "module_pyreverse", "module_benchmark", "Cortex", "think"):
                self.assertIn(name, found)
            self.assertNotIn(b"DO_NOT_IMPORT", body)
            self.assertNotIn(str(self.project).encode(), body)
            (self.project / "src" / "later.py").write_text("class AddedLater: pass")
            status, body = self.get(data, "/api/model", headers)
            self.assertEqual(status, 200)
            self.assertIn("AddedLater", set(names(json.loads(body)["roots"])))
            self.assertEqual(self.get(data, "/api/snapshot", headers)[0], 200)
        finally:
            self.cli("stop", check=False)

    @unittest.skipUnless(os.name == "posix", "Supervision des processus POSIX")
    def test_model_registry_and_real_cli_app_jobs(self):
        # La demande métier utilise exactement le profil et l'identité fournis
        # par le noyau ; le test n'invente ni états ni événements du broker.
        (self.project / "src").mkdir()
        (self.project / "src/app.py").write_text("""
import json, os, time
from pathlib import Path
from mastermodule.client import MasterModuleClient
while not Path("request-job").exists():
    time.sleep(.05)
client = MasterModuleClient.connect(
    os.environ["MASTERLIB_BUS_ENDPOINT_FILE"], os.environ["MASTERLIB_COMPONENT_ID"],
    node_id=os.environ["MASTERLIB_NODE_ID"], credential=os.environ["MASTERLIB_BUS_CREDENTIAL"])
try:
    job = client.submit_job("pyreverse", "pyreverse.analyze", {"source_path":str(Path.cwd()), "mode":"full"})
    result = client.wait_job(job["job_id"], timeout=45)
    Path("app-result.json").write_text(json.dumps(result))
finally:
    client.close()
while True:
    time.sleep(.2)
""")
        try:
            self.cli("start")
            data = self.wait_endpoint()
            headers = {"Authorization": "Bearer " + data["token"]}
            def get(path):
                code, body = self.get(data, path, headers)
                self.assertEqual(code, 200, body)
                return json.loads(body)
            self.assertEqual(self.get(data, "/model_projection.js")[0], 200)
            model = get("/api/model")
            def refs(node):
                yield node["path"]
                for child in node["children"]:
                    yield from refs(child)
            paths = {root["scope"]: set(refs(root)) for root in model["roots"]}
            self.assertFalse(get("/api/trace")["enabled"])
            code, body, _ = self.request(data, "/api/trace/set", {
                **headers, "Origin": f"http://127.0.0.1:{data['port']}", "Content-Type":"application/json",
            }, method="POST", body='{"enabled":true}')
            self.assertEqual(code, 200, body)
            trace = get("/api/trace")
            self.assertTrue(trace["enabled"])
            cursor, session = trace["next_cursor"], trace["session_id"]
            self.cli("pyreverse", "--source", str(self.project), "--mode", "full")
            (self.project / "request-job").touch()
            events = []
            deadline = time.monotonic() + 55
            while time.monotonic() < deadline:
                page = get(f"/api/trace?after={cursor}&session={session}")
                self.assertFalse(page["gap"])
                events.extend(page["events"])
                cursor = page["next_cursor"]
                snap = get("/api/snapshot")["snapshot"]
                entries = list(snap["registry"]["entries"].values())
                jobs = [e for e in entries if e.get("type") == "job" and e.get("module_id") == "pyreverse"]
                if len(jobs) == 2 and all(e["state"] == "STOPPED" for e in jobs) and (self.project / "app-result.json").exists() and not page["has_more"]:
                    break
                time.sleep(.15)
            else:
                self.fail("Jobs CLI/métier non terminés : " + str(jobs))
            result = json.loads((self.project / "app-result.json").read_text())
            self.assertEqual(result["state"], "COMPLETED")
            app = next(e for e in entries if e.get("type") == "subprocess" and e["nom"] == "webtest")
            self.assertEqual(app["model_ref"], {"scope":"application", "path":""})
            self.assertEqual(app["state"], "RUNNING")
            for e in entries:
                if ref := e.get("model_ref"):
                    self.assertIn(ref["path"], paths[ref["scope"]], e)
            module_ref = {"scope":"masterlib", "path":"mastermodule/module/module_pyreverse"}
            module = next(e for e in entries if e["type"] == "module" and e["module_nom"] == "pyreverse")
            self.assertEqual(module["model_ref"], module_ref)
            for e in jobs:
                self.assertEqual(e["model_ref"], module_ref)
                proc = next(p for p in entries if p["type"] == "subprocess" and p.get("job_id") == e["job_id"])
                self.assertEqual(proc["model_ref"], module_ref)
                worker = next(p for p in entries if p["type"] == "thread"
                              and p["nom"] == "module.job." + e["job_id"][:8])
                self.assertEqual(worker["model_ref"], {"scope":"masterlib", "path":"mastermodule/controller.py"})
                self.assertTrue(any(event.get("recipient") == f"webtest.module.pyreverse.{e['job_id']}"
                                    and event["state"] == "queued" for event in events))
            requests = [e for e in events if e["topic"] == "masterservice.module.job.submit" and e["state"] == "queued"]
            self.assertTrue(any(e["source"] == "webtest.app_core" for e in requests))
            self.assertTrue(any(e["source"].startswith("masterboot.cli.module.") for e in requests))
            self.assertTrue(all(e["source_node_id"] == snap["identity"]["node_id"] for e in requests))
            print("D05f.2 : deux jobs réels CLI + app_core, références projetées et identités MasterBus vérifiées")
        finally:
            self.cli("stop", check=False)

    @unittest.skipUnless(os.name == "posix", "Supervision des processus POSIX")
    def test_supervision_access_restart_and_stop(self):
        try:
            self.cli("start")
            data = self.wait_endpoint()
            self.assertEqual(self.cli("web").stdout.strip(),
                             f"http://127.0.0.1:{data['port']}/#{data['token']}")
            status, html = self.get(data, "/")
            self.assertEqual(status, 200)
            self.assertIn(b"MasterLib", html)
            panels = (b'diagnostic-title', b'registry-panel', b'model-panel', b'uml-panel',
                      b'incidents-panel', b'performance-panel')
            positions = [html.index(b'id="' + panel + b'"') for panel in panels]
            self.assertEqual(positions, sorted(positions))
            self.assertIn(b'Non disponible', html)
            self.assertEqual(self.get(data, "/app.js")[0], 200)
            self.assertEqual(self.get(data, "/style.css")[0], 200)
            self.assertEqual(self.get(data, "/api/snapshot")[0], 401)
            headers = {"Authorization": "Bearer " + data["token"]}
            self.assertEqual(self.get(data, "/api/snapshot", {**headers, "Origin": "https://example.org"})[0], 403)
            self.assertEqual(self.get(data, "/api/snapshot", {**headers, "Host": "example.org"})[0], 403)
            self.assertEqual(self.get(data, "/api/snapshot", {**headers, "Sec-Fetch-Site": "cross-site"})[0], 403)
            self.assertEqual(self.get(data, "/api/snapshot", headers, method="POST")[0], 405)
            status, body = self.get(data, "/api/snapshot", headers)
            self.assertEqual(status, 200, body)
            state = json.loads(body)["snapshot"]
            self.assertEqual(state["app"], "webtest")
            self.assertTrue(state["kernel"]["running"])
            entries = state["registry"]["entries"]
            web = next(entry for entry in entries.values() if entry.get("nom") == "masterihm.web")
            self.assertEqual(web["pid"], data["pid"])
            self.assertEqual(web["ppid"], state["kernel"]["pid"])
            # Le cache HTTP ne redemande pas un snapshot au bus pour chaque onglet.
            for _ in range(10):
                status, body, response_headers = self.request(data, "/api/snapshot", headers)
                payload = json.loads(body)
                self.assertFalse(payload["availability"]["stale"])
                etag = response_headers["ETag"]
                status, body, _ = self.request(data, "/api/snapshot", {**headers, "If-None-Match": etag})
                if status == 304:
                    self.assertEqual(body, b"")
                    break
            else:
                self.fail("Aucune réponse conditionnelle 304.")
            deadline = time.monotonic() + 6
            while time.monotonic() < deadline:
                status, body = self.get(data, "/api/snapshot", {**headers, "If-None-Match": etag})
                if status == 200 and json.loads(body)["metrics"]["metrics_sequence"] > payload["metrics"]["metrics_sequence"]:
                    break
                time.sleep(0.15)
            else:
                self.fail("Les métriques web ne sont pas actualisées.")
            # Le PID appartient au processus lancé par ce noyau isolé.
            os.kill(data["pid"], signal.SIGKILL)
            successor = self.wait_endpoint(old_pid=data["pid"])
            self.assertNotEqual(data["pid"], successor["pid"])
            self.assertIn("RUNNING", self.cli("status").stdout)
            self.assertEqual(self.get(successor, "/api/snapshot", {
                "Authorization": "Bearer " + successor["token"]
            })[0], 200)
        finally:
            self.cli("stop", check=False)
        self.assertFalse(self.endpoint.exists())
        self.assertNotEqual(self.cli("web", check=False).returncode, 0)

    @unittest.skipUnless(os.name == "posix", "Supervision des processus POSIX")
    def test_feed_recovers_after_real_broker_restart(self):
        import psutil

        try:
            self.cli("start")
            data = self.wait_endpoint()
            headers = {"Authorization": "Bearer " + data["token"]}
            status, body = self.get(data, "/api/snapshot", headers)
            self.assertEqual(status, 200)
            state = json.loads(body)["snapshot"]
            broker = next(entry for entry in state["registry"]["entries"].values()
                          if entry.get("nom") == "masterbus" and entry.get("type") == "subprocess")
            process = psutil.Process(broker["pid"])
            self.assertEqual(process.ppid(), state["kernel"]["pid"])
            process.kill()
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                status, body = self.get(data, "/api/snapshot", headers)
                if status == 200:
                    payload = json.loads(body)
                    entries = payload["snapshot"]["registry"]["entries"].values()
                    replacement = next((entry for entry in entries if entry.get("nom") == "masterbus"
                                        and entry.get("type") == "subprocess"), {})
                    if (not payload["availability"]["stale"] and replacement.get("pid")
                            and replacement["pid"] != broker["pid"]
                            and replacement.get("state") == "RUNNING"):
                        break
                time.sleep(0.25)
            else:
                self.fail("Le flux web n’a pas repris après la relance de MasterBus.")
        finally:
            self.cli("stop", check=False)

    @unittest.skipUnless(os.name == "posix", "Permissions POSIX")
    def test_endpoint_rejects_public_files_and_symlinks(self):
        path = Path(self.temp.name) / "endpoint.json"
        path.write_text(json.dumps({"version": 1, "port": 1234, "pid": 1, "token": "a" * 64}))
        path.chmod(0o644)
        with self.assertRaises(PermissionError):
            read_endpoint(path)
        path.chmod(0o600)
        self.assertEqual(read_endpoint(path)["port"], 1234)
        link = path.with_name("link")
        link.symlink_to(path)
        with self.assertRaises(OSError):
            read_endpoint(link)


if __name__ == "__main__":
    unittest.main()
