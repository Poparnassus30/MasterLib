"""D05d : traces réelles du broker, droits HTTP et reprise après redémarrage."""

import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlencode, urlsplit

import psutil

from masterbus import MasterBusClient


@unittest.skipUnless(os.name == "posix", "Supervision des processus POSIX")
class WebTraceTests(unittest.TestCase):
    def test_trace_on_demand_and_broker_restart(self):
        with tempfile.TemporaryDirectory(prefix="master-web-trace-") as temporary:
            base = Path(temporary)
            project = base / "tracetest"
            (project / "config").mkdir(parents=True)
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
                    env=env, capture_output=True, text=True, timeout=40,
                )
                if check:
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                return result

            try:
                cli("start")
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline:
                    link = cli("web", check=False)
                    if link.returncode == 0:
                        break
                    time.sleep(.15)
                else:
                    self.fail("Le serveur web n’a pas démarré.")
                url = urlsplit(link.stdout.strip())

                def get(path, headers=None):
                    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=8)
                    try:
                        conn.request("GET", path, headers=headers if headers is not None else {
                            "Authorization": "Bearer " + url.fragment,
                        })
                        response = conn.getresponse()
                        return response.status, response.read()
                    finally:
                        conn.close()

                self.assertEqual(get("/trace.js")[0], 200)
                self.assertEqual(get("/api/trace", {})[0], 401)
                self.assertEqual(get("/api/trace", {
                    "Authorization": "Bearer " + url.fragment, "Origin": "https://example.org",
                })[0], 403)
                self.assertEqual(get("/api/trace?after=-1&session=bad")[0], 400)
                self.assertEqual(get("/api/trace?after=1")[0], 400)
                self.assertEqual(get("/api/trace?other=1")[0], 400)
                code, body = get("/api/trace")
                self.assertEqual(code, 200, body)
                start = json.loads(body)
                self.assertTrue(start["enabled"])
                self.assertEqual(start["events"], [])
                self.assertEqual(start["next_cursor"], start["latest_sequence"])

                endpoint = runtime / "tracetest/sockets/tracetest.bus.endpoint.json"
                identity = f"masterboot.diagnostic.{os.getpid()}"
                client = MasterBusClient(endpoint, identity, credential_profile="diagnostic", timeout=5)
                try:
                    client.connect(())
                    response = client.request("masterihm.service", "ihm.snapshot", timeout=5)
                    self.assertTrue(response["ok"])
                finally:
                    client.close()

                cursor, session = start["next_cursor"], start["session_id"]
                observed = []
                deadline = time.monotonic() + 8
                while time.monotonic() < deadline:
                    query = urlencode({"after": cursor, "session": session})
                    code, body = get("/api/trace?" + query)
                    self.assertEqual(code, 200, body)
                    page = json.loads(body)
                    observed.extend(page["events"])
                    cursor = page["next_cursor"]
                    states = {e["state"] for e in observed
                              if e.get("source") == identity and e.get("topic") == "ihm.snapshot"}
                    if {"queued", "dequeued", "processing", "handled"} <= states:
                        break
                    time.sleep(.1)
                else:
                    self.fail("Les étapes réelles de la requête sont absentes : " + str(states))
                self.assertTrue(all("payload" not in e and "body" not in e for e in observed))
                self.assertFalse(any(e.get("topic") == "bus.trace.read" for e in observed))

                code, body = get("/api/snapshot")
                self.assertEqual(code, 200)
                snapshot = json.loads(body)["snapshot"]
                broker = next(e for e in snapshot["registry"]["entries"].values()
                              if e.get("nom") == "masterbus" and e.get("type") == "subprocess")
                process = psutil.Process(broker["pid"])
                self.assertEqual(process.ppid(), snapshot["kernel"]["pid"])
                process.kill()
                deadline = time.monotonic() + 25
                while time.monotonic() < deadline:
                    code, body = get("/api/trace?" + urlencode({"after": cursor, "session": session}))
                    if code == 200:
                        resumed = json.loads(body)
                        if resumed["session_id"] != session:
                            break
                    time.sleep(.2)
                else:
                    self.fail("La trace n’a pas repris après le redémarrage du broker.")
                self.assertTrue(resumed["gap"])
            finally:
                cli("stop", check=False)


if __name__ == "__main__":
    unittest.main()
