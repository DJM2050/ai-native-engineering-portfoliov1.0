# Project 39 — SBOM Generator & Dependency Policy Gate

Generates deterministic CycloneDX 1.5 software bills of materials from declared Python dependencies and inventories installed Python environments. It validates dependency references and evaluates exact-version pinning and denied-package policies.

## Capabilities

- **Declared dependency mode:** reads PEP 621 dependencies, optional dependency groups or a requirements file. It records declarations; it does not resolve them.
- **Installed environment mode:** inventories distributions visible to the active Python interpreter, records exact installed versions and preserves license metadata only when the installed distribution publishes it.
- **Honest relationship model:** installed-environment mode does not claim that every installed package is a direct dependency or invent transitive dependency edges.
- **Policy and integrity:** validates internal CycloneDX dependency references, checks version pinning and denied package names, and calculates a canonical SHA-256 digest.
- **Project 38 integration:** the SBOM digest can be included as a material in the signed evidence envelope.

## Resolved lockfile mode\n\nThe parser accepts a strict pip-compile-style lockfile containing exact `name==version` pins and optional `--hash=sha256:` values. It preserves package hashes and environment markers in CycloneDX components. It deliberately does not infer parent/child dependency edges from comments or package ordering; the lockfile SBOM labels those relationships as not asserted. Unsupported directives, non-exact pins, non-SHA-256 hashes and malformed digests fail closed.\n\nGenerate and validate:\n\n```bash\nai-native-sbom lockfile --lockfile requirements.lock --name sample-service --version 1.0.0 --output dist/lockfile-sbom.json\nai-native-sbom check --sbom dist/lockfile-sbom.json\n```\n\n## Resolved lockfile mode

The parser accepts a strict pip-compile-style lockfile containing exact `name==version` pins and optional `--hash=sha256:` values. It preserves package hashes and environment markers in CycloneDX components. It deliberately does not infer parent/child dependency edges from comments or package ordering; the lockfile SBOM labels those relationships as not asserted. Unsupported directives, non-exact pins, non-SHA-256 hashes and malformed digests fail closed.

Generate and validate:

```bash
ai-native-sbom lockfile --lockfile requirements.lock --name sample-service --version 1.0.0 --output dist/lockfile-sbom.json
ai-native-sbom check --sbom dist/lockfile-sbom.json
```

## Quick start

```bash
pip install -e ".[test]"
make qa
python -m ai_native_sbom demo
```

Generate from declared requirements:

```bash
ai-native-sbom generate --requirements requirements.txt --name sample-service --version 1.0.0 --output dist/sbom.json
ai-native-sbom check --sbom dist/sbom.json
```

Inventory the active Python environment:

```bash
ai-native-sbom environment --name build-runner --version 2026.12 --output dist/environment-sbom.json
ai-native-sbom check --sbom dist/environment-sbom.json
```

The environment inventory is a snapshot of installed distributions in the interpreter executing the command. It is not a reproducible lockfile and does not prove package download hashes, dependency ancestry, or the contents of a separately deployed artifact. License values are copied from package metadata as declarations, not verified SPDX conclusions. Missing metadata remains unknown.

## Boundaries and production requirements

This reference implementation does not resolve lockfiles, download package artifacts, verify wheel hashes, query OSV or another vulnerability intelligence source, establish license compliance, or provide full CycloneDX schema validation. Root CI also runs pip-audit against the installed build environment using the PyPI Advisory Database and publishes its CycloneDX vulnerability report. This first integration is advisory-only (continue-on-error), so scanner/API outages or findings do not masquerade as a passing release gate; operators must inspect the report. Production adoption should add a lockfile-specific parser, immutable artifact digests, enforced vulnerability policy and SLA-based exceptions, authoritative license feeds, signed provenance, trusted key custody and protected CI identity controls.

Maturity: tested reference prototype; environment inventory is useful for build-runner visibility, not a substitute for a lockfile or artifact-level attestation.
