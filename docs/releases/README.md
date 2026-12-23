# orbit-meshery releases

The project is alpha. A release is made only by an authorized maintainer after reviewed changes and
the following evidence is available:

1. Unit tests, Ruff lint and formatting, strict mypy, and wheel/source builds pass on supported
   Python versions in hosted CI.
2. The version, changelog, README, and API compatibility notes agree.
3. Authentication, response bounds, dependency, and data-handling behavior receive review.
4. Any live Meshery checks record server version, identity provider, token mechanism, and tested
   permissions.
5. Built artifacts and their integrity/provenance evidence are available from the release workflow.

No hosted workflow, package publication, artifact signature, or provenance is implied by local
checks. Stable status requires documented compatibility and release evidence.
