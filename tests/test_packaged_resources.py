"""Vérifie les ressources de démarrage et le catalogue réellement disponibles."""

from pathlib import Path
import tempfile
import unittest

import mastermodule
from masterboot.controller import BootPaths, _ensure_workspace, _run_prepare_workspace_sh
from mastermodule.catalog import ModuleCatalog


class PackagedResourcesTests(unittest.TestCase):
    def test_pyreverse_catalog_is_available(self):
        module_root = Path(mastermodule.__file__).resolve().parent / "module"
        modules = ModuleCatalog(module_root).discover()
        self.assertIn("pyreverse", modules)
        manifest, directory = modules["pyreverse"]
        self.assertTrue((directory / manifest.entrypoint).is_file())

    def test_context_catalog_is_available(self):
        manifest, directory = ModuleCatalog.installed().discover()["context"]
        self.assertTrue(manifest.job_available)
        self.assertEqual(manifest.default_command, "context.build")
        self.assertTrue((directory / manifest.entrypoint).is_file())

    def test_workspace_script_runs(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary) / "project"
            paths = BootPaths(project)
            _ensure_workspace(paths)
            self.assertEqual(_run_prepare_workspace_sh(project, paths), 0)
            self.assertIn("[OK] prepare done", paths.boot_log.read_text(encoding="utf-8"))
            self.assertTrue(paths.scan.is_dir())


if __name__ == "__main__":
    unittest.main()
