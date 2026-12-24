# Orbit Meshery

`orbit-meshery` is an async Python read client for the Meshery capabilities registry REST API. The
alpha release lists and retrieves registered models and lists a model's components. It does not
deploy designs or change a Meshery registry.

```bash
# Run from the Orbit workspace root after checking out this repository.
python -m pip install -e ./orbit-meshery
```

## Connect and list models

Meshery may be configured with different identity providers. Supply a token obtained through the
approved Meshery login flow when the server requires authentication; load it from a secret store.

```python
from orbit_meshery import MesheryClient, MesheryConfig

config = MesheryConfig(
    base_url="https://meshery.example.internal",
    token=load_secret("meshery-api-token"),
    provider="Meshery",
    timeout=10,
)

async with MesheryClient(config) as meshery:
    page = await meshery.list_models(page=0, page_size=50, trim=True)
    print(page)
```

The client supports `get_model(name, version=...)` and
`list_model_components(model, page=..., page_size=...)`. It returns JSON mappings from Meshery's
generated API schemas instead of claiming that those provider-owned objects are stable Orbit types.
Pagination is explicit and bounded; it never asks the server for every result in one response.

## Contract and limits

- The client uses Meshery's canonical `/api/registry` read endpoints. It does not use deprecated
  `/api/meshmodels` aliases.
- The v0.1 surface is read-only: model listing, model lookup, and component listing. No registry
  registration/deletion, design create/update/deploy, GraphQL, event stream, or adapter-process
  lifecycle is included.
- Authentication is optional for servers that permit public registry reads. For token-protected
  servers, the configured token is sent using Meshery's token header and cookie convention.
- Requests have finite timeouts and response-size limits. Redirects are disabled; errors omit
  response bodies, tokens, and request data. Automatic retries are not performed.
- The client owns and closes the HTTPX client it creates. An injected client remains caller-owned.
- This package has no Orbit Core dependency and does not claim to implement an Orbit design or
  deployment capability. A Core integration requires a separately reviewed provider-neutral
  contract.

## Documentation

Read the [architecture and API boundary](docs/architecture/overview.md), [operations and
authentication guide](docs/operations/README.md), [security guidance](docs/security/overview.md),
and [development guide](docs/development/README.md). The [docs index](docs/README.md) links to the
full project policies.

## Development

```bash
python -m pip install -e '.[dev]'
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m build
```

This project is alpha and supports Python 3.11 through 3.14. Fake HTTP transport tests do not
establish compatibility with a live Meshery Server or its configured identity provider. See the
[roadmap](ROADMAP.md) for release gates.

Licensed under Apache-2.0.
