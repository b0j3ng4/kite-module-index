"""Unit tests for scripts/validate_registry.py."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import validate_registry as vr


class TestValidateRegistry(unittest.TestCase):
    """Tests for validate_registry module."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        vr.REPO_ROOT = self.root
        vr.INDEX_PATH = self.root / "index.json"
        vr.MODULES_DIR = self.root / "modules"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_index_missing(self) -> None:
        errors = vr.validate_index()
        self.assertTrue(any("does not exist" in e for e in errors))

    def test_index_invalid_json(self) -> None:
        (self.root / "index.json").write_text("{ invalid }")
        errors = vr.validate_index()
        self.assertTrue(any("invalid JSON" in e for e in errors))

    def test_index_modules_not_list(self) -> None:
        (self.root / "index.json").write_text('{"schema_version": 1, "modules": {}}')
        errors = vr.validate_index()
        self.assertTrue(any("modules must be a list" in e for e in errors))

    def test_index_duplicate_module(self) -> None:
        m1 = {"author": "acme", "name": "x", "latest": "a" * 40}
        m2 = {"author": "acme", "name": "x", "latest": "b" * 40}
        (self.root / "index.json").write_text(json.dumps({"schema_version": 1, "modules": [m1, m2]}))
        errors = vr.validate_index()
        self.assertTrue(any("duplicate module" in e for e in errors))

    def test_index_references_missing_version_file(self) -> None:
        m = {"author": "acme", "name": "x", "latest": "a" * 40}
        (self.root / "index.json").write_text(json.dumps({"schema_version": 1, "modules": [m]}))
        errors = vr.validate_index()
        self.assertTrue(any("non-existent" in e for e in errors))

    def test_index_valid_with_version_file(self) -> None:
        digest = "a" * 40
        m = {"author": "acme", "name": "x", "latest": digest}
        (self.root / "index.json").write_text(json.dumps({"schema_version": 1, "modules": [m]}))
        version_dir = self.root / "modules" / "acme" / "x" / "versions"
        version_dir.mkdir(parents=True)
        (version_dir / f"{digest}.json").write_text(
            json.dumps({"url": "https://example.com/x.tar.gz", "sha256": "0" * 64})
        )
        errors = vr.validate_index()
        self.assertEqual(errors, [])

    def test_version_bad_filename(self) -> None:
        path = self.root / "badname.json"
        path.write_text("{}")
        errors = vr.validate_version(path)
        self.assertTrue(any("filename" in e for e in errors))

    def test_version_bad_sha256(self) -> None:
        path = self.root / ("a" * 40 + ".json")
        path.write_text(json.dumps({"url": "https://example.com/x.tar.gz", "sha256": "not-hex"}))
        errors = vr.validate_version(path)
        self.assertTrue(any("sha256" in e for e in errors))

    def test_version_url_must_be_archive(self) -> None:
        path = self.root / ("a" * 40 + ".json")
        path.write_text(json.dumps({"url": "https://example.com/x.bin", "sha256": "0" * 64}))
        errors = vr.validate_version(path)
        self.assertTrue(any("archive" in e for e in errors))

    def test_version_root_path_must_be_safe(self) -> None:
        path = self.root / ("a" * 40 + ".json")
        path.write_text(
            json.dumps(
                {"url": "https://example.com/x.tar.gz", "sha256": "0" * 64, "root": "../escape"}
            )
        )
        errors = vr.validate_version(path)
        self.assertTrue(any("safe relative path" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
