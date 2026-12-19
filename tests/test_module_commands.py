"""D09a : manifeste déclaratif, aide, admission et exécution d'un nouveau module."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from masterboot import cli
from mastermodule.catalog import ModuleCatalog
from mastermodule.controller import ModuleController
from mastermodule.manifest import ModuleManifest

ROOT = Path(__file__).resolve().parents[1]


def declaration(module_id="counter", *, name=None):
    return {"schema_version": 1, "module_id": module_id, "name": name or module_id,
            "version": "1", "execution_mode": "job", "entrypoint": "main.py",
            "description": "Module de test indépendant", "default_command": "count.run",
            "commands": [{"name": "count.run", "description": "Compte les valeurs",
                          "copy_artifacts": True, "arguments": [
                              {"name": "count", "type": "integer", "required": True,
                               "minimum": 1, "maximum": 8, "help": "Nombre"},
                              {"name": "label", "type": "string", "default": "default",
                               "help": "Étiquette"},
                              {"name": "tag", "type": "string", "repeatable": True,
                               "default": [], "help": "Tags"},
                              {"name": "flag", "type": "boolean", "default": False,
                               "help": "Indicateur"},
                          ]}]}


def write_module(root, directory="module_counter", manifest=None, code=None):
    module = root / directory
    module.mkdir(parents=True)
    (module / "manifest.json").write_text(json.dumps(manifest if manifest is not None else declaration()), encoding="utf-8")
    (module / "main.py").write_text(code or 'raise RuntimeError("Discovery must not import code")\n', encoding="utf-8")
    return module


class ModuleContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.module = write_module(self.root)
        self.manifest = ModuleManifest.load(self.module / "manifest.json")

    def test_normalization_and_defaults(self):
        cmd = self.manifest.command("count.run")
        self.assertEqual(cmd.validate_arguments({"count": 2, "tag": ["a", "b"]}),
                         {"count": 2, "label": "default", "tag": ["a", "b"], "flag": False, "timeout_seconds": 300})
        for args in ({}, {"count": True}, {"count": "2"}, {"count": 0}, {"count": 9},
                     {"count": 1, "output_directory": "/tmp"}, {"count": 1, "flag": "false"},
                     {"count": 1, "tag": "x"}, {"count": 1, "timeout_seconds": 0}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                cmd.validate_arguments(args)

    def test_catalog_isolates_duplicates_invalid_and_reserved(self):
        write_module(self.root, "duplicate", declaration())
        write_module(self.root, "other", declaration("other"))
        write_module(self.root, "bad", declaration("help"))
        write_module(self.root, "broken", {"module_id": "broken"})
        catalog = ModuleCatalog(self.root)
        self.assertEqual(set(catalog.discover()), {"other"})
        self.assertEqual(len(catalog.errors), 4)

    def test_reject_reserved_arguments_and_duplicate_flags(self):
        for name, flag in (("output_directory", "--output"), ("other", "--project-root"), ("other", "--count")):
            manifest = declaration()
            manifest["commands"][0]["arguments"].append({"name": name, "flags": [flag], "type": "string", "help": "x"})
            (self.module / "manifest.json").write_text(json.dumps(manifest))
            with self.assertRaises(ValueError):
                ModuleManifest.load(self.module / "manifest.json")

    def test_help_discovered_without_importing_module_or_kernel(self):
        with patch.object(ModuleCatalog, "installed", return_value=ModuleCatalog(self.root)), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["help"]), 0)
            self.assertEqual(cli.main(["help", "counter"]), 0)
        self.assertIn("counter", out.getvalue())
        self.assertIn("--count", out.getvalue())
        self.assertIn("--tag", out.getvalue())

    def test_catalog_table_keeps_commands_states_and_literal_text(self):
        manifest = declaration("alpha", name="Alpha [literal]")
        manifest["version"] = "2.3"
        manifest["commands"].append({"name": "count.other", "description": "Autre commande",
                                     "arguments": []})
        write_module(self.root, "alpha", manifest)
        service = declaration("service_demo")
        service["execution_mode"] = "service"
        write_module(self.root, "service_demo", service)
        write_module(self.root, "invalid", manifest={"module_id": "invalid"})
        for width, heading in ((100, "Mode / admission"), (65, "Détails")):
            with self.subTest(width=width), patch.dict(os.environ, {"COLUMNS": str(width)}), patch.object(
                    ModuleCatalog, "installed", return_value=ModuleCatalog(self.root)):
                output = cli._module_help_epilog()
                for item in (heading, "alpha", "[literal]", "v2.3", "count.run", "count.other",
                             "(défaut)", "service_demo", "non admis", "Manifeste refusé",
                             "master help <module_id>", "Admission déclarative"):
                    self.assertIn(item, output)
                self.assertLess(output.index("alpha"), output.index("counter"))
                self.assertIn("╭", output)
                self.assertNotIn("\x1b", output)
                self.assertTrue(all(len(line) <= width for line in output.splitlines()
                                    if line.startswith(("╭", "│", "├", "╰"))))

    def test_general_help_alias_and_empty_catalog(self):
        empty = self.root / "empty"
        empty.mkdir()
        with patch.object(ModuleCatalog, "installed", return_value=ModuleCatalog(empty)):
            with contextlib.redirect_stdout(io.StringIO()) as command_output:
                self.assertEqual(cli.main(["help"]), 0)
            with contextlib.redirect_stdout(io.StringIO()) as argparse_output, self.assertRaises(SystemExit) as exc:
                cli.main(["--help"])
            self.assertEqual(exc.exception.code, 0)
            self.assertEqual(command_output.getvalue(), argparse_output.getvalue())
            self.assertIn("Aucun module déclaré.", command_output.getvalue())

    def test_admission_refuses_bad_params_before_allocating_slot(self):
        controller = ModuleController.__new__(ModuleController)
        controller.modules = ModuleCatalog(self.root).discover()
        controller._slots = Mock()
        bus = Mock()
        msg = SimpleNamespace(payload={"module_id": "counter", "command": "count.run", "arguments": {"count": 12}})
        controller._accept_job(bus, msg)
        self.assertFalse(bus.reply.call_args.args[1]["accepted"])
        controller._slots.acquire.assert_not_called()

    def test_legacy_or_service_not_admitted(self):
        for mode, schema in (("job", False), ("service", True)):
            manifest = declaration()
            manifest["execution_mode"] = mode
            if not schema:
                for name in ("schema_version", "commands", "default_command"):
                    del manifest[name]
            (self.module / "manifest.json").write_text(json.dumps(manifest))
            candidate = ModuleManifest.load(self.module / "manifest.json")
            self.assertFalse(candidate.job_available)
            with self.assertRaises(ValueError):
                candidate.command("count.run")


@unittest.skipUnless(os.name == "posix", "Runtime Linux requis")
class ModuleIntegrationTests(unittest.TestCase):
    def test_new_module_cli_and_public_client_real_kernel(self):
        with tempfile.TemporaryDirectory(prefix="master-d09-") as temporary:
            base = Path(temporary)
            source = base / "src"
            shutil.copytree(ROOT / "src", source, ignore=shutil.ignore_patterns("__pycache__"))
            write_module(source / "mastermodule/module", code='''from pathlib import Path
import json

def execute(payload, *, logger):
    data = {k: payload[k] for k in ('count', 'label', 'tag', 'flag')}
    target = Path(payload['output_directory']) / 'result.json'
    target.write_text(json.dumps(data))
    return {'data': data, 'artifacts': [{'name': target.name, 'path': str(target)}]}
''')
            project = base / "d09test"
            (project / "config").mkdir(parents=True)
            (project / "config/config.ini").write_text(f"[system]\napp_path = {project}\nvenv_path =\n[node]\n[metier]\n")
            runtime = base / "runtime"
            runtime.mkdir(mode=0o700)
            env = dict(os.environ, XDG_RUNTIME_DIR=str(runtime), MASTERSTRUCT_WORKSPACE="local", PYTHONPATH=str(source))

            def run_cli(*args, expected=0):
                result = subprocess.run([sys.executable, "-m", "masterboot.cli", *args], cwd=project,
                                        env=env, text=True, capture_output=True, timeout=90)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                return result.stdout

            self.assertIn("counter", run_cli("help"))
            self.assertIn("--count", run_cli("help", "counter"))
            try:
                run_cli("start")
                output = run_cli("counter", "--count", "3", "--tag", "a", "--tag", "b", "--flag")
                event = json.loads(output[output.index("{"):])
                self.assertEqual(event["state"], "COMPLETED")
                self.assertEqual(event["result"]["data"], {"count": 3, "label": "default", "tag": ["a", "b"], "flag": True})
                self.assertEqual(event["request_context"]["origin"], "user.manual")
                self.assertTrue((project / "data/reports/counter" / event["job_id"] / "result.json").is_file())
                self.assertTrue((project / "tmp/module/counter" / event["job_id"] / "result.json").is_file())
                run_cli("counter", "count.run", "--count", "9", expected=2)
                code = '''import os
from pathlib import Path
from masterkernel.paths import build_paths
from masterbus.security import load_local_credential
from mastermodule.client import MasterModuleClient
root = Path.cwd(); name = root.name
paths = build_paths(name, app_root=str(root), mode="local")
endpoint = paths.master_endpoint.with_name(f"{name}.bus.endpoint.json")
client = MasterModuleClient.connect(endpoint, f"masterboot.diagnostic.{os.getpid()}", credential=load_local_credential(endpoint, "diagnostic"))
try:
    accepted = client.submit_job("counter", "count.run", {"count": 2})
    event = client.wait_job(accepted["job_id"], timeout=30)
    assert event["state"] == "COMPLETED", event
    assert event["request_context"]["origin"] == "system.manual", event
    assert event["result"]["data"]["count"] == 2, event
    try:
        client.submit_job("counter", "count.run", {"count": 100, "output_directory": "/tmp"})
    except RuntimeError:
        pass
    else:
        raise AssertionError("Invalid request admitted")
finally:
    client.close()
'''
                result = subprocess.run([sys.executable, "-c", code], cwd=project, env=env, text=True, capture_output=True, timeout=60)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            finally:
                subprocess.run([sys.executable, "-m", "masterboot.cli", "stop"], cwd=project, env=env,
                               text=True, capture_output=True, timeout=60)

    def test_pyreverse_standalone_no_pythonpath(self):
        with tempfile.TemporaryDirectory(prefix="pyreverse-direct-") as temporary:
            base = Path(temporary)
            source = base / "input"
            source.mkdir()
            (source / "demo.py").write_text("class Demo:\n    pass\n")
            module = ROOT / "src/mastermodule/module/module_pyreverse"
            env = os.environ.copy(); env.pop("PYTHONPATH", None)
            result = subprocess.run([sys.executable, "main.py", "--source", str(source), "--output", str(base / "out"), "--format", "dot"], cwd=module, env=env, text=True, capture_output=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((base / "out/job_manifest.json").is_file())
