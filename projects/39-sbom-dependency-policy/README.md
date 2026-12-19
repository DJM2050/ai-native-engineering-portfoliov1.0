# Project 39 — SBOM Generator & Dependency Policy Gate

Generates CycloneDX 1.5 software bills of materials from declared dependencies, strict resolved requirements locks, and installed Python environments.

## Modes

| Mode | Input | What it establishes | What it does not establish |
|---|---|---|---|
| `generate` | requirements file | Declared dependency constraints | Resolution or installed package state |
| `lockfile` | pip-compile-style requirements lock | Exact versions and optional SHA-256 package hashes | Parent-child dependency edges; artifact bytes require the separate verification command |
| `environment` | Active Python interpreter | Installed distribution names, versions and published license metadata | Reproducible resolution or dependency ancestry |

## Resolved lockfile

The strict lockfile parser accepts exact `name==version` pins and optional `--hash=sha256:` entries. It preserves hashes and environment markers in CycloneDX components. It rejects unpinned dependencies, unsupported directives, non-SHA-256 hashes and malformed digests.

A flat requirements lock does not reliably encode dependency ancestry. Project 39 therefore marks lockfile and environment dependency relationships as **not asserted** rather than inventing a graph. Hashes are recorded as supplied. The separate `verify-artifacts` command checks downloaded wheel/source-distribution bytes against the lockfile hash set.

```bash
ai-native-sbom lockfile --lockfile requirements.lock --name sample-service --version 1.0.0 --output dist/lockfile-sbom.json
ai-native-sbom check --sbom dist/lockfile-sbom.json
```

Verify downloaded package artifacts after a hash-locked download:

```bash
pip download --require-hashes --no-deps -r requirements.lock --dest dist/packages
ai-native-sbom verify-artifacts --lockfile requirements.lock --artifacts-dir dist/packages --output dist/artifact-verification.json
```

The verifier requires SHA-256 hashes for every lock entry, rejects any downloaded distribution whose digest is not listed, and reports each matched package. It verifies digest membership only; it does not inspect wheel metadata or attest to separately deployed files. Root CI performs this check and publishes the verification report. On main-branch pushes, the root workflow also generates SLSA v1 provenance for the built portfolio wheel using GitHub Artifact Attestations. It first runs GitHub CLI verification with repository, exact signer workflow, main ref, GitHub Actions OIDC issuer and GitHub-hosted-runner constraints, then applies Project 39's reusable certificate/subject policy gate.

## GitHub SLSA provenance policy\n\nThe `verify-provenance` command consumes JSON emitted by a successful `gh attestation verify` invocation. It does not replace Sigstore/DSSE cryptographic verification; it checks the already-verified certificate claims, repository, source ref, signer workflow, workflow/source commit digests, runner environment, build trigger, SLSA predicate, actual wheel SHA-256 and Rekor transparency-log timestamp. The checked-in policy is `configs/github-attestation-policy.json`.\n\n```bash\ngh attestation verify dist/service.whl --repo OWNER/REPO --signer-workflow github.com/OWNER/REPO/.github/workflows/ci.yml --source-ref refs/heads/main --cert-oidc-issuer https://token.actions.githubusercontent.com --deny-self-hosted-runners --format json > dist/attestation-verified.json\nai-native-sbom verify-provenance --attestation-json dist/attestation-verified.json --artifact dist/service.whl --policy configs/github-attestation-policy.json --source-commit GIT_COMMIT_SHA --output dist/provenance-policy.json\n```\n\nThe policy gate is intentionally fail-closed. It does not authorize deployment or prove source-code safety; it validates build origin and signer identity after GitHub CLI signature verification.\n\n## Other workflows

Declared dependencies:

```bash
ai-native-sbom generate --requirements requirements.txt --name sample-service --version 1.0.0 --output dist/sbom.json
```

Installed environment snapshot:

```bash
ai-native-sbom environment --name build-runner --version 2026.12 --output dist/environment-sbom.json
```

Run tests:

```bash
pip install -e ".[test]"
make qa
```

## Policy and evidence

- Validates CycloneDX component references and SHA-256 hash syntax.
- Evaluates exact-version pinning and denied-package policies.
- Produces a canonical SHA-256 digest suitable for inclusion as a material in the Project 38 signed evidence envelope.
- Verifies downloaded wheel/source-distribution file hashes against the resolved lockfile.
- Root CI runs pip-audit against the installed build environment and publishes the CycloneDX vulnerability report alongside the environment SBOM.

License values are copied from installed distribution metadata when present; they are declarations, not verified SPDX conclusions or legal compliance determinations. Vulnerability results are point-in-time advisory-feed findings and must be evaluated against the exact artifact and deployment environment.

## Production boundaries

This is a tested reference implementation. It does not resolve lockfiles itself, infer dependency ancestry, provide full CycloneDX schema validation, inspect package metadata during artifact verification, or establish end-to-end build/deployment provenance. Production use should additionally scan immutable build artifacts/container images, enforce vulnerability severity and exception policy, ingest authoritative license data, and bind signed provenance to protected CI identities and deployment approvals.
