"""Unit tests for scripts/add_module.py."""

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import add_module as am


class TestAddModule(unittest.TestCase):
    """Tests for add_module module."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        am.REPO_ROOT = self.root
        am.INDEX_PATH = self.root / "index.json"
        am.MODULES_DIR = self.root / "modules"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_validate_digest_40_hex(self) -> None:
        self.assertTrue(am.validate_digest("a" * 40))

    def test_validate_digest_64_hex(self) -> None:
        self.assertTrue(am.validate_digest("a" * 64))

    def test_validate_digest_rejects_uppercase(self) -> None:
        self.assertFalse(am.validate_digest("A" * 40))

    def test_validate_sha256(self) -> None:
        self.assertTrue(am.validate_sha256("f" * 64))
        self.assertFalse(am.validate_sha256("f" * 63))

    def test_validate_url(self) -> None:
        self.assertTrue(am.validate_url("https://example.com/module.zip"))
        self.assertTrue(am.validate_url("https://example.com/module.tgz"))
        self.assertFalse(am.validate_url("https://example.com/module.bin"))

    def test_validate_root(self) -> None:
        self.assertTrue(am.validate_root(""))
        self.assertTrue(am.validate_root("release/module"))
        self.assertFalse(am.validate_root("../escape"))
        self.assertFalse(am.validate_root("/abs/path"))


if __name__ == "__main__":
    unittest.main()
