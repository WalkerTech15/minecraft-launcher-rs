from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from check_repository import check_repository


class RepositoryPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "Cargo.toml").write_text(
            '[package]\nname = "example"\nversion = "0.1.0"\n', encoding="utf-8"
        )
        (self.root / "Cargo.lock").write_text(
            '[[package]]\nname = "example"\nversion = "0.1.0"\n', encoding="utf-8"
        )

    def test_valid_files(self):
        self.assertEqual(check_repository(self.root), [])

    def test_missing_manifest(self):
        (self.root / "Cargo.toml").unlink()
        self.assertIn("Cargo.toml is missing", check_repository(self.root))

    def test_missing_lockfile(self):
        (self.root / "Cargo.lock").unlink()
        self.assertIn("Cargo.lock is missing", check_repository(self.root))

    def test_malformed_manifest(self):
        (self.root / "Cargo.toml").write_text("[", encoding="utf-8")
        self.assertTrue(check_repository(self.root))

    def test_mismatched_version(self):
        (self.root / "Cargo.lock").write_text(
            '[[package]]\nname = "example"\nversion = "0.2.0"\n', encoding="utf-8"
        )
        self.assertIn(
            "Cargo.lock does not contain the root package version",
            check_repository(self.root),
        )


if __name__ == "__main__":
    unittest.main()
