# Kite Module Registry

This repository is the official module registry for Kite.

It contains versioned manifests for third-party Kite modules (reusable collections of resources, schemas, and outputs), consumed by:

- `kite module search`
- `kite module add`
- `import "@author/module-name/path/to/file.kite"`

## Links

- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)

## Layout

- `index.json` — registry manifest: list of modules with `author`, `name`, `description`, and `latest`.
- `modules/<author>/<name>/meta.json` — optional module-level metadata for discovery.
- `modules/<author>/<name>/versions/<git-sha>.json` — one file per version (`<git-sha>.json`) with:
  - `url` (archive URL)
  - `sha256` (archive checksum)
  - `root` (optional path inside archive to use as module root)

## Versioning model

- Versions are git commit hashes (40 hex) or extended 64-hex digests.
- `latest` in `index.json` points to the default version for a module.
- Artifacts are archive files (`.tar.gz`, `.tgz`, `.zip`), and `sha256` is the checksum of the archive file.
- `root` is optional; when set, consumers extract only files under that subdirectory.

## Adding a module

See [docs/ADDING-MODULES.md](docs/ADDING-MODULES.md).

Quick validation:

```bash
python3 scripts/validate_registry.py
python3 -m unittest discover -s tests -v
pre-commit run -a
```
