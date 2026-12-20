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


from unittest.mock import patch
from masterihm.web.uml import UmlUnavailable, parse_dot


class DotParserTests(unittest.TestCase):
    @staticmethod
    def graph(*lines):
        return 'digraph "test" {\n' + '\n'.join(lines) + '\n}'

    @staticmethod
    def node(name, field="a", method="run()"):
        return f'"{name}" [label=<{{Type|{field}|{method}}}>, shape="record"];'

    def test_identical_declarations_and_unqualified_type(self):
        node = self.node(".ndarray")
        nodes, edges = parse_dot(self.graph(
            node, node, self.node("example.Worker"),
            '"example.Worker" -> ".ndarray" [arrowhead="open"];',
        ), "classes")
        self.assertEqual(len(nodes), 2)
        self.assertEqual(nodes[".ndarray"]["attributes"], ["a"])
        self.assertEqual(edges[0]["target"], ".ndarray")
        self.assertNotIn("ambiguous", nodes[".ndarray"])
        package = '"example" [label="example", shape="box"];'
        self.assertEqual(len(parse_dot(self.graph(package, package), "packages")[0]), 1)

    def test_synthetic_variants_remain_distinct(self):
        name = "__astroid_synthetic.mmap"
        first, second = self.node(name, "a", "read()"), self.node(name, "b", "write()")
        nodes, edges = parse_dot(self.graph(first, second, first,
            f'"example.Worker" -> "{name}" [arrowhead="open"];',
        ), "classes")
        entry = nodes[name]
        self.assertTrue(entry["ambiguous"])
        self.assertNotIn("attributes", entry)
        self.assertNotIn("methods", entry)
        self.assertEqual(entry["variants"], [
            {"attributes": ["a"], "methods": ["read()"]},
            {"attributes": ["b"], "methods": ["write()"]},
        ])
        self.assertEqual(edges[0]["target"], name)

    def test_invalid_or_conflicting_declarations_rejected(self):
        for name in ("example.Worker", ".ndarray"):
            with self.subTest(name=name), self.assertRaises(UmlUnavailable):
                parse_dot(self.graph(self.node(name), self.node(name, "b")), "classes")
        for name in ("../escape", "..ndarray", ".a.b", "example/Worker"):
            with self.subTest(name=name), self.assertRaises(UmlUnavailable):
                parse_dot(self.graph(self.node(name)), "classes")
        with self.assertRaises(UmlUnavailable):
            parse_dot(self.graph('".ndarray" [shape="box"];'), "packages")
        with self.assertRaises(UmlUnavailable):
            parse_dot(self.graph('"example" [shape="box"];',
                                 '"example" [label="other", shape="box"];'), "packages")
        with self.assertRaises(UmlUnavailable):
            parse_dot(self.graph(self.node("__astroid_synthetic.A"),
                                 '"__astroid_synthetic.A" [shape="box"];'), "classes")

    def test_declaration_and_variant_bounds(self):
        node = self.node("example.Worker")
        with patch("masterihm.web.uml._MAX_NODES", 2), self.assertRaises(UmlUnavailable):
            parse_dot(self.graph(node, node, node), "classes")
        name = "__astroid_synthetic.A"
        with patch("masterihm.web.uml._MAX_SYNTHETIC_VARIANTS", 2), self.assertRaises(UmlUnavailable):
            parse_dot(self.graph(*(self.node(name, f"a{i}") for i in range(3))), "classes")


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

                def post(payload="{}", override=None, remove=(), path="/api/uml/refresh"):
                    headers = {"Authorization": "Bearer " + url.fragment,
                               "Origin": f"http://{url.hostname}:{url.port}",
                               "Content-Type": "application/json"}
                    headers.update(override or {})
                    for key in remove:
                        headers.pop(key, None)
                    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=15)
                    try:
                        conn.request("POST", path, body=payload, headers=headers)
                        response = conn.getresponse()
                        return response.status, json.loads(response.read())
                    finally:
                        conn.close()

                self.assertEqual(get("/api/uml/refresh")[0], 404)
                self.assertEqual(post(remove=("Authorization",))[0], 401)
                self.assertEqual(post(remove=("Origin",))[0], 403)
                self.assertEqual(post(override={"Origin": "https://example.org"})[0], 403)
                self.assertEqual(post(override={"Sec-Fetch-Site": "cross-site"})[0], 403)
                self.assertEqual(post(override={"Host": "example.org"})[0], 403)
                self.assertEqual(post('{"source_path": "/tmp"}')[0], 400)
                self.assertEqual(post('{"module_id": "benchmark"}')[0], 400)
                self.assertEqual(post("[]")[0], 400)
                self.assertEqual(post(" " * 65)[0], 400)
                self.assertEqual(post(override={"Content-Type": "text/plain"})[0], 400)
                self.assertEqual(post(path="/api/snapshot")[0], 405)
                status, payload = post()
                self.assertEqual(status, 202, payload)
                self.assertTrue(payload["accepted"])
                self.assertFalse(payload["reused"])
                job_id = payload["job_id"]
                status, repeat = post()
                self.assertEqual(status, 202, repeat)
                self.assertEqual(repeat["job_id"], job_id)
                self.assertTrue(repeat["reused"])
                # Un processus web relancé doit retrouver le job dans le
                # registre du noyau ; le nouveau lien a un jeton différent.
                endpoint = next(runtime.rglob("*.bus.endpoint.json.web.json"))
                old_pid = json.loads(endpoint.read_text())["pid"]
                os.kill(old_pid, 15)
                deadline = time.monotonic() + 18
                while time.monotonic() < deadline:
                    link = cli("web", check=False)
                    if link.returncode == 0:
                        candidate = urlsplit(link.stdout.strip())
                        if candidate.fragment != url.fragment:
                            url = candidate
                            break
                    time.sleep(.2)
                else:
                    self.fail("Le serveur web n’a pas été relancé.")
                deadline = time.monotonic() + 180
                while time.monotonic() < deadline:
                    code, body = get("/api/snapshot")
                    if code != 200:
                        time.sleep(.1)
                        continue
                    entries = json.loads(body)["snapshot"]["registry"]["entries"]
                    jobs = [e for e in entries.values() if e.get("action") == "uml.refresh"]
                    if jobs:
                        self.assertEqual(len(jobs), 1)
                        self.assertEqual(jobs[0]["job_id"], job_id)
                        if jobs[0]["status"] == "completed":
                            self.assertEqual(jobs[0]["request_origin"], "user.manual")
                            break
                        self.assertNotIn(jobs[0]["status"], ("failed", "cancelled"))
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

                # Une nouvelle actualisation après le terminal est un nouveau
                # job. Collision de paquets volontaire : le moteur réel refuse,
                # mais le rapport précédent reste consultable.
                collision = project / "src" / "masterkernel"
                collision.mkdir()
                (collision / "__init__.py").write_text("")
                try:
                    code, failure = post()
                    self.assertEqual(code, 202, failure)
                    failed_id = failure["job_id"]
                    self.assertNotEqual(failed_id, job_id)
                    deadline = time.monotonic() + 25
                    while time.monotonic() < deadline:
                        code, body = get("/api/snapshot")
                        if code == 200:
                            entries = json.loads(body)["snapshot"]["registry"]["entries"]
                            if any(e.get("job_id") == failed_id and e.get("status") == "failed"
                                   for e in entries.values()):
                                break
                        time.sleep(.1)
                    else:
                        self.fail("Échec Pyreverse non projeté.")
                    self.assertEqual(get("/api/uml?job_id=" + failed_id)[0], 404)
                    self.assertEqual(get(route)[0], 200)
                finally:
                    (collision / "__init__.py").unlink()
                    collision.rmdir()
                report = project / "data/reports/pyreverse" / job_id
                dot = next(report.glob("classes_*-full.dot"))
                # Vérifier la projection HTTP indépendamment des versions Astroid.
                saved_dot = dot.read_bytes()
                synthetic = "__astroid_synthetic.masterlib_test_variant"
                unqualified = ".masterlib_test_unqualified"
                try:
                    extra = "\n".join((
                        DotParserTests.node(synthetic, "one", "read()"),
                        DotParserTests.node(synthetic, "two", "write()"),
                        DotParserTests.node(unqualified),
                        f'"example.worker.Worker" -> "{synthetic}" [arrowhead="open"];',
                    ))
                    dot.write_text(saved_dot.decode("utf-8").rstrip().removesuffix("}")
                                   + extra + "\n}\n", encoding="utf-8")
                    code, body = get(route)
                    self.assertEqual(code, 200, body[:1000])
                    projected = json.loads(body)
                    rows = {c["name"]: c for c in projected["classes"]}
                    self.assertEqual(len(rows), len(projected["classes"]))
                    self.assertTrue(rows[synthetic]["ambiguous"])
                    self.assertEqual(rows[synthetic]["attributes"], [])
                    self.assertEqual(rows[synthetic]["methods"], [])
                    self.assertEqual([v["attributes"] for v in rows[synthetic]["variants"]],
                                     [["one"], ["two"]])
                    self.assertIsNone(rows[unqualified]["module"])
                    self.assertTrue(any(e["target"] == "c:" + synthetic
                                        for e in projected["relations"]))
                finally:
                    dot.write_bytes(saved_dot)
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
