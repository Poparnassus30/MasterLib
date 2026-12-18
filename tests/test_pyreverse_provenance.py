"""Tests réels de provenance, sans substitution de Git ou de Pyreverse."""

import json
import logging
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from mastermodule.manifest import ModuleManifest
from mastermodule.runtime import _load_executor
from mastermodule.module.module_pyreverse import main, provenance


class PyreverseProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / "app"
        (self.repo / "src").mkdir(parents=True)
        self.module = self.repo / "src" / "example.py"
        self.module.write_text("class Example:\n    pass\n", encoding="utf-8")

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.repo), *args], check=True,
            text=True, capture_output=True,
        ).stdout.strip()

    def execute_loaded_module(self, payload):
        module_root = Path(main.__file__).resolve().parent
        manifest = ModuleManifest.load(module_root / "manifest.json")
        execute = _load_executor(module_root, manifest)
        return execute(payload, logger=logging.getLogger(__name__))

    def fingerprint(self):
        return provenance.source_fingerprint(self.repo / "src", None, main.EXCLUDED_SOURCE_DIRS)

    def test_fingerprint_tracks_content_and_ignores_cache(self):
        before = self.fingerprint()
        cache = self.repo / "src" / "__pycache__"
        cache.mkdir()
        (cache / "ignored.py").write_text("ignored = True", encoding="utf-8")
        self.assertEqual(before, self.fingerprint())
        self.module.write_text("class Changed: pass\n", encoding="utf-8")
        self.assertNotEqual(before["sha256"], self.fingerprint()["sha256"])

    @unittest.skipUnless(shutil.which("git"), "Git absent")
    def test_git_state_clean_modified_untracked(self):
        self.git("init", "-q")
        self.git("add", "src/example.py")
        self.git("-c", "user.name=Provenance test", "-c", "user.email=test@example.invalid",
                 "commit", "-q", "--no-gpg-sign", "-m", "Initial source")
        root = self.repo / "src"
        clean = provenance.git_provenance(root)
        self.assertEqual(clean["commit"], self.git("rev-parse", "HEAD"))
        self.assertFalse(clean["dirty"])
        self.assertFalse(clean["untracked"])
        self.module.write_text("class Changed: pass\n", encoding="utf-8")
        (root / "new.py").write_text("class New: pass\n", encoding="utf-8")
        changed = provenance.git_provenance(root)
        self.assertTrue(changed["dirty"])
        self.assertTrue(changed["untracked"])
        self.assertNotEqual(self.fingerprint()["sha256"], "")

    def test_non_git_source_is_reported(self):
        state = provenance.git_provenance(self.repo / "src")
        self.assertFalse(state["available"])
        self.assertIsNone(state["commit"])

    @unittest.skipUnless(shutil.which("dot"), "Graphviz absent")
    def test_real_quick_job(self):
        output = self.base / "quick"
        result = self.execute_loaded_module({
            "source_path": str(self.repo), "output_directory": str(output),
            "mode": "quick", "format": "svg",
        })
        manifest = json.loads((output / "job_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["schema_version"], 2)
        self.assertFalse(manifest["provenance"]["sources_changed_during_analysis"])
        self.assertEqual(manifest["provenance"]["sources"][0]["fingerprint"], self.fingerprint())
        self.assertTrue(manifest["provenance"]["tools"]["pylint"])
        self.assertTrue(manifest["provenance"]["tools"]["graphviz"])
        self.assertTrue(result["artifacts"])
        self.assertTrue(all(Path(item["path"]).is_file() for item in result["artifacts"]))

    @unittest.skipUnless(os.environ.get("MASTERLIB_TEST_PYREVERSE_FULL") == "1"
                         and shutil.which("dot"), "Essai full réel à activer explicitement")
    def test_real_full_job(self):
        output = self.base / "full"
        result = self.execute_loaded_module({
            "source_path": str(self.repo), "output_directory": str(output),
            "mode": "full", "format": "svg",
        })
        manifest = json.loads((output / "job_manifest.json").read_text(encoding="utf-8"))
        provenance_data = manifest["provenance"]
        self.assertEqual([s["role"] for s in provenance_data["sources"]], ["application", "masterlib"])
        self.assertEqual(provenance_data["masterlib_packages"], list(main.MASTERLIB_PACKAGES))
        self.assertFalse(provenance_data["sources_changed_during_analysis"])
        self.assertGreater(provenance_data["analysis_fingerprint"]["python_files"], 1)
        self.assertEqual({a["format"] for a in result["artifacts"]}, {"dot", "svg"})
        self.assertTrue(all(Path(item["path"]).is_file() for item in result["artifacts"]))


if __name__ == "__main__":
    unittest.main()
