"""Inventaire statique sans import, limites et périmètre de lecture."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from masterihm.web.model import build_model


def flatten(nodes):
    for node in nodes:
        yield node
        yield from flatten(node["children"])


@unittest.skipUnless(os.name == "posix", "Parcours local POSIX par descripteurs")
class ModelTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.library = self.root / "lib" / "src"
        self.library.mkdir(parents=True)
        (self.library.parent / "pyproject.toml").write_text("")
        self.app = self.root / "app"
        self.app.mkdir()

    def write(self, root, name, content=""):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def model(self):
        return build_model(self.app, self.library, "Application métier")

    def test_inventory_all_sources_and_nested_symbols_no_execution(self):
        self.write(self.library, "masternew/logic.py", """raise RuntimeError('NOT_EXECUTED')
class Component:
    if True:
        async def run(self):
            def local():
                pass
    class Child:
        def method(self):
            pass
""")
        self.write(self.library, "mastermodule/module/module_old/main.py", "def execute(): pass")
        self.write(self.library, "mastermodule/module/module_new/manifest.json", '{"secret":"NEVER_RETURN"}')
        self.write(self.library, "mastermodule/module/module_new/main.py", "def execute(): pass")
        self.write(self.library, "mastermodule/module/module_old/script.sh", "SECRET_SCRIPT")
        self.write(self.app, "main.py", "def launch(): pass")
        self.write(self.app, "src/cortex/logic.py", "class Cortex: pass")
        self.write(self.app, "src/view.js", "SECRET_JS")
        for path in ["data/cache.py", "config/api.py", "docs/demo.py", "tests/test.py",
                     ".hidden/hidden.py", "src/__pycache__/cached.py", "venv/dep.py"]:
            self.write(self.app, path, "def excluded(): pass")
        model = self.model()
        self.assertTrue(model["complete"], model["omissions"])
        self.assertEqual(model["app_name"], "Application métier")
        nodes = list(flatten(model["roots"]))
        by_name = {n["name"]: n for n in nodes}
        self.assertIn("masternew", by_name)
        self.assertEqual(by_name["module_old"]["kind"], "module")
        self.assertFalse(by_name["module_old"]["manifest"])
        self.assertTrue(by_name["module_new"]["manifest"])
        self.assertEqual(by_name["run"]["kind"], "method")
        self.assertEqual(by_name["local"]["kind"], "function")
        self.assertEqual(by_name["method"]["kind"], "method")
        self.assertIn("Cortex", by_name)
        self.assertIn("launch", by_name)
        self.assertIn("view.js", by_name)
        self.assertIn("script.sh", by_name)
        self.assertNotIn("excluded", by_name)
        encoded = json.dumps(model)
        for value in ("NEVER_RETURN", "NOT_EXECUTED", "SECRET_JS", "SECRET_SCRIPT", str(self.root)):
            self.assertNotIn(value, encoded)
        self.write(self.library, "mastermodule/module/module_later/main.py", "def execute(): pass")
        self.assertIn("module_later", {n["name"] for n in flatten(self.model()["roots"])})

    def test_links_fifo_invalid_source_and_limits(self):
        secret = self.write(self.root, "external/secret.py", "class SECRET_OUTSIDE: pass")
        (self.app / "link.py").symlink_to(secret)
        (self.app / "outside").symlink_to(secret.parent, target_is_directory=True)
        os.mkfifo(self.app / "fifo.py")
        self.write(self.app, "bad.py", "invalid Python !")
        self.write(self.app, "big.py", "# " + "x" * 1000)
        with patch("masterihm.web.model._MAX_FILE", 500):
            model = self.model()
        self.assertFalse(model["complete"])
        self.assertEqual(model["omissions"]["liens symboliques ignorés"], 2)
        self.assertEqual(model["omissions"]["symboles Python indisponibles"], 1)
        self.assertEqual(model["omissions"]["source Python trop volumineuse"], 1)
        names = {n["name"] for n in flatten(model["roots"])}
        self.assertNotIn("SECRET_OUTSIDE", names)
        self.assertNotIn("fifo.py", names)
        self.assertIn("bad.py", names)
        self.assertIn("big.py", names)
        with patch("masterihm.web.model._MAX_ENTRIES", 2):
            limited = self.model()
        self.assertFalse(limited["complete"])
        self.assertIn("limite globale", limited["omissions"])

    def test_installed_root_does_not_scan_unrelated_packages(self):
        installed = self.root / "site-packages"
        self.write(installed, "masterbus/client.py", "class Client: pass")
        self.write(installed, "thirdparty/private.py", "class THIRD_PARTY: pass")
        model = build_model(self.app, installed, "test")
        names = {n["name"] for n in flatten(model["roots"])}
        self.assertIn("Client", names)
        self.assertNotIn("THIRD_PARTY", names)
