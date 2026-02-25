#!/usr/bin/env python3
"""
Scaffold a new module or version in the Kite module registry.
Creates meta.json, version file, and updates index.json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = REPO_ROOT / "index.json"
MODULES_DIR = REPO_ROOT / "modules"

DIGEST_RE = re.compile(r"^[a-f0-9]{40}$|^[a-f0-9]{64}$")
SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
ARCHIVE_URL_SUFFIXES = (".tar.gz", ".tgz", ".zip")


def err(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)


def validate_digest(digest: str) -> bool:
    return bool(DIGEST_RE.match(digest))


def validate_sha256(value: str) -> bool:
    return bool(SHA256_RE.match(value))


def validate_url(url: str) -> bool:
    return url.endswith(ARCHIVE_URL_SUFFIXES)


def validate_root(root: str) -> bool:
    if root == "":
        return True
    if root.startswith("/") or root.startswith("\\"):
        return False
    p = PurePosixPath(root)
    if p.is_absolute():
        return False
    return ".." not in p.parts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Add or update a module in the Kite module registry.",
    )
    parser.add_argument("--author", required=True, help="Author namespace (for example: acme)")
    parser.add_argument("--name", required=True, help="Module name")
    parser.add_argument(
        "--digest", required=True, help="Version digest (40 or 64 lowercase hex chars)"
    )
    parser.add_argument("--description", default="", help="Short description for discovery")
    parser.add_argument("--url", required=True, help="Archive URL (.tar.gz, .tgz, or .zip)")
    parser.add_argument("--sha256", required=True, help="Archive checksum (64 lowercase hex chars)")
    parser.add_argument("--root", default="", help="Optional root directory inside archive")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    author = args.author.strip()
    name = args.name.strip()
    digest = args.digest.strip()
    description = args.description.strip()
    url = args.url.strip()
    sha256 = args.sha256.strip()
    root = args.root.strip()

    if not author or not name:
        err("author and name are required")
        return 1
    if not validate_digest(digest):
        err("digest must be 40 or 64 lowercase hex characters")
        return 1
    if not validate_sha256(sha256):
        err("sha256 must be 64 lowercase hex characters")
        return 1
    if not validate_url(url):
        err("url must point to an archive (.tar.gz, .tgz, or .zip)")
        return 1
    if root and not validate_root(root):
        err("root must be a safe relative path")
        return 1

    module_dir = MODULES_DIR / author / name
    versions_dir = module_dir / "versions"
    meta_path = module_dir / "meta.json"
    version_path = versions_dir / f"{digest}.json"

    versions_dir.mkdir(parents=True, exist_ok=True)

    if not meta_path.exists():
        meta_data = {
            "name": name,
            "description": description,
        }
        meta_path.write_text(json.dumps(meta_data, indent=2) + "\n")
        print(f"Created {meta_path}")

    version_data = {
        "url": url,
        "sha256": sha256,
    }
    if root:
        version_data["root"] = root
    version_path.write_text(json.dumps(version_data, indent=2) + "\n")
    print(f"Created {version_path}")

    if INDEX_PATH.exists():
        index_data = json.loads(INDEX_PATH.read_text())
    else:
        index_data = {"schema_version": 1, "modules": []}

    modules = index_data.get("modules", [])
    if not isinstance(modules, list):
        err("index.json: modules must be a list")
        return 1

    entry = next(
        (m for m in modules if m.get("author") == author and m.get("name") == name),
        None,
    )
    new_entry = {
        "author": author,
        "name": name,
        "description": description,
        "latest": digest,
    }
    if entry is None:
        modules.append(new_entry)
        print(f"Added index.json entry for {author}/{name}")
    else:
        entry.update(new_entry)
        print(f"Updated index.json entry for {author}/{name}")

    modules.sort(key=lambda m: (m.get("author", ""), m.get("name", "")))
    index_data["modules"] = modules
    index_data.setdefault("schema_version", 1)
    INDEX_PATH.write_text(json.dumps(index_data, indent=2) + "\n")
    print(f"Updated {INDEX_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
