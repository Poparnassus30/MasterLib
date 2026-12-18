"""D05c : graphe web issu d'un vrai job Pyreverse et de rapports locaux."""

import http.client
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlsplit
from uuid import uuid4


@unittest.skipUnless(os.name == "posix" and shutil.which("dot"), "Linux et Graphviz requis")
class WebUmlTests(unittest.TestCase):
    def test_full_job_and_report_protection(self):
        with tempfile.TemporaryDirectory(prefix="master-web-uml-") as temporary:
            base = Path(temporary)
            project = base / "umltest"
            package = project / "src" / "example"
            package.mkdir(parents=True)
            (package / "__init__.py").write_text("", encoding="utf-8")
            (package / "base.py").write_text(
                "class Animal:\n    def __init__(self, name):\n        self.name = name\n",
                encoding="utf-8",
            )
            (package / "worker.py").write_text(
                "from .base import Animal\n"
                "class Worker(Animal):\n"
                "    def __init__(self, name):\n"
                "        super().__init__(name)\n"
                "        self.pet = Animal(name)\n"
                "    def run(self):\n        pass\n",
                encoding="utf-8",
            )
            (project / "config").mkdir()
            (project / "config/config.ini").write_text(
                f"[system]\napp_path = {project}\nvenv_path =\n[node]\n[metier]\n",
                encoding="utf-8",
            )
            runtime = base / "runtime"
            runtime.mkdir(mode=0o700)
            source = Path(__file__).resolve().parents[1] / "src"
            env = os.environ.copy()
            env.update(XDG_RUNTIME_DIR=str(runtime), MASTERSTRUCT_WORKSPACE="local")
            env["PYTHONPATH"] = os.pathsep.join(
                p for p in (str(source), env.get("PYTHONPATH", "")) if p
            )

            def cli(*args, check=True):
                result = subprocess.run(
                    [sys.executable, "-m", "masterboot.cli", *args], cwd=project,
                    env=env, capture_output=True, text=True, timeout=180,
                )
                if check:
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                return result

            try:
                cli("start")
                deadline = time.monotonic() + 25
                while time.monotonic() < deadline:
                    link = cli("web", check=False)
                    if link.returncode == 0:
                        break
                    time.sleep(.2)
                else:
                    self.fail("Le serveur web n’a pas démarré.")
                url = urlsplit(link.stdout.strip())

                def get(path, headers=None):
                    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=15)
                    try:
                        conn.request("GET", path, headers=headers if headers is not None else {
                            "Authorization": "Bearer " + url.fragment,
                        })
                        response = conn.getresponse()
                        return response.status, response.read()
                    finally:
                        conn.close()

                result = cli("pyreverse", "pyreverse.analyze", "--source", str(project),
                             "--mode", "full", "--format", "svg")
                payload = json.loads(result.stdout[result.stdout.index("{"):])
                self.assertEqual(payload["state"], "COMPLETED")
                job_id = payload["job_id"]
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    code, body = get("/api/snapshot")
                    entries = json.loads(body)["snapshot"]["registry"]["entries"]
                    if any(e.get("job_id") == job_id and e.get("status") == "completed"
                           for e in entries.values()):
                        break
                    time.sleep(.1)
                else:
                    self.fail("Le job terminé n’a pas été projeté par ServiceIhm.")

                route = "/api/uml?job_id=" + job_id
                self.assertEqual(get("/uml.js")[0], 200)
                self.assertEqual(get(route, {})[0], 401)
                self.assertEqual(get(route, {
                    "Authorization": "Bearer " + url.fragment, "Origin": "https://example.org",
                })[0], 403)
                self.assertEqual(get(route, {
                    "Authorization": "Bearer " + url.fragment, "Sec-Fetch-Site": "cross-site",
                })[0], 403)
                self.assertEqual(get("/api/uml")[0], 400)
                self.assertEqual(get("/api/uml?job_id=../../etc/passwd")[0], 404)
                self.assertEqual(get("/api/uml?job_id=" + str(uuid4()))[0], 404)
                self.assertEqual(get(route + "&job_id=" + job_id)[0], 400)
                code, body = get(route)
                self.assertEqual(code, 200, body[:1000])
                graph = json.loads(body)
                self.assertEqual(graph["job_id"], job_id)
                self.assertEqual({s["role"] for s in graph["sources"]}, {"application", "masterlib"})
                classes = {c["name"]: c for c in graph["classes"]}
                self.assertIn("example.worker.Worker", classes)
                self.assertIn("example.base.Animal", classes)
                self.assertEqual(classes["example.worker.Worker"]["module"], "example.worker")
                self.assertTrue(any("run(" in m for m in classes["example.worker.Worker"]["methods"]))
                self.assertTrue(any(
                    e["kind"] == "inheritance" and e["source"] == "c:example.worker.Worker"
                    and e["target"] == "c:example.base.Animal" for e in graph["relations"]
                ))
                self.assertTrue(any(e["kind"] == "import" for e in graph["relations"]))

                report = project / "data/reports/pyreverse" / job_id
                dot = next(report.glob("classes_*-full.dot"))
                original = dot.with_suffix(".backup")
                dot.rename(original)
                try:
                    dot.symlink_to(original)
                    self.assertEqual(get(route)[0], 404)
                finally:
                    dot.unlink(missing_ok=True)
                    original.rename(dot)
                self.assertEqual(get(route)[0], 200)
                manifest = report / "job_manifest.json"
                saved = manifest.read_bytes()
                try:
                    manifest.write_text('{"schema_version": 2, "job_id": "wrong"}', encoding="utf-8")
                    self.assertEqual(get(route)[0], 404)
                finally:
                    manifest.write_bytes(saved)
            finally:
                cli("stop", check=False)


if __name__ == "__main__":
    unittest.main()
