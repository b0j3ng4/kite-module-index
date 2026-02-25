#!/usr/bin/env python3
"""
Validate the Kite module registry: JSON syntax and schema invariants.
Used by pre-commit and CI.
"""

from __future__ import annotations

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


def is_safe_root_path(root: str) -> bool:
    if root == "":
        return True
    if root.startswith("/") or root.startswith("\\"):
        return False
    normalized = PurePosixPath(root)
    if normalized.is_absolute():
        return False
    return ".." not in normalized.parts


def validate_index() -> list[str]:
    errors: list[str] = []
    if not INDEX_PATH.exists():
        errors.append(f"{INDEX_PATH} does not exist")
        return errors
    try:
        data = json.loads(INDEX_PATH.read_text())
    except json.JSONDecodeError as e:
        errors.append(f"{INDEX_PATH}: invalid JSON: {e}")
        return errors

    if not isinstance(data.get("schema_version"), int):
        errors.append(f"{INDEX_PATH}: schema_version must be an integer")
    if not isinstance(data.get("modules"), list):
        errors.append(f"{INDEX_PATH}: modules must be a list")
        return errors

    seen: set[tuple[str, str]] = set()
    modules = data.get("modules") or []
    for i, m in enumerate(modules):
        if not isinstance(m, dict):
            errors.append(f"{INDEX_PATH}: modules[{i}] must be an object")
            continue
        author = m.get("author")
        name = m.get("name")
        latest = m.get("latest")
        if not author or not isinstance(author, str):
            errors.append(f"{INDEX_PATH}: modules[{i}] missing or invalid author")
        if not name or not isinstance(name, str):
            errors.append(f"{INDEX_PATH}: modules[{i}] missing or invalid name")
        if not latest or not isinstance(latest, str):
            errors.append(f"{INDEX_PATH}: modules[{i}] missing or invalid latest")
        elif not DIGEST_RE.match(latest):
            errors.append(f"{INDEX_PATH}: modules[{i}].latest must be 40 or 64 lowercase hex chars")

        key = (author, name) if author and name else None
        if key and key in seen:
            errors.append(f"{INDEX_PATH}: duplicate module {author}/{name}")
        if key:
            seen.add(key)

        if author and name and latest and DIGEST_RE.match(latest):
            version_path = MODULES_DIR / author / name / "versions" / f"{latest}.json"
            if not version_path.exists():
                errors.append(f"{INDEX_PATH}: modules[{i}] references non-existent {version_path}")

    return errors


def validate_meta(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        errors.append(f"{path}: invalid JSON: {e}")
        return errors

    if not isinstance(data, dict):
        errors.append(f"{path}: must be a JSON object")
        return errors
    if not data.get("name") or not isinstance(data["name"], str):
        errors.append(f"{path}: missing or invalid name")
    if "description" in data and not isinstance(data["description"], str):
        errors.append(f"{path}: description must be a string")
    return errors


def validate_version(path: Path) -> list[str]:
    errors: list[str] = []
    digest = path.stem
    if not DIGEST_RE.match(digest):
        errors.append(f"{path}: filename must be 40 or 64 lowercase hex chars, got {digest!r}")

    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        errors.append(f"{path}: invalid JSON: {e}")
        return errors

    if not isinstance(data, dict):
        errors.append(f"{path}: must be a JSON object")
        return errors

    url = data.get("url")
    sha256 = data.get("sha256")
    root = data.get("root")

    if not url or not isinstance(url, str):
        errors.append(f"{path}: url is required")
    elif not url.endswith(ARCHIVE_URL_SUFFIXES):
        errors.append(f"{path}: url must point to an archive (end with .tar.gz, .tgz, or .zip)")

    if not sha256 or not isinstance(sha256, str):
        errors.append(f"{path}: sha256 is required")
    elif not SHA256_RE.match(sha256):
        errors.append(f"{path}: sha256 must be 64 lowercase hex chars")

    if root is not None:
        if not isinstance(root, str):
            errors.append(f"{path}: root must be a string when provided")
        elif not is_safe_root_path(root.strip()):
            errors.append(f"{path}: root must be a safe relative path")

    return errors


def main() -> int:
    all_errors: list[str] = []
    all_errors.extend(validate_index())

    if MODULES_DIR.exists():
        for meta_path in MODULES_DIR.rglob("meta.json"):
            all_errors.extend(validate_meta(meta_path))
        for version_path in MODULES_DIR.rglob("versions/*.json"):
            all_errors.extend(validate_version(version_path))

    if all_errors:
        for e in all_errors:
            err(e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
