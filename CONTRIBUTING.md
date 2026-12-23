# Contributing to orbit-meshery

Contributions are welcome. Before changing behavior, read the [package README](README.md),
[architecture](docs/architecture/overview.md), [operations](docs/operations/README.md), and
[security](docs/security/overview.md) guides. Keep Meshery-specific HTTP behavior inside this
package.

## Development

Follow the [development guide](docs/development/README.md). Baseline checks are:

```bash
python -m pip install -e '.[dev]'
pytest
ruff check src tests
ruff format --check src tests
mypy
pip-audit --skip-editable --progress-spinner off
python -m build
```

## Change requirements

- Include focused regression tests using an injected HTTPX client or fake transport.
- Keep provider response bodies, tokens, cookies, and raw exceptions out of logs and public errors.
- Preserve the read-only v0.1 scope. Write operations need an ADR, permission analysis, and
  explicit failure/idempotency behavior before implementation.
- Document changes to public methods, pagination limits, authentication, lifecycle, and provider
  compatibility.
- Preserve strict typing and Apache-2.0 source headers where required.
- Do not commit credentials, personal data, `.env` files, raw provider payloads, or generated
  artifacts.
- Record Meshery version and identity-provider configuration for live compatibility claims.

## Pull requests

Explain the user-visible change, API contract impact, security and operational effects, and
validation performed. List checks that could not run. Do not claim hosted CI, publication,
signature, provenance, or production readiness without evidence. Contributions are licensed under
Apache-2.0.
