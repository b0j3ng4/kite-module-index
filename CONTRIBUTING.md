# Contributing

Thank you for your interest in contributing to the Kite Module Registry.

## How to contribute

1. Read [docs/ADDING-MODULES.md](docs/ADDING-MODULES.md).
2. Use the helper script:

   ```bash
   python3 scripts/add_module.py --help
   ```

3. Validate locally:
   - `python3 scripts/validate_registry.py`
   - `python3 -m unittest discover -s tests -v`
   - `pre-commit run -a`

## Commit messages

This project uses Conventional Commits:

```text
<type>(<scope>): <description>
```

Examples:

- `feat(registry): add b0j3ng4/platform-alerts`
- `fix(validation): reject unsafe root path`
- `docs: update adding-modules guide`

## Pull request process

1. Fork the repository and create a branch.
2. Make changes and ensure validation/tests pass.
3. Open a PR with a clear description.
