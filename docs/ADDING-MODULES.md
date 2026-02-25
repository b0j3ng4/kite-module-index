# Adding a module to the registry

This guide walks through publishing a new module (or new version) so users can install and import it with:

- `kite module add <author/name>[@version]`
- `import "@author/name/path/to/file.kite"`

## Version file shape

Each version file lives at:

`modules/<author>/<name>/versions/<digest>.json`

Where:

- `<digest>` is 40 or 64 lowercase hex characters
- JSON payload is:

```json
{
  "url": "https://example.com/module-release.tar.gz",
  "sha256": "<64-char lowercase hex checksum of archive>",
  "root": "optional/subdir/inside/archive"
}
```

Notes:

- `url` must point to `.tar.gz`, `.tgz`, or `.zip`.
- `sha256` is the checksum of the archive file.
- `root` is optional. If provided, it must be a safe relative path (no absolute path, no `..` traversal).

## Index entry shape

`index.json` contains:

```json
{
  "schema_version": 1,
  "modules": [
    {
      "author": "acme",
      "name": "platform-alerts",
      "description": "Shared alert resources",
      "latest": "78b4dc0f49bf1de2fd2d5d5e716ca1468f46a22d"
    }
  ]
}
```

`latest` must point to an existing version file.

## Quick start

Use the helper script:

```bash
python3 scripts/add_module.py \
  --author acme \
  --name platform-alerts \
  --digest 78b4dc0f49bf1de2fd2d5d5e716ca1468f46a22d \
  --url https://example.com/platform-alerts-v1.tar.gz \
  --sha256 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef \
  --root modules/platform-alerts
```

Validate before opening a PR:

```bash
python3 scripts/validate_registry.py
python3 -m unittest discover -s tests -v
pre-commit run -a
```
