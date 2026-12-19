"""Real process sampling and source-only entrypoint tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from mastermodule.module.module_benchmark.collectors import ProcessCollector
from mastermodule.module.module_benchmark.masterlib_profile import summarize_snapshot
from mastermodule.module.module_benchmark.report import statistics, write_report
from mastermodule.module.module_benchmark.runner import run_campaign
from mastermodule.catalog import ModuleCatalog

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src/mastermodule/module/module_benchmark"


class BenchmarkTests(unittest.TestCase):
    def test_real_process_and_descendant(self):
        # The child lets its own descendant finish naturally, even if a test fails.
        command = "import subprocess,sys; p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(2)']); print(p.pid,flush=True); p.wait()"
        with subprocess.Popen([sys.executable, "-c", command], stdout=subprocess.PIPE,
                              text=True) as process:
            child_pid = int(process.stdout.readline())
            collector = ProcessCollector([process.pid])
            first = collector.sample()
            self.assertEqual({p["pid"] for p in first["processes"]}, {process.pid, child_pid})
            self.assertTrue(all(p["cpu_percent_one_core"] is None for p in first["processes"]))
            time.sleep(.1)
            second = collector.sample()
            self.assertTrue(all(p["cpu_percent_one_core"] is not None for p in second["processes"]))
            self.assertTrue(all(p["rss_bytes"] > 0 for p in second["processes"]))
            self.assertEqual(second["roots_present"], 1)
            self.assertIsNone(process.poll())

    def test_direct_cli_from_source_without_pythonpath(self):
        with tempfile.TemporaryDirectory() as output:
            report = Path(output) / "report.json"
            with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(3)"]) as target:
                env = dict(os.environ)
                env.pop("PYTHONPATH", None)
                command = [sys.executable, "main.py", "--pid", str(target.pid),
                           "--phase", "test", "--duration", ".75", "--interval", ".25",
                           "--output", str(report)]
                result = subprocess.run(command, cwd=MODULE, env=env, capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads(report.read_text())
                self.assertGreaterEqual(data["summary"]["samples"], 2)
                self.assertEqual(data["target_pids"], [target.pid])
                self.assertEqual(data["summary"]["incomplete_samples"], 0)
                self.assertIsNone(target.poll())
                previous = report.read_bytes()
                self.assertNotEqual(subprocess.run(command, cwd=MODULE, env=env,
                                    capture_output=True, timeout=5).returncode, 0)
                self.assertEqual(report.read_bytes(), previous)

    def test_snapshot_projection_and_redaction(self):
        data = {"revision": 4, "token": "secret", "snapshot": {"registry": {"entries": {"secret": {}}}},
                "availability": {"connected": True, "stale": False},
                "metrics": {"metrics_sequence": 9, "system": {"cpu_percent": 5},
                            "processes": {"private": {"cpu_percent": 2, "memory_rss_bytes": 100},
                                          "unknown": {"cpu_percent": None, "memory_rss_bytes": 200}}}}
        summary = summarize_snapshot(data)
        self.assertEqual(summary["registered_cpu_percent_one_core"], {"sum": 2, "known": 1, "total": 2})
        self.assertEqual(summary["registered_rss_bytes"]["sum"], 300)
        self.assertEqual(summary["registry_entries"], 1)
        self.assertNotIn("secret", json.dumps(summary))
        self.assertNotIn("private", json.dumps(summary))

    def test_registry_entries_missing_empty_and_invalid(self):
        for data, expected in (
            ({"snapshot": {"registry": {"entries": {}}}}, 0),
            ({"snapshot": {"registry": {"entries": {"a": {}, "b": {}}}}}, 2),
            ({"snapshot": {"registry": {}}}, None),
            ({"snapshot": {"registry": {"entries": None}}}, None),
            ({"snapshot": {"registry": {"entries": []}}}, None),
            ({"snapshot": {"registry": None}}, None),
            ({"snapshot": None}, None),
            ({"registry": {"entries": {"legacy": {}}}}, None),
            ({}, None),
        ):
            with self.subTest(data=data):
                summary = summarize_snapshot(data)
                self.assertEqual(summary["registry_entries"], expected)

    def test_validation_statistics_and_output(self):
        for duration, interval in ((0, 1), (float("nan"), 1), (2, 0), (601, 1)):
            with self.assertRaises(ValueError):
                run_campaign([os.getpid()], phase="test", duration=duration, interval=interval)
        with self.assertRaises(ValueError):
            ProcessCollector([os.getpid()])
        self.assertEqual(statistics([1, 2, 3, 4, None])["p95"], 4)
        self.assertEqual(statistics([None])["count"], 0)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.json"
            write_report(path, {"a": 1})
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                write_report(path, {"a": 2})
            self.assertEqual(json.loads(path.read_text()), {"a": 1})

    def test_declared_job_and_parameter_validation(self):
        manifest, directory = ModuleCatalog(MODULE.parent).discover()["benchmark"]
        self.assertEqual(directory.resolve(), MODULE.resolve())
        self.assertTrue(manifest.job_available)
        self.assertEqual(manifest.default_command, "benchmark.measure")
        command = manifest.command(manifest.default_command)
        self.assertTrue(command.copy_artifacts)
        args = {"pid": [1, 2], "phase": "test"}
        self.assertEqual(command.validate_arguments(args),
                         {**args, "duration": 30, "interval": 1, "repo": [],
                          "timeout_seconds": 300})
        for invalid in ({"pid": []}, {"pid": [0]}, {"pid": [True]}, {"pid": 1},
                        {"phase": "bad phase"}, {"duration": 601}, {"interval": .1},
                        {"duration": float("nan")}, {"output_directory": "/tmp"},
                        {"output": "/tmp/x.json"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                command.validate_arguments({**args, **invalid})

    @unittest.skipUnless(os.name == "posix", "Runtime Linux requis")
    def test_real_kernel_manual_and_programmatic(self):
        with tempfile.TemporaryDirectory(prefix="master-d17-") as directory:
            base = Path(directory)
            project = base / "d17test"
            (project / "config").mkdir(parents=True)
            (project / "config/config.ini").write_text(
                f"[system]\napp_path = {project}\nvenv_path =\n[node]\n[metier]\n")
            runtime = base / "runtime"
            runtime.mkdir(mode=0o700)
            env = dict(os.environ, XDG_RUNTIME_DIR=str(runtime),
                       MASTERSTRUCT_WORKSPACE="local", PYTHONPATH=str(ROOT / "src"))

            def cli(*args, expected=0):
                result = subprocess.run([sys.executable, "-m", "masterboot.cli", *args],
                                        cwd=project, env=env, text=True, capture_output=True,
                                        timeout=90)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                return result.stdout

            self.assertIn("benchmark", cli("help"))
            self.assertIn("--pid", cli("help", "benchmark"))
            self.assertIn("--pid", cli("benchmark", "--help"))
            try:
                cli("start")
                target = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
                try:
                    output = cli("benchmark", "--pid", str(target.pid), "--phase", "manual",
                                 "--duration", "1", "--interval", ".25")
                    event = json.loads(output[output.index("{"):])
                    self.assertEqual(event["state"], "COMPLETED")
                    self.assertEqual(event["request_context"]["origin"], "user.manual")
                    self.assertNotIn("samples", event["result"])
                    report = project / "data/reports/benchmark" / event["job_id"] / "benchmark.json"
                    copy = project / "tmp/module/benchmark" / event["job_id"] / report.name
                    self.assertEqual(copy.read_bytes(), report.read_bytes())
                    self.assertEqual(report.stat().st_mode & 0o777, 0o600)
                    self.assertEqual(copy.stat().st_mode & 0o777, 0o600)
                    data = json.loads(report.read_text())
                    self.assertEqual(data["target_pids"], [target.pid])
                    self.assertEqual(data["job_context"]["job_id"], event["job_id"])
                    self.assertEqual(data["job_context"]["request_context"], event["request_context"])
                    self.assertGreaterEqual(data["summary"]["samples"], 2)
                    self.assertEqual(data["summary"]["incomplete_samples"], 0)

                    cli("benchmark", "--pid", "0", "--phase", "invalid", expected=2)
                    output = cli("benchmark", "--pid", str(target.pid), "--phase", "invalid",
                                 "--duration", "2", "--timeout-seconds", "1", expected=1)
                    self.assertEqual(json.loads(output[output.index("{"):])["state"], "FAILED")

                    # Use the same public client as other authorised components, not the CLI.
                    code = """import json, os, sys
