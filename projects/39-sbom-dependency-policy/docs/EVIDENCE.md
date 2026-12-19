# Evidence

- Source: `src/ai_native_sbom/sbom.py`, `src/ai_native_sbom/cli.py`
- Tests: `tests/test_sbom.py`, `tests/test_cli.py`
- CLI: `ai-native-sbom generate`, `ai-native-sbom lockfile`, `ai-native-sbom environment`, `ai-native-sbom check`
- Standalone CI: [Project 39 run 50529667335](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50529667335), 19/19 tests passing.
- Root CI: [run 50530574323](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50530574323).
- Resolved lockfile SBOM: 45 components and 1,101 SHA-256 hashes.
- Lockfile audit: 0 findings across 44 packages; environment audit: 0 findings across 71 installed components.
- Resolved cryptography version: 50.0.2.

Maturity: tested reference prototype with CI lockfile and environment evidence. Parent-child dependency ancestry, artifact hash verification, authoritative license compliance and deployment-image scanning remain outside this implementation.
