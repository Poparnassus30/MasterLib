"""D19a: separate pinned contexts, declared job, real CLI and APP_CORE."""
import http.client
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

import psutil

from mastercontext import AIContextBuilder, ContextBuildError
from mastermodule.catalog import ModuleCatalog
from mastermodule.module.module_ai_context import main as context_module

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "src/mastermodule/module/module_ai_context"
NAMES = {"context_masterlib.md", "context_app_core.md"}


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=Test", "-c",
         "user.email=test@example.invalid", "-c", "commit.gpgsign=false", *args],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def fixture(repo, name, content):
    (repo / "docs").mkdir(parents=True)
    (repo / "docs/context.json").write_text(json.dumps({
        "schema": 1, "project": name,
        "documents": [{"path": "docs/rules.md", "priority": 0, "required": True}],
    }), encoding="utf-8")
    (repo / "docs/rules.md").write_text(content, encoding="utf-8")
    git(repo, "init", "-q")
    git(repo, "add", "docs")
    git(repo, "commit", "-qm", "fixture")
    return git(repo, "rev-parse", "HEAD")


class ContextModuleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="context-test-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.app = self.base / "sample"
        self.app_sha = fixture(self.app, "sample", "# APP_ONLY_COMMITTED")
        self.master = self.base / "master"
        self.master_sha = fixture(self.master, "MasterLib", "# MASTER_ONLY_COMMITTED")
        self.output = self.base / "out"
        self.output.mkdir()

    def test_manifest_admits_no_path_argument(self):
        manifest, root = ModuleCatalog.installed().discover()["context"]
        self.assertEqual(root, MODULE)
        self.assertTrue(manifest.job_available)
        spec = manifest.command("context.build")
        self.assertEqual(manifest.default_command, spec.name)
        self.assertEqual(spec.validate_arguments({})["max_chars"], 65000)
        for arguments in ({"repo": str(self.app)}, {"project_root": str(self.app)},
                          {"output_directory": str(self.output)}, {"max_chars": 250001}):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                spec.validate_arguments(arguments)

    def test_separate_contexts_freeze_both_revisions_before_read(self):
        builder = AIContextBuilder()
        original = builder._build
        calls = []

        def advance_second_after_first(repos, **kwargs):
            result = original(repos, **kwargs)
            calls.append(result)
            if len(calls) == 1:
                (self.app / "docs/rules.md").write_text("NEW COMMIT", encoding="utf-8")
                git(self.app, "commit", "-qam", "advance")
            return result

        with patch.object(builder, "_build", side_effect=advance_second_after_first):
            master, app = builder.build_separate([self.master, self.app], max_chars=5000)
        self.assertEqual(master.repositories[0].commit, self.master_sha)
        self.assertEqual(app.repositories[0].commit, self.app_sha)
        self.assertIn("APP_ONLY_COMMITTED", app.to_markdown())
        self.assertNotIn("NEW COMMIT", app.to_markdown())
        self.assertNotIn("MASTER_ONLY_COMMITTED", app.to_markdown())
        self.assertNotIn("APP_ONLY_COMMITTED", master.to_markdown())

    def test_private_artifacts_and_dirty_exclusion(self):
        (self.app / "docs/rules.md").write_text("LOCAL_SECRET", encoding="utf-8")
        with patch.object(context_module, "_source_root", return_value=self.master):
            result = context_module._generate(self.app, self.output, 5000)
        artifacts = result["artifacts"]
        self.assertEqual({a["name"] for a in artifacts}, NAMES)
        self.assertEqual({a["commit"] for a in artifacts}, {self.app_sha, self.master_sha})
        self.assertTrue(artifacts[1]["dirty"])
        for path in self.output.iterdir():
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertNotIn("LOCAL_SECRET", path.read_text())
        previous = {path.name: path.read_bytes() for path in self.output.iterdir()}
        with patch.object(context_module, "_source_root", return_value=self.master):
            with self.assertRaisesRegex(ContextBuildError, "existe déjà"):
                context_module._generate(self.app, self.output, 5000)
        self.assertEqual(previous, {path.name: path.read_bytes() for path in self.output.iterdir()})

    def test_missing_manifest_and_budget_fail_without_files(self):
        (self.master / "docs/rules.md").write_text("X" * 2000, encoding="utf-8")
        git(self.master, "commit", "-qam", "large required section")
        with patch.object(context_module, "_source_root", return_value=self.master):
            with self.assertRaisesRegex(ContextBuildError, "Budget insuffisant"):
                context_module._generate(self.app, self.output, 1000)
            self.assertEqual(list(self.output.iterdir()), [])
            git(self.app, "rm", "docs/context.json")
            git(self.app, "commit", "-qm", "no context")
            with self.assertRaisesRegex(ContextBuildError, "sample.*docs/context.json"):
                context_module._generate(self.app, self.output, 5000)
        self.assertEqual(list(self.output.iterdir()), [])

    def test_symlink_output_and_same_repo_rejected(self):
        link = self.base / "link"
        link.symlink_to(self.output, target_is_directory=True)
        with patch.object(context_module, "_source_root", return_value=self.master):
            with self.assertRaises(ContextBuildError):
                context_module._generate(self.app, link, 5000)
            with self.assertRaises(ContextBuildError):
                context_module._generate(self.master, self.output, 5000)
            target = self.output / "context_app_core.md"
            target.symlink_to(self.base / "nonexistent")
            with self.assertRaises(ContextBuildError):
                context_module._generate(self.app, self.output, 5000)
        self.assertFalse((self.base / "nonexistent").exists())

    def test_wheel_without_checkout_explicit_failure(self):
        with patch.object(context_module.mastercontext, "__file__", str(self.base / "site-packages/mastercontext/__init__.py")):
            with self.assertRaisesRegex(ContextBuildError, "checkout requis"):
                context_module._source_root()

    def test_source_only_cli(self):
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        response = subprocess.run(
            [sys.executable, "-S", "main.py", "--app-root", str(self.app),
             "--output", str(self.output)],
            cwd=MODULE, env=env, capture_output=True, text=True, timeout=40,
        )
        self.assertEqual(response.returncode, 0, response.stderr)
        self.assertEqual({path.name for path in self.output.iterdir()}, NAMES)
        self.assertIn(self.app_sha, (self.output / "context_app_core.md").read_text())


