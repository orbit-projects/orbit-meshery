# ADR 0001: Read-only Meshery registry client scope

- Status: accepted for the initial alpha
- Date: 2026-12-22

## Context

Meshery includes a server, provider identities, adapters, a capability registry, models, designs,
and deployment operations. A repository named `orbit-meshery` must not imply that it implements all
of those surfaces or is itself a Meshery adapter. Orbit has no provider-neutral design/deployment
capability contract for this package to implement today.

## Decision

Version 0.1 is an independent async Python client for three canonical, read-only registry routes:
list models, retrieve model matches, and list model components. It uses bounded explicit pagination,
optional token authentication, sanitized errors, and raw JSON mappings. It has no Orbit Core
dependency and no automatic retries.

## Consequences

- The first release has a small API surface and cannot accidentally deploy or delete infrastructure.
- Meshery's provider-owned schema remains authoritative; this client does not fork it into fixed
  Orbit types.
- Future write, design, GraphQL, event, or adapter-process features require separate design and
  authorization review before implementation.
- Meshery version support must be based on live compatibility evidence, not only mocked HTTP data.
