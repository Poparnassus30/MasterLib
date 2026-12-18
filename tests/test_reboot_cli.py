"""Vérifie les commandes de cycle de vie sans remplacer de composants."""
import subprocess
import sys
import tempfile
import unittest

from masterboot.cli import _build_parser


class RebootCliTests(unittest.TestCase):
    def test_reboot_options(self):
        parser = _build_parser()
        args = parser.parse_args(["reboot"])
        self.assertFalse(args.upgrade)
        args = parser.parse_args(["reboot", "projet", "--upgrade"])
        self.assertEqual(args.project_name, "projet")
        self.assertTrue(args.upgrade)

    def test_unimplemented_maintenance_commands(self):
        with tempfile.TemporaryDirectory() as root:
            for command in ("update", "upgrade"):
                with self.subTest(command=command):
                    result = subprocess.run(
                        [sys.executable, "-m", "masterboot.cli", command, "--project-root", root],
                        capture_output=True, text=True, timeout=15, check=False,
                    )
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn("non implémenté", result.stdout)


if __name__ == "__main__":
    unittest.main()
