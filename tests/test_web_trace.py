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

                def get(path, headers=None, method="GET", body=None):
                    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=8)
                    try:
                        conn.request(method, path, body=body, headers=headers if headers is not None else {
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
                self.assertFalse(start["enabled"])
                self.assertEqual(start["latest_sequence"], 0)
                auth = {"Authorization": "Bearer " + url.fragment,
                        "Origin": f"http://{url.netloc}", "Content-Type": "application/json"}
                def set_trace(enabled):
                    code, response = get("/api/trace/set", auth, "POST", json.dumps({"enabled":enabled}))
                    self.assertEqual(code, 200, response)
                    return json.loads(response)
                self.assertEqual(get("/api/trace/set", {**auth, "Origin":"https://example.org"},
                                     "POST", '{"enabled":true}')[0], 403)
                self.assertEqual(get("/api/trace/set", {**auth, "Authorization":""},
                                     "POST", '{"enabled":true}')[0], 401)
                self.assertEqual(get("/api/trace/set", auth, "POST", '{"enabled":"true"}')[0], 400)
                self.assertEqual(get("/api/trace/set", auth, "POST", '{"enabled":true,"other":0}')[0], 400)
                self.assertEqual(get("/api/trace/set")[0], 404)
                ack = set_trace(True)
                self.assertTrue(ack["enabled"])
                self.assertNotEqual(ack["session_id"], start["session_id"])
                self.assertEqual(set_trace(True)["session_id"], ack["session_id"])
                start = json.loads(get("/api/trace")[1])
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
                self.assertTrue(resumed["enabled"])
                # La lecture directe peut reprendre avant que le superviseur
                # ait confirmé la nouvelle génération dans son registre.
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    code, body = get("/api/snapshot")
                    if code == 200:
                        status = json.loads(body)
                        replacement = next(
                            (e for e in status["snapshot"]["registry"]["entries"].values()
                             if e.get("nom") == "masterbus" and e.get("type") == "subprocess"), {})
                        if (not status["availability"]["stale"] and replacement.get("pid")
                                and replacement["pid"] != process.pid and replacement.get("state") == "RUNNING"):
                            break
                    time.sleep(.2)
                else:
                    self.fail("La nouvelle génération du broker n'est pas confirmée dans le registre.")
                off = set_trace(False)
                self.assertFalse(off["enabled"])
                self.assertNotEqual(off["session_id"], resumed["session_id"])
                client = MasterBusClient(endpoint, identity, credential_profile="diagnostic", timeout=5)
                try:
                    client.connect(())
                    # En OFF le service continue à répondre ; ni file ni registre modifiés.
                    self.assertTrue(client.request("masterihm.service", "ihm.snapshot", timeout=5)["ok"])
                    self.assertEqual(client.read_trace()["latest_sequence"], 0)
                    self.assertEqual(client.read_trace()["events"], [])
                finally:
                    client.close()
                self.assertEqual(set_trace(False)["session_id"], off["session_id"])
                # Un second redémarrage du broker respecte le dernier choix OFF.
                snapshot = json.loads(get("/api/snapshot")[1])["snapshot"]
                broker = next(e for e in snapshot["registry"]["entries"].values()
                              if e.get("nom") == "masterbus" and e.get("type") == "subprocess")
                self.assertNotEqual(broker["pid"], process.pid)
                psutil.Process(broker["pid"]).kill()
                deadline = time.monotonic() + 25
                while time.monotonic() < deadline:
                    code, body = get("/api/trace?"+urlencode({"after":0, "session":off["session_id"]}))
                    if code == 200 and json.loads(body)["session_id"] != off["session_id"]:
                        self.assertFalse(json.loads(body)["enabled"])
                        self.assertEqual(json.loads(body)["latest_sequence"], 0)
                        break
                    time.sleep(.2)
                else:
                    self.fail("Le broker n'a pas repris en OFF.")
                print("D05f.3 : OFF/ON/OFF, IPC réel, deux relances broker, aucune trace en OFF.")
            finally:
                cli("stop", check=False)


if __name__ == "__main__":
    unittest.main()
