# Evaluation

Automated tests cover:
- PEP 508-like dependency normalization, exact/floating constraints, environment markers and nested requirement rejection.
- Deterministic CycloneDX 1.5 serial numbers/digests, dependency reference validation and conflicting declarations.
- Installed-environment inventory, duplicate installed versions, declared license metadata and intentionally unasserted dependency ancestry.
- Strict pip-compile-style lockfile parsing, exact pins, SHA-256 hash retention, marker preservation and malformed/unsupported hash/directive rejection.
- Downloaded wheel/source artifact digest verification, unlisted hash rejection and missing-hash rejection.
- CLI generation/check round trips for declared requirements and resolved lockfiles.
- GitHub SLSA provenance policy: certificate issuer, repository, source ref, workflow identity, workflow/source commit digests, hosted runner, push trigger, predicate type, artifact subject digest and verified Rekor timestamp.
- Fail-closed behavior for missing certificates, empty verification results, wrong signer claims, wrong source commit, tampered subject digest and absent transparency timestamps.
- CLI generation of a machine-readable provenance policy result.

Acceptance: valid CycloneDX 1.5 structure; stable digest for identical inputs; unknown dependency references rejected; malformed hashes and unsupported lockfile syntax rejected; downloaded distribution bytes must match lockfile hashes; provenance must be backed by successful GitHub CLI verification and match the exact policy. Project 39 standalone suite: 47 tests.
