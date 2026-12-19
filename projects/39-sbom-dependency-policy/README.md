# Project 39 — SBOM Generator & Dependency Policy Gate

Generates CycloneDX 1.5 software bills of materials from declared dependencies, strict resolved requirements locks, and installed Python environments.

## Modes

| Mode | Input | What it establishes | What it does not establish |
|---|---|---|---|
| `generate` | requirements file | Declared dependency constraints | Resolution or installed package state |
| `lockfile` | pip-compile-style requirements lock | Exact versions and optional SHA-256 package hashes | Parent-child dependency edges or proof that downloaded artifacts match hashes |
| `environment` | Active Python interpreter | Installed distribution names, versions and published license metadata | Reproducible resolution or dependency ancestry |

## Resolved lockfile

The strict lockfile parser accepts exact `name==version` pins and optional `--hash=sha256:` entries. It preserves hashes and environment markers in CycloneDX components. It rejects unpinned dependencies, unsupported directives, non-SHA-256 hashes and malformed digests.

A flat requirements lock does not reliably encode dependency ancestry. Project 39 therefore marks lockfile and environment dependency relationships as **not asserted** rather than inventing a graph. Hashes are recorded as supplied; they are not verified against downloaded wheel or source artifacts.

```bash
ai-native-sbom lockfile --lockfile requirements.lock --name sample-service --version 1.0.0 --output dist/lockfile-sbom.json
ai-native-sbom check --sbom dist/lockfile-sbom.json
```

## Other workflows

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
- Root CI runs pip-audit against the installed build environment and publishes the CycloneDX vulnerability report alongside the environment SBOM.

License values are copied from installed distribution metadata when present; they are declarations, not verified SPDX conclusions or legal compliance determinations. Vulnerability results are point-in-time advisory-feed findings and must be evaluated against the exact artifact and deployment environment.

## Production boundaries

This is a tested reference implementation. It does not yet verify downloaded package hashes, resolve lockfiles itself, infer dependency ancestry, provide full CycloneDX schema validation, or establish artifact-level provenance. Production use should additionally scan immutable build artifacts/container images, enforce vulnerability severity and exception policy, ingest authoritative license data, and bind signed provenance to protected CI identities and deployment approvals.
