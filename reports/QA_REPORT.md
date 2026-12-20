# QA & Demonstration Report

**Release:** v2.14.0

**Status:** PASS — [GitHub Actions run 50569060414](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50569060414)

**Portfolio projects:** 40

**Runnable demos exercised:** 41

**Automated tests:** 165/165 PASS

**Code coverage:** 97%

**Project 38 standalone tests:** 11/11 PASS

**Project 39 standalone tests:** 47/47 PASS

**Project 40 standalone tests:** 44/44 PASS

## Measured quality-harness result

The local profile-flow demonstration reduced datastore requests from **2 to 1 per operation**, a measured **50% reduction** while preserving the same user-visible output. This is a local controlled benchmark only; it is not presented as team-wide or production impact.

## Software supply-chain evidence

Resolved lockfile SBOM: 45 packages with 1,101 SHA-256 package hashes. Resolved cryptography: 50.0.2. pip-audit findings: 0 across 44 locked packages and 0 across 71 installed components. Lockfile SBOM digest: `15a8e0ca6016bd9596dfeac590e29eed9c7a9e25a0c30040e56c48c4b62f9309`. Downloaded artifacts verified: 45/45; unmatched: 0. GitHub SLSA build provenance: generated and verified in the dependent main-branch attestation job after QA succeeds; see the separate provenance-evidence artifact.

The lockfile SBOM records exact package versions and SHA-256 hashes. The supported parser does not infer parent-child dependency relationships. The vulnerability report is a point-in-time pip-audit result for the installed CI environment, not a guarantee about separately deployed artifacts.

## QA gates

- Python byte-code compilation: PASS
- Offline editable package installation (`--no-build-isolation`): PASS
- Unit/regression tests: 165/165 PASS
- Overall automated coverage: 97%
- Project 38 standalone tests: 11/11 PASS
- Project 39 standalone tests: 47/47 PASS
- Project 40 standalone tests: 44/44 PASS
- 40 portfolio projects / 41 runnable demos: PASS
- Public-safe/NDA release review: PASS
- Secret-hygiene scan: PASS
- YAML/deployment-manifest syntax validation: PASS
- Production model-gateway failover/error paths: PASS
- Qdrant/pgvector/Neo4j adapter contract tests: PASS
- Grounded vector + graph RAG orchestration: PASS
- AgentOps/OpenTelemetry tracing paths: PASS
- FastAPI health/readiness/RAG endpoint tests: PASS
- Unsafe tool-policy denial and workspace-escape tests: PASS
- High-risk action human-approval path: PASS
- Bounded retry/escalation behavior: PASS
- Tester, critic and independent verifier rejection paths: PASS
- Agent evaluation regression detection: PASS
- FinOps quality/latency/budget constraint handling: PASS

## Project 40 — Identity-bound release admission

Project 40 v1.1.0 validates the configured approval issuer and audience, stable human subject, approval reference and binding to the exact release ID, artifact digest, source commit and target. The trusted upstream adapter must verify the raw identity-provider token/signature. Project 40 validates normalized claims only; it does not authenticate the identity provider or deploy. The integrated demo correctly returns BLOCK while approval is absent.

## Environment note

A normal editable-install check initially attempted to contact the package index for build isolation and failed because this execution environment has no package-network access. Re-running the same package installation with `--no-build-isolation` succeeded using the locally installed build tooling. This is an environment/network constraint, not a source-code failure.

## Publication boundary

This v2.14.0 build is suitable for public portfolio review after repository-owner approval. The public release has been reviewed so enterprise examples use BARI Technologies and synthetic/reference data without carrying originating organization identifiers into the portfolio.

Public claims remain limited to measured local QA evidence; these BARI Technologies and generic AI/ML reference implementations are portfolio systems. External databases, GPU serving and Kubernetes runtime behavior still require environment-specific validation before a deployment is called production-ready.