@unittest.skipUnless(os.name == "posix", "Runtime Linux requis")
class ContextRuntimeTests(unittest.TestCase):
    def test_cli_app_core_refusals_and_cancel_real_kernel(self):
        with tempfile.TemporaryDirectory(prefix="master-d19-") as directory:
            base = Path(directory)
            project = base / "d19test"
            app_sha = fixture(project, "D19Test", "# APP_CORE_ONLY")
            (project / "docs/rules.md").write_text("NEVER_EXPORT_LOCAL", encoding="utf-8")
            (project / "config").mkdir()
            (project / "config/config.ini").write_text(
                f"[system]\napp_path = {project}\nvenv_path =\n[node]\n[metier]\n"
            )
            (project / "src").mkdir()
            (project / "src/app.py").write_text('''import json, time
from pathlib import Path
from masterbus import MasterBusClient
from mastermodule import MasterModuleClient
while not Path("request.ready").exists():
    time.sleep(.05)
client = MasterModuleClient(MasterBusClient.from_environment())
try:
    try:
        client.submit_job("context", "context.build", {"repo": "/tmp"})
    except RuntimeError:
        pass
    else:
        raise AssertionError("Arbitrary repo accepted")
    accepted = client.submit_job("context", "context.build", {})
    event = client.wait_job(accepted["job_id"], timeout=30)
    Path("app.result.tmp").write_text(json.dumps(event))
    Path("app.result.tmp").rename("app.result.json")
finally:
    client.close()
while True:
    time.sleep(1)
''')
            runtime = base / "runtime"
            runtime.mkdir(mode=0o700)
            # Controlled slow Git invocation in the isolated runtime only.
            shim = base / "bin"
            shim.mkdir()
            real_git = shutil.which("git")
            delay = base / "delay"
            ready = base / "git.ready"
            script = shim / "git"
            script.write_text(
                '#!/bin/sh\n'
                'if [ -f "$CONTEXT_TEST_DELAY" ] && [ "$1" = "--no-pager" ]; then\n'
                '  echo $$ > "$CONTEXT_TEST_READY"\n  exec sleep 120\nfi\n'
                'exec "$CONTEXT_TEST_GIT" "$@"\n'
            )
            script.chmod(0o700)
            env = dict(os.environ, XDG_RUNTIME_DIR=str(runtime), MASTERSTRUCT_WORKSPACE="local",
                       PYTHONPATH=str(ROOT / "src"), PATH=str(shim) + os.pathsep + os.environ["PATH"],
                       CONTEXT_TEST_DELAY=str(delay), CONTEXT_TEST_READY=str(ready),
                       CONTEXT_TEST_GIT=real_git)
            command = [sys.executable, "-m", "masterboot.cli"]

            def cli(*args, expected=0):
                result = subprocess.run(command + list(args), cwd=project, env=env,
                                        capture_output=True, text=True, timeout=70)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                return result.stdout

            def event(output):
                return json.loads(output[output.index("{"):])

            def wait_file(path):
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline:
                    if path.is_file() and path.stat().st_size:
                        return
                    time.sleep(.05)
                self.fail(f"Fichier attendu absent : {path.name}")

            requester = None
            try:
                self.assertIn("context.build", cli("help", "context"))
                cli("start")
                completed = event(cli("context"))
                self.assertEqual(completed["state"], "COMPLETED")
                self.assertEqual(completed["module_id"], "context")
                self.assertEqual(completed["request_context"]["origin"], "user.manual")
                output = Path(completed["output_directory"])
                copied = Path(completed["workspace_copy_directory"])
                self.assertEqual({p.name for p in output.iterdir()}, NAMES)
                self.assertEqual({p.name for p in copied.iterdir()}, NAMES)
                for name in NAMES:
                    self.assertEqual((output / name).read_bytes(), (copied / name).read_bytes())
                    self.assertEqual(stat.S_IMODE((copied / name).stat().st_mode), 0o600)
                app_doc = (output / "context_app_core.md").read_text()
                self.assertIn(app_sha, app_doc)
                self.assertIn("APP_CORE_ONLY", app_doc)
                self.assertNotIn("NEVER_EXPORT_LOCAL", app_doc)
                self.assertIn(git(ROOT, "rev-parse", "HEAD"), (output / "context_masterlib.md").read_text())

                # The actual projected register must link the new module and
                # its completed job without a UI-specific adapter.
                url = urlsplit(cli("web").strip())
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline:
                    conn = http.client.HTTPConnection(url.hostname, url.port, timeout=5)
                    try:
                        conn.request("GET", "/api/snapshot", headers={
                            "Authorization": "Bearer " + url.fragment,
                        })
                        response = conn.getresponse()
                        self.assertEqual(response.status, 200)
                        entries = json.loads(response.read())["snapshot"]["registry"]["entries"]
                    finally:
                        conn.close()
                    module = next((e for e in entries.values() if e.get("type") == "module"
                                   and e.get("module_nom") == "context"), None)
                    job = next((e for e in entries.values() if e.get("type") == "job"
                                and e.get("job_id") == completed["job_id"]), None)
                    if module and job and job.get("status") == "completed":
                        break
                    time.sleep(.1)
                else:
                    self.fail("Contexte et résultat absent du registre projeté")
                expected_ref = {"scope": "masterlib", "path": "mastermodule/module/module_ai_context"}
                self.assertEqual(module["model_ref"], expected_ref)
                self.assertEqual(job["model_ref"], expected_ref)

                (project / "request.ready").touch()
                wait_file(project / "app.result.json")
                app_event = json.loads((project / "app.result.json").read_text())
                self.assertEqual(app_event["state"], "COMPLETED", app_event)
                self.assertEqual(app_event["request_context"]["actor_id"], "d19test.app_core")
                self.assertEqual(app_event["request_context"]["requester_component_id"],
                                 "masterkernel.service.manager.forwarder")
                self.assertEqual({a["name"] for a in app_event["result"]["artifacts"]}, NAMES)
                self.assertFalse((project / "tmp/module/context" / app_event["job_id"]).exists())
                cli("context", "--repo", str(base), expected=2)

                failed = event(cli("context", "--max-chars", "1000", expected=1))
                self.assertEqual(failed["state"], "FAILED")
                self.assertEqual(list(Path(failed["output_directory"]).iterdir()), [])
                self.assertNotIn("workspace_copy_directory", failed)

                # Start a real context worker, block its Git subprocess and stop
                # the instance; the generic controller must publish CANCELLED.
                delay.touch()
                requester = subprocess.Popen(command + ["context"], cwd=project, env=env,
                                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                wait_file(ready)
                git_process = psutil.Process(int(ready.read_text()))
                self.assertTrue(git_process.is_running())
                cli("stop")
                out, _ = requester.communicate(timeout=15)
                self.assertEqual(requester.returncode, 1, out)
                cancelled = event(out)
                self.assertEqual(cancelled["state"], "CANCELLED", out)
                self.assertNotIn("workspace_copy_directory", cancelled)
                try:
                    self.assertEqual(git_process.status(), psutil.STATUS_ZOMBIE)
                except psutil.NoSuchProcess:
                    pass
            finally:
                delay.unlink(missing_ok=True)
                subprocess.run(command + ["stop"], cwd=project, env=env,
                               capture_output=True, timeout=70)
                if requester is not None and requester.poll() is None:
                    requester.kill()
                    requester.communicate(timeout=10)