from pathlib import Path
from masterkernel.paths import build_paths
from masterbus.security import load_local_credential
from mastermodule.client import MasterModuleClient
root = Path.cwd()
paths = build_paths(root.name, app_root=str(root), mode="local")
endpoint = paths.master_endpoint.with_name(f"{root.name}.bus.endpoint.json")
client = MasterModuleClient.connect(endpoint, f"masterboot.diagnostic.{os.getpid()}",
    credential=load_local_credential(endpoint, "diagnostic"))
try:
    args = {"pid": [int(sys.argv[1])], "phase": "programmatic", "duration": 1, "interval": .25}
    try:
        client.submit_job("benchmark", "benchmark.measure", {**args, "output_directory": "/tmp"})
    except RuntimeError:
        pass
    else:
        raise AssertionError("Reserved parameter admitted")
    accepted = client.submit_job("benchmark", "benchmark.measure", args)
    event = client.wait_job(accepted["job_id"], timeout=30)
    assert event["state"] == "COMPLETED", event
    assert event["request_context"]["origin"] == "system.manual", event
    assert "samples" not in event["result"], event
    report = root / "data/reports/benchmark" / event["job_id"] / "benchmark.json"
    data = json.loads(report.read_text())
    assert data["phase"] == "programmatic", data
    assert data["job_context"]["request_context"] == event["request_context"], data
    assert data["summary"]["samples"] >= 2, data
    assert not (root / "tmp/module/benchmark" / event["job_id"]).exists()
finally:
    client.close()
"""
                    result = subprocess.run([sys.executable, "-c", code, str(target.pid)],
                                            cwd=project, env=env, text=True,
                                            capture_output=True, timeout=60)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIsNone(target.poll())
                finally:
                    # Only the test harness terminates its own artificial target.
                    target.terminate()
                    target.wait(timeout=5)
            finally:
                cli("stop")


if __name__ == "__main__":
    unittest.main()
