# orbit-meshery operations

This client reads the Meshery capabilities registry. It does not own a Meshery Server, registry
database, identity provider, adapter, Kubernetes cluster, or infrastructure design.

## Identity and permissions

Some Meshery installations permit public registry reads; others require a valid user or service
token. Follow the target deployment's approved login mechanism and use the least-privilege identity
that can read the registry. Do not use an administrator identity for application reads.

When `MesheryConfig.token` is set, the client sends a `token` header and a `token` cookie, with a
`provider` cookie selected by the `provider` setting. Meshery's [REST API
documentation](https://docs.meshery.io/reference/rest-apis/) describes the current token convention.
Identity providers may require additional setup; this client does not perform login, refresh, or
token exchange.

## Connection setup

Set `base_url` to the Meshery Server origin, for example `https://meshery.example.internal`.
`verify_tls=True` is the default. Keep certificate verification enabled and configure the runtime's
trusted CA bundle when Meshery uses an internal certificate authority.

Load tokens from a secret manager or deployment secret facility. Do not put tokens or cookie values
in source, command-line arguments, URLs, sample configuration, or logs. Rotate credentials using
the provider's supported process.

| Setting | Default | Bound or meaning |
| --- | --- | --- |
| `base_url` | required | Absolute HTTP(S) Meshery Server origin |
| `token` | `None` | Optional token, hidden from `repr()` |
| `provider` | `Meshery` | Provider cookie used with a token |
| `timeout` | 10 seconds | 0.05–120 seconds per request |
| `verify_tls` | `True` | TLS certificate verification for the owned HTTP client |
| `max_response_bytes` | 2 MiB | 1 KiB–16 MiB, enforced while streaming |

When injecting an HTTPX client, the caller retains ownership of its TLS transport settings. The
per-request timeout and configured auth headers/cookies are still applied by `MesheryClient`.

## Pagination and resource bounds

`list_models` and `list_model_components` accept zero-indexed `page` and a `page_size` from 1 to
500. The client never requests an unbounded `all` result. Follow pagination explicitly, stop when
the response indicates there are no more pages, and set application-level limits if a caller is
aggregating a large registry.

The request timeout defaults to 10 seconds and is bounded to 0.05–120 seconds. Response bodies
default to 2 MiB and may be configured between 1 KiB and 16 MiB. Meshery models may include large
schemas; keep `trim=True` unless the caller specifically needs embedded definitions.

## Error interpretation

- 401 and 403 become `MesheryAuthenticationError`; a 403 may mean missing permission or hidden data.
- 404 becomes `MesheryNotFoundError`.
- Other HTTP failures, timeouts, malformed JSON, and response-size breaches become `MesheryError`.
- Exceptions omit provider response text and request data. Log safe exception class and operation
  metadata only; do not log full registry payloads by default.

The client does not retry. A caller may choose to retry an idempotent GET after checking deployment
policy and rate limits, but this package leaves retry scheduling and backoff to the application.

## Deployment validation

Before rollout, validate the Meshery release, API endpoint prefix, selected provider's token/cookie
requirements, read permissions, TLS roots, proxy behavior, page limits, and shutdown behavior in a
representative non-production environment. Fake transport checks do not verify server identity,
authorization, or deployment network policy.
