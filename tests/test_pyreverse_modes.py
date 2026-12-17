"""Tests des modes de cartographie statique de Pyreverse."""

import json
import logging
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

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
            if "-Tsvg" in command:
                Path(command[command.index("-o") + 1]).write_text("<svg/>", encoding="utf-8")
                return subprocess.CompletedProcess(command, 0, "", "")
            analysis_root = Path(command[command.index("--source-roots") + 1])
            self.staged_files = {
                str(path.relative_to(analysis_root))
                for path in analysis_root.rglob("*.py")
            }
            (self.output / "classes_app.dot").write_text("digraph {}", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0, "", "")

        with patch.object(pyreverse.shutil, "which", return_value="/usr/bin/dot"), \
                patch.object(pyreverse.subprocess, "run", side_effect=fake_run):
            result = pyreverse.execute({
                "source_path": str(self.source), "output_directory": str(self.output),
                "format": "dot", **options,
            }, logger=self.logger)
        manifest = json.loads((self.output / "job_manifest.json").read_text(encoding="utf-8"))
        self.commands = commands
        return commands[0], result, manifest

    def test_default_is_quick(self):
        command, result, manifest = self.run_analysis()
        self.assertEqual(result["mode"], "quick")
        self.assertEqual(manifest["mode"], "quick")
        self.assertIn(str(self.source / "src" / "app.py"), command)
        self.assertNotIn("--all-associated", command)
        self.assertEqual(manifest["source_roots"], [str(self.source / "src")])
        self.assertEqual(result["formats"], ["dot"])
        self.assertEqual(len(self.commands), 1)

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
        self.assertEqual(command[command.index("--output") + 1], "dot")
        self.assertEqual(result["formats"], ["dot", "svg"])
        self.assertEqual(manifest["formats"], ["dot", "svg"])
        self.assertEqual({a["format"] for a in result["artifacts"]}, {"dot", "svg"})
        self.assertEqual(len(self.commands), 2)

    def test_full_also_produces_both_when_svg_requested(self):
        command, result, _ = self.run_analysis(mode="full", format="svg")
        self.assertEqual(command[command.index("--output") + 1], "dot")
        self.assertEqual(result["format"], "svg")
        self.assertEqual({a["format"] for a in result["artifacts"]}, {"dot", "svg"})

    def test_full_requires_graphviz_even_when_dot_requested(self):
        with patch.object(pyreverse.shutil, "which", return_value=None):
            with self.assertRaisesRegex(FileNotFoundError, "Graphviz"):
                pyreverse.execute({
                    "source_path": str(self.source), "output_directory": str(self.output),
                    "format": "dot", "mode": "full",
                }, logger=self.logger)

    def test_render_failure_is_reported(self):
        dot_file = self.root / "example.dot"
        dot_file.write_text("digraph { A -> B }", encoding="utf-8")
        with patch.object(pyreverse.subprocess, "run", return_value=
                          subprocess.CompletedProcess([], 1, "", "invalid graph")):
            with self.assertRaisesRegex(RuntimeError, "invalid graph"):
                pyreverse._render_svg_files([dot_file], "/usr/bin/dot",
                                           time.monotonic() + 10, logger=self.logger)

    @unittest.skipUnless(shutil.which("dot"), "Graphviz absent")
    def test_graphviz_renders_the_same_dot(self):
        dot_file = self.root / "example.dot"
        original = "digraph { Alpha -> Beta }"
        dot_file.write_text(original, encoding="utf-8")
        svg_file, = pyreverse._render_svg_files(
            [dot_file], shutil.which("dot"), time.monotonic() + 10, logger=self.logger,
        )
        self.assertEqual(dot_file.read_text(encoding="utf-8"), original)
        svg = ElementTree.parse(svg_file)
        titles = {element.text for element in svg.iter("{http://www.w3.org/2000/svg}title")}
        self.assertTrue({"Alpha", "Beta", "Alpha->Beta"} <= titles)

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
