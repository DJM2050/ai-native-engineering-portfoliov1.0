# Evaluation

Automated tests cover:
- PEP 508-like dependency normalization, exact and floating constraints, environment markers and nested requirement rejection.
- Deterministic CycloneDX 1.5 serial numbers/digests, dependency reference validation and conflicting declarations.
- Installed environment inventory, duplicate installed versions, declared license metadata and intentionally unasserted dependency ancestry.
- Strict pip-compile-style lockfile parsing, exact version pins, SHA-256 hash retention, marker preservation and rejection of malformed/unsupported hashes or directives.
- CLI generation/check round trips for declared requirements and resolved lockfiles.
- Exact-pin and deny-list policy failures.

Acceptance: valid CycloneDX 1.5 structure; stable digest for identical inputs; unknown dependency references rejected; malformed hashes and unsupported lockfile syntax rejected; exact-pin and deny-list failures are explicit and fail closed. Root CI must pass both lockfile and installed-environment pip-audit gates. Project 39 standalone CI: 19/19 tests pass.
