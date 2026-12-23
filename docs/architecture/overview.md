# orbit-meshery architecture

## Responsibility

`orbit-meshery` is an async Python client for read operations against Meshery Server's capabilities
registry. It is a client of Meshery; it is not a Meshery adapter, model package, provider, server,
or deployment engine. It has no Orbit Core dependency because Orbit does not yet have a reviewed
provider-neutral Meshery/design contract.

```text
application
    │ explicit read call
    ▼
orbit-meshery ─── HTTPS + optional Meshery token ─── Meshery Server
```

Meshery serves REST and GraphQL APIs. This package uses REST endpoints below `/api/registry`; it
does not start Meshery's adapter processes or invoke Kubernetes directly. Meshery's [API overview
and architecture](https://docs.meshery.io/extensibility/api/) describe the server and extension
boundaries.

## Supported API operations

| Meshery route | Local method | Effect |
| --- | --- | --- |
| `GET /api/registry/models` | `list_models()` | Return one bounded page |
| `GET /api/registry/models/{model}` | `get_model()` | Retrieve matching model entries |
| `GET /api/registry/models/{model}/components` | `list_model_components()` | Return one bounded component page |

These are the canonical registry routes in the generated [Meshery REST API
reference](https://docs.meshery.io/reference/rest-apis/). Deprecated `/api/meshmodels` aliases are
not used. Page size is explicit and capped at 500; the client does not request `pageSize=all`.

## Provider-owned schemas

Meshery's registry models, components, relationships, and designs are schema-driven provider data.
The initial client returns decoded JSON mappings. This keeps the HTTP integration useful while
avoiding stale Orbit dataclasses that pretend to be the canonical Meshery schema. Callers should
validate fields they depend on and tolerate provider-added fields.

Meshery's model and design concepts are distinct: models package component/relationship definitions;
designs describe desired systems. Version 0.1 reads model registry entries and components only. It
does not fetch or deploy designs.

## Authentication

Public registry reads can be available without credentials on some servers. If configured with a
token, the client sends Meshery's `token` header and token cookie along with the selected provider
cookie. The token is hidden from configuration representations. Meshery deployments differ in
identity provider and authorization policy; verify the selected provider's behavior against the
target server. The client does not perform login or token exchange.

## Transport, bounds, and lifecycle

The client owns an HTTPX async client if it creates one. Injected clients remain caller-owned. It
disables redirects, uses a finite timeout, caps each response at the configured size, and never
retries automatically. Provider body text, request data, and token values are not included in errors.

## Package layout

- `src/orbit_meshery/config.py`: immutable connection settings, token handling, and bounds.
- `src/orbit_meshery/client.py`: explicit paginated registry reads and client lifecycle.
- `src/orbit_meshery/errors.py`: sanitized auth, not-found, and base errors.
- `tests/`: deterministic HTTP transport tests; no Meshery account is required.

## Explicit exclusions

The package does not register models, edit/delete registry records, mutate designs, deploy or
undeploy infrastructure, invoke Meshery GraphQL, consume event streams, implement Meshery's model
schemas, host a Meshery adapter, or manage the Meshery Server. A later feature needs its own API,
authorization, safety, compatibility, and lifecycle review.
