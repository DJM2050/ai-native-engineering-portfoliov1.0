# Evidence

- Source: `src/ai_native_sbom/sbom.py`, `src/ai_native_sbom/provenance.py`, `src/ai_native_sbom/cli.py`
- Tests: `tests/test_sbom.py`, `tests/test_provenance.py`, `tests/test_cli.py`
- CLI: `generate`, `lockfile`, `environment`, `verify-artifacts`, `verify-provenance`, `check`
- Standalone CI: [Project 39 run 50534825867](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50534825867), 47/47 tests passing.
- Root CI: [v2.11.0 run 50534826756](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50534826756), 165 root tests, 11 Project 38 tests and 47 Project 39 tests passing.
- Resolved lockfile SBOM: 45 components and 1,101 SHA-256 hashes.
- Downloaded distribution files: 45/45 verified against lockfile hashes; zero unmatched.
- Lockfile audit: 0 findings across 44 packages; environment audit: 0 findings across 71 installed components.
- Resolved cryptography version: 50.0.2.
- GitHub SLSA v1 provenance policy: PASS for the built 2.11.0 wheel. The policy verified the GitHub OIDC issuer, repository, main ref, signer workflow, source commit, hosted runner, SLSA predicate, wheel digest and Rekor timestamp after successful GitHub CLI signature verification.
- GitHub Artifact Attestation: [83991790](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/attestations/83991790).

Maturity: tested reference prototype with CI lockfile, artifact-integrity, vulnerability and build-provenance evidence. The policy module consumes verified GitHub CLI output and does not itself implement Sigstore/DSSE cryptographic verification. Parent-child dependency ancestry, authoritative license compliance, trusted reusable-builder isolation and deployment admission remain outside this implementation.
