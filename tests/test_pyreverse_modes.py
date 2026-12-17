"""Tests des modes de cartographie statique de Pyreverse."""

import json
import logging
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from mastermodule.module.module_pyreverse import main as pyreverse


class PyreverseModesTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "app"
        (self.source / "src").mkdir(parents=True)
        (self.source / "src" / "app.py").write_text("class App: pass\n", encoding="utf-8")
        self.output = self.root / "output"
        self.logger = logging.getLogger("test.pyreverse")

    def run_analysis(self, **options):
        commands = []

        def fake_run(command, **_kwargs):
            commands.append(command)
            analysis_root = Path(command[command.index("--source-roots") + 1])
            self.staged_files = {
                str(path.relative_to(analysis_root))
                for path in analysis_root.rglob("*.py")
            }
            (self.output / "classes_app.dot").write_text("digraph {}", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0, "", "")

        with patch.object(pyreverse.subprocess, "run", side_effect=fake_run):
            result = pyreverse.execute({
                "source_path": str(self.source), "output_directory": str(self.output),
                "format": "dot", **options,
            }, logger=self.logger)
        manifest = json.loads((self.output / "job_manifest.json").read_text(encoding="utf-8"))
        return commands[0], result, manifest

    def test_default_is_quick(self):
        command, result, manifest = self.run_analysis()
        self.assertEqual(result["mode"], "quick")
        self.assertEqual(manifest["mode"], "quick")
        self.assertIn(str(self.source / "src" / "app.py"), command)
        self.assertNotIn("--all-associated", command)
        self.assertEqual(manifest["source_roots"], [str(self.source / "src")])

    def test_full_includes_installed_masterlib(self):
        legacy = self.source / "src" / "legacy"
        legacy.mkdir()
        (legacy / "thing.py").write_text("class Thing: pass\n", encoding="utf-8")
        command, result, manifest = self.run_analysis(mode="full")
        library = Path(pyreverse.__file__).resolve().parents[3]
        self.assertEqual(result["mode"], "full")
        self.assertEqual(manifest["source_roots"], [str(self.source / "src"), str(library)])
        self.assertIn("app.py", self.staged_files)
        self.assertIn("legacy/thing.py", self.staged_files)
        self.assertIn("legacy/__init__.py", self.staged_files)
        for package in pyreverse.MASTERLIB_PACKAGES:
            self.assertIn(f"{package}/__init__.py", self.staged_files)
            self.assertTrue(any(Path(target).name == package for target in command))
        self.assertFalse((legacy / "__init__.py").exists())
        self.assertEqual(list(self.output.glob(".pyreverse-input-*")), [])
        self.assertIn("--all-associated", command)
        self.assertIn("--all-ancestors", command)
        self.assertIn("ALL", command)

    def test_invalid_mode_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "mode"):
            self.run_analysis(mode="unknown")

    def test_ambiguous_package_is_rejected(self):
        (self.source / "src" / "masterbus.py").write_text("", encoding="utf-8")
        self.output.mkdir()
        with self.assertRaisesRegex(ValueError, "ambigus"):
            with pyreverse._full_scope(self.source / "src", self.output):
                pass


if __name__ == "__main__":
    unittest.main()
