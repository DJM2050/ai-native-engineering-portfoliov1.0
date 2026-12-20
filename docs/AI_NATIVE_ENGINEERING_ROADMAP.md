# AI-Native Engineering Roadmap

## Focus
Build an independently evolving portfolio for AI-native software engineering and autonomous delivery, while BARI Technologies remains the broad AI/ML and agentic systems portfolio.

## Phases

7. **Identity-bound release admission:** Project 40 validates trusted issuer/audience claims and binds approval subject and approval ID to release ID, artifact digest, source commit and target. Cryptographic token verification remains the responsibility of the trusted identity adapter; protected deployment-controller enforcement remains an integration boundary.
1. **Delivery control plane:** change contracts, task decomposition, typed gates, approval semantics and immutable artifact fingerprints. Project 35 establishes the deterministic reference core.
2. **Repository intelligence:** Project 36 delivers Python AST import graphs, transitive dependency impact and inferred affected-test mapping. ADR retrieval, ownership-aware planning and multi-language indexing remain future extensions.
3. **Isolated implementation workers:** Project 37 establishes bounded candidate-file staging, path/secret/symlink policy, resource limits and integrity checks. Actual untrusted-code execution still requires a separately hardened OS/container sandbox and scoped credentials.
4. **Verification fabric:** unit/integration/security/performance tests, mutation testing, independent reviewers and acceptance traceability.
5. **Release governance:** Project 38 implements signed evidence bundles, artifact digests and Ed25519 verification against an explicit trusted-key registry.
6. **Software supply-chain evidence:** Project 39 generates CycloneDX 1.5 SBOMs from declarations, strict pip-compile-style resolved lockfiles (exact pins and optional SHA-256 hashes), and installed Python environments. Root CI resolves selected project extras into a hash-locked pip-compile file, downloads the locked distributions, verifies every downloaded wheel/source archive against the lockfile SHA-256 set, validates both lockfile and installed-environment SBOMs, and blocks on pip-audit findings from the PyPI Advisory Database for both inputs. Supported lockfile parsing does not yet derive complete parent-child dependency edges. Native uv/Poetry lock parsers, authoritative license compliance, exact deployed-container scanning, trusted reusable builders, protected-branch enforcement, keyless attestation verification in deployment admission and rollback remain future work. Main-branch wheel provenance is now generated and verified with GitHub Artifact Attestations. Project 39's reusable policy gate validates the exact main ref, GitHub Actions OIDC issuer, hosted runner, signer workflow, source commit, wheel digest and Rekor timestamp after GitHub CLI signature verification; it does not authorize deployment. No automatic deployment until separately authorized and validated.

7. **Release admission:** Project 40 composes Project 35 quality/acceptance gates, Project 38 signed evidence, Project 39 SBOM/vulnerability/SLSA provenance, independent human approval and operational readiness into a fail-closed ALLOW/BLOCK decision. It does not deploy; a separately protected deployment controller must enforce the authorization record.

## Quality gates
- Every capability has deterministic tests and an explicit threat model.
- Human approval is not inferred from agent output.
- No repository write or execution privileges are included in the core orchestration library.
- Report measured evidence, not aspirational capability or unverified production claims.
