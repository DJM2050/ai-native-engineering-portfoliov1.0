# AI-Native Engineering Roadmap

## Focus
Build an independently evolving portfolio for AI-native software engineering and autonomous delivery, while BARI Technologies remains the broad AI/ML and agentic systems portfolio.

## Phases
1. **Delivery control plane:** change contracts, task decomposition, typed gates, approval semantics and immutable artifact fingerprints. Project 35 establishes the deterministic reference core.
2. **Repository intelligence:** Project 36 delivers Python AST import graphs, transitive dependency impact and inferred affected-test mapping. ADR retrieval, ownership-aware planning and multi-language indexing remain future extensions.
3. **Isolated implementation workers:** Project 37 establishes bounded candidate-file staging, path/secret/symlink policy, resource limits and integrity checks. Actual untrusted-code execution still requires a separately hardened OS/container sandbox and scoped credentials.
4. **Verification fabric:** unit/integration/security/performance tests, mutation testing, independent reviewers and acceptance traceability.
5. **Release governance:** Project 38 implements signed evidence bundles, artifact digests and Ed25519 verification against an explicit trusted-key registry.\n6. **Software supply-chain evidence:** Project 39 generates CycloneDX 1.5 SBOMs, validates dependency references, enforces exact pins and emits a digest included in Project 38 signed materials. Full lockfile resolution, authoritative license metadata, CVE intelligence, SBOM signing provenance, trusted timestamps, key rotation/revocation, protected-branch identity and rollback remain future work. No automatic deployment until separately authorized and validated.

## Quality gates
- Every capability has deterministic tests and an explicit threat model.
- Human approval is not inferred from agent output.
- No repository write or execution privileges are included in the core orchestration library.
- Report measured evidence, not aspirational capability or unverified production claims.
