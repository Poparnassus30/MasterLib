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
        data = {"revision": 4, "token": "secret", "registry": {"entries": {"secret": {}}},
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

    def test_not_registered(self):
        self.assertFalse((MODULE / "manifest.json").exists())
        catalog = ModuleCatalog(MODULE.parent).discover()
        self.assertNotIn("benchmark", catalog)


if __name__ == "__main__":
    unittest.main()
