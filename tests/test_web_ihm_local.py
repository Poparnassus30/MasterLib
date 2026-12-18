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

    def get(self, data, path, headers=None, method="GET"):
        connection = http.client.HTTPConnection("127.0.0.1", data["port"], timeout=8)
        try:
            connection.request(method, path, headers=headers or {})
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()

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
            self.assertEqual(self.get(data, "/app.js")[0], 200)
            self.assertEqual(self.get(data, "/style.css")[0], 200)
            self.assertEqual(self.get(data, "/api/snapshot")[0], 401)
            headers = {"Authorization": "Bearer " + data["token"]}
            self.assertEqual(self.get(data, "/api/snapshot", {**headers, "Origin": "https://example.org"})[0], 403)
            self.assertEqual(self.get(data, "/api/snapshot", {**headers, "Host": "example.org"})[0], 403)
            self.assertEqual(self.get(data, "/api/snapshot", {**headers, "Sec-Fetch-Site": "cross-site"})[0], 403)
            self.assertEqual(self.get(data, "/api/snapshot", headers, method="POST")[0], 501)
            status, body = self.get(data, "/api/snapshot", headers)
            self.assertEqual(status, 200, body)
            state = json.loads(body)["snapshot"]
            self.assertEqual(state["app"], "webtest")
            self.assertTrue(state["kernel"]["running"])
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
