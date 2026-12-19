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

Download and verify resolved distribution artifacts:

```bash
pip download --require-hashes --no-deps -r requirements.lock --dest dist/packages
ai-native-sbom verify-artifacts --lockfile requirements.lock --artifacts-dir dist/packages --output dist/artifact-verification.json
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

Verify GitHub SLSA provenance after GitHub CLI verification:

```bash
gh attestation verify dist/sample.whl --repo OWNER/REPO --signer-workflow github.com/OWNER/REPO/.github/workflows/ci.yml --source-ref refs/heads/main --cert-oidc-issuer https://token.actions.githubusercontent.com --deny-self-hosted-runners --format json > dist/attestation-verified.json
ai-native-sbom verify-provenance --attestation-json dist/attestation-verified.json --artifact dist/sample.whl --policy configs/github-attestation-policy.json --source-commit GIT_COMMIT_SHA --output dist/provenance-policy.json
```

The provenance policy command consumes output from a successful GitHub CLI verification; it does not verify signatures itself. It validates certificate identity, source commit, SLSA predicate, wheel digest and verified Rekor timestamp. Review the JSON report and both vulnerability scans before release. None of these controls authorizes deployment or establishes license compliance.
