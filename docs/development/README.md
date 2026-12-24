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

## Release readiness

Orbit Meshery is an unpublished `0.1.0` alpha package. CI builds wheel and source artifacts but does
not install them or publish them. Deterministic fake-transport tests do not establish compatibility
with a Meshery release or identity-provider configuration.

Before a release:

- Align the package version and dated changelog entry. Review Python 3.11–3.14 support, HTTPX
  dependency bounds, Apache-2.0 metadata, and files included in both distributions.
- Require the hosted Python 3.11–3.14 matrix on the release commit, including fake-transport tests,
  dependency audit, lint/format checks, strict typing, and wheel/source builds.
- Install the wheel and source distribution in clean environments. Inspect package contents,
  typing metadata, license, and dependency declarations; verify the runtime install does not add
  development tools or require Meshery credentials.
- Review bounded page sizes and responses, token/cookie handling, TLS verification, disabled
  redirects, finite timeouts, no-retry behavior, sanitized errors, and caller ownership of injected
  HTTPX clients. Keep returned registry mappings documented as untrusted provider data.
- Before claiming compatibility with a Meshery version or provider identity, run the documented
  disposable-server checks and record the server version, provider, and authentication settings.
  Keep these checks opt-in and use read-only identities and synthetic data.
- Protect any future publishing workflow, verify package ownership and release permissions, and use
  provenance and short-lived credentials where supported.

Until artifact installation and publishing controls are verified, do not publish from a local
checkout or imply that mock transports prove compatibility with every Meshery deployment.
