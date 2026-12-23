# orbit-meshery security

## Trust boundary

The client sends optional authentication material to Meshery Server and returns registry model and
component data to the caller. Registry entries can reveal infrastructure technologies, component
names, schemas, and deployment relationships. Apply the Meshery deployment's data classification
and access policy to those responses.

## Credentials and transport

Load tokens from a protected runtime source. `MesheryConfig` hides the token from its representation
and the HTTP client does not log request headers. Keep TLS verification enabled. Do not use a
publicly reachable Meshery endpoint over plaintext HTTP with a token.

The selected Meshery provider identity may affect cookie requirements and authorization. The
library does not validate that an identity is least privilege; operators must provision an
appropriate read-only identity.

## Request and response handling

The initial API is read-only. Explicit pagination, a page-size ceiling, finite timeout, response
body limit, disabled redirects, and no automatic retries bound client behavior and reduce the risk
of credential forwarding or accidental resource exhaustion. Errors do not include response bodies.

Treat model/component mappings as untrusted data. Validate fields before using them in templates,
shell commands, URLs, or deployment operations. The client does not interpret or execute CUE,
JSON Schema, YAML, model definitions, or designs.

Report suspected vulnerabilities using the private process in [SECURITY.md](../../SECURITY.md).
