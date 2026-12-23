# orbit-meshery development

## Requirements and setup

The package supports Python 3.11–3.14 and uses HTTPX for async HTTP. Standard tests do not need a
Meshery Server or identity-provider credentials.

```bash
python -m pip install -e '.[dev]'
```

## Local checks

```bash
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m pip install --upgrade 'setuptools>=84.1.0'
pip-audit --skip-editable --progress-spinner off
python -m build
```

Use an injected HTTPX client or mock transport so tests remain deterministic and cannot call a live
Meshery endpoint.

## Design and change rules

- Keep Meshery REST details in this repository. Do not add Meshery response types to Orbit Core or
  invent a provider-neutral design contract here.
- Add regression coverage for paths/query limits, token header and cookie behavior, response
  decoding, malformed and oversized responses, auth failures, lifecycle, cancellation, and no
  automatic retry behavior.
- Keep v0.1 read-only. Any write operation needs an ADR, least-privilege authorization analysis,
  explicit API method, idempotency/uncertain-outcome documentation, and negative tests.
- Never include tokens, cookies, model payloads, raw provider errors, or response bodies in logs and
  public exceptions.
- Preserve unknown provider fields by returning mappings. Validate only the fields the package
  itself uses.
- Update the README, architecture, operations, security, and release notes for public behavior or
  configuration changes.

## Live compatibility checks

Use disposable Meshery Server installations to confirm the tested release, endpoint behavior,
pagination, provider-cookie/token handling, authorization failures, TLS, and reverse proxy setup.
Record which provider and auth configuration were used. Public API docs and fake transports do not
prove compatibility with every identity provider or Meshery version.
