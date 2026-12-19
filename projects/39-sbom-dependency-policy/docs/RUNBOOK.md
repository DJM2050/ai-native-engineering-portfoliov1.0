# Runbook

Install and test:

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_sbom demo
```

Generate an SBOM from declared requirements:

```bash
ai-native-sbom generate --requirements requirements.txt --name sample-app --version 1.0.0 --output dist/sbom.cdx.json
ai-native-sbom check --sbom dist/sbom.cdx.json
```

Generate from a resolved pip-compile-style lockfile:

```bash
ai-native-sbom lockfile --lockfile requirements.lock --name sample-app --version 1.0.0 --output dist/lockfile-sbom.cdx.json
ai-native-sbom check --sbom dist/lockfile-sbom.cdx.json
```

Inventory the active Python environment:

```bash
ai-native-sbom environment --name build-runner --version 2026.12 --output dist/environment-sbom.cdx.json
ai-native-sbom check --sbom dist/environment-sbom.cdx.json
```

Run the advisory scans used by root CI:

```bash
pip-audit -r requirements.lock --format cyclonedx-json --output dist/lockfile-audit.cdx.json
pip-audit --skip-editable --format cyclonedx-json --output dist/environment-audit.cdx.json
```

Review both audit reports and all policy violations before release. Include the SBOM digest as a material in the Project 38 signed attestation. A passing scan is point-in-time evidence, not a guarantee about separately deployed artifacts. This tool does not download packages, verify hashes against package bytes, infer dependency ancestry or determine license compliance.
