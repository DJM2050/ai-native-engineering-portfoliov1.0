# v2.14.0 — Identity-Bound Release Approval & Portfolio Visual System

- Project 40 now requires upstream-verified approval identity claims with a policy-pinned issuer and audience.
- Binds the approval subject and approval ID to the independent approver, release ID, candidate SHA-256, source commit and target.
- Adds fail-closed negative tests for untrusted issuers, audiences, mismatched subjects and approval binding.
- Documents the trust boundary: Project 40 validates normalized claims but does not verify raw OIDC/JWT signatures or contact an identity provider.
- Clarifies that a protected deployment controller must independently re-verify the original approval and provenance evidence.
- Adds four responsive, self-contained SVG diagrams for the portfolio overview, specialist project map, SDLC control flow and supply-chain trust chain.
- Rebuilds the dashboard with responsive cards, consistent spacing, accessible labels, bounded image scaling and mobile-safe layout.
- Project 40 standalone CI passed **44/44 tests** with the synthetic ALLOW and BLOCK examples validated.
- Root CI passed **165/165 tests** at **97% coverage** in [latest full CI run 50569330257](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50569330257), including successful SLSA provenance generation and verification.
- Portfolio remains **40 project packages** and **41 runnable demos**.

# v2.13.0 — Least-Privilege CI & Isolated Provenance Attestation

- Split root CI into an unprivileged QA/build job and a dependent, main-branch-only provenance job.
- Removed workflow-wide OIDC and attestation permissions; only the attestation job receives `id-token: write` and `attestations: write`.
- Set checkout `persist-credentials: false` in both jobs to prevent the repository token from remaining in the local Git configuration.
- Transferred the release wheel between jobs as a named artifact; the privileged job signs and verifies that exact wheel.
- Kept pull-request and ordinary QA execution outside the attestation-capable job.
- Verified the complete two-job flow, including SLSA generation and Project 39 provenance policy verification, in [CI run 50558766492](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50558766492).
- Existing portfolio scope remains **40 projects** and **41 runnable demos**.

# v2.12.0 — Release Admission & Deployment Authorization Gate

- Added Project 40: deterministic, fail-closed release admission policy engine.
- Composes candidate artifact SHA-256, source commit, verified SLSA provenance, SBOM validation/dependency policy, vulnerability scan threshold, tests, independent review and acceptance evidence.
- Requires traceable human approval from an approver different from the requesting agent.
- Requires allowed deployment target, rollback plan, runbook and approved change window.
- Emits machine-readable ALLOW/BLOCK decision, per-control results and blockers.
- Explicitly never deploys, merges, publishes or executes candidate code; the approval record is intended for a separately protected deployment controller.
- Added standalone package, CLI, examples, architecture, threat model, evaluation, runbook, evidence record and CI.
- Added **33 Project 40 tests** covering authorization, denial paths, malformed evidence and CLI behavior.
- Root QA now executes Project 40 tests and validates both ALLOW and BLOCK examples.
- Expanded portfolio to **40 projects** and **41 runnable demos**.

# v2.11.0 — Reusable SLSA Provenance Policy Gate

- Added a reusable Project 39 provenance-policy module and `ai-native-sbom verify-provenance` CLI command.
- The policy consumes JSON emitted by a successful `gh attestation verify` invocation; cryptographic DSSE/Sigstore verification remains delegated to GitHub CLI.
- Validates the certificate issuer, repository, main-branch ref, exact workflow URI/name, source commit/workflow digests, GitHub-hosted runner and push trigger.
- Validates SLSA v1 predicate type, actual wheel filename/SHA-256 subject digest and verified Rekor transparency-log timestamp.
- Replaced the inline workflow verification script with the reusable Project 39 policy gate.
- Added 21 provenance-policy test cases and a CLI test; Project 39 now has **47 standalone tests**.
- Root QA now executes Project 38 and Project 39 standalone test suites and retains their test summaries in the evidence artifact.
- Latest verified root run passed 165 root tests, 11 Project 38 tests and 47 Project 39 tests; 45/45 downloaded package artifacts verified; both pip-audit scans returned zero findings; SLSA provenance policy passed.
- Scope boundary: the policy module does not perform cryptographic signature verification, prove source-code safety, or authorize deployment.

# v2.10.0 — GitHub SLSA Build Provenance

- Added GitHub Artifact Attestations to the main-branch release-wheel workflow using `actions/attest@v4`.
- Generated SLSA v1 build provenance for the built Python wheel using GitHub OIDC and Sigstore-backed signing.
- Added a blocking `gh attestation verify` step scoped to this repository, the exact `.github/workflows/ci.yml` signer workflow, `refs/heads/main`, GitHub's Actions OIDC issuer and GitHub-hosted runners.
- Verified the attestation certificate, SLSA predicate type and subject SHA-256 digest against the actual built wheel; the transparency-log timestamp was present in the verified result.
- Persisted the GitHub provenance verification JSON in the `qa-evidence` artifact and included the result in the generated QA report.
- Attestation generation is limited to pushes to `main`; pull-request CI still runs dependency, artifact-hash and vulnerability checks without creating release provenance.
- This establishes build provenance and workflow identity for the wheel. It does not prove the source is vulnerability-free, replace code review, or authorize deployment.

# v2.9.0 — Downloaded Artifact Integrity Verification

- Extended Project 39 with a strict verifier for downloaded Python wheels and source distributions.
- The verifier requires SHA-256 hashes for every lockfile package, streams artifact bytes through SHA-256, and rejects any downloaded distribution whose digest is absent from the lockfile.
- Root CI now downloads the hash-locked distribution set with pip's hash enforcement and independently verifies the resulting files against the lockfile.
- CI verified **45 of 45 downloaded distribution artifacts**, with zero unmatched files; the verification report is retained in the QA evidence artifact.
- Consolidated Project 39's standalone suite to **26 unique tests**, including successful verification, tampered artifact rejection and missing-hash rejection.
- Retained dual blocking pip-audit gates for the resolved lockfile and installed build environment; latest verified reports contain zero findings.
- Scope boundary: hash verification establishes digest membership only. It does not inspect package metadata, attest to built/deployed application artifacts, or establish complete build provenance.

# v2.8.0 — Resolved SBOMs & Enforced Supply-Chain Security

- Extended Project 39 with a strict pip-compile-style resolved-lockfile parser.
- Preserved exact package versions, optional environment markers and SHA-256 distribution hashes in CycloneDX 1.5 component records.
- Added lockfile CLI generation and fail-closed handling for unsupported directives, non-exact pins, malformed hashes and unsupported hash algorithms.
- Added installed Python environment inventory with explicit unknown dependency ancestry and package license metadata only when supplied by distribution metadata.
- Updated root CI to resolve selected project extras with pip-compile, publish the lockfile and both SBOMs, and run pip-audit as a blocking PyPI Advisory Database gate.
- Remediated four cryptography advisories by raising the dependency floor to cryptography 50.0.0; CI resolved 50.0.2 and the verified advisory report contains zero findings.
- Added security remediation record and supply-chain evidence to the QA report/dashboard.
- Project 39 standalone suite expanded to 19 tests; root portfolio remains 39 projects and 40 runnable demos.
- Scope boundary: the supported lockfile parser does not infer complete parent-child dependency edges; zero findings apply to the scanned CI environment at scan time, not every deployed artifact.

# v2.7.0 — SBOM Generator & Dependency Policy Gate

- Added Project 39: CycloneDX 1.5 SBOM generation from Python project metadata and requirements inputs.
- Added package-name normalization, dependency constraint capture, duplicate conflict detection and deterministic SBOM identity.
- Added exact-version pinning and package deny-list policy checks with explicit unpinned dependency findings.
- Added SBOM structure validation and canonical SHA-256 digest output.
- Integrated SBOM policy validation and SBOM digest into the Project 35–39 demonstration chain; Project 38 signs the SBOM digest as a material.
- Added standalone package, CLI, tests, threat model, evaluation, runbook and CI.
- Expanded the repository to 39 project packages and 40 runnable demos.
- Scope boundary: declared dependency inventory only; no transitive resolution, vulnerability database, license compliance determination or package execution.

# v2.6.0 — Signed Evidence Bundle & Release Attestation

- Added Project 38: Ed25519-signed evidence bundles and release attestations.
- Bound candidate SHA-256 digests to test results, policy checks, materials, signer identity and timestamp.
- Added explicit trusted-public-key verification; an embedded key alone is not a trust anchor.
- Added fail-closed handling for unknown signers, altered evidence, modified subject artifacts and failed test/policy results.
- Added synthetic demo with ephemeral signing key and no private-key persistence.
- Integrated Project 38 into the root CLI and automated demo evidence.
- Expanded the repository to 38 project packages and 39 runnable demos.
- Production key custody, rotation, revocation, trusted timestamping and release/deployment integration remain out of scope.

# v2.5.0 — Agent Workspace Guard & Change Staging

- Added Project 37: Agent Workspace Guard & Change Staging.
- Added allowlisted workspace prefixes/extensions, traversal and absolute-path rejection, secret filename/extension blocks, symlink rejection and file/resource budgets.
- Added SHA-256 staged-file manifests, post-stage tamper detection and test-evidence requirements for code changes.
- Added disposable temporary workspace lifecycle and standalone package/CLI/tests/threat model/evaluation/runbook/CI.
- Integrated Project 37 into the root demo and QA evidence matrix.
- Expanded the repository to 37 project packages and 38 runnable demos.
- Explicit boundary: the workspace layer stages and validates text files only; it is not an OS sandbox and does not execute generated code, merge or deploy.

# v2.4.0 — Repository Intelligence & Change Impact

- Added Project 36: Repository Intelligence & Change Impact Analyzer.
- Added read-only Python AST scanning, repository-local import graph construction, transitive reverse-dependency traversal and inferred affected-test mapping.
- Added uncovered impacted module, unknown path and parse-error reporting.
- Added path traversal protection and exclusions for common generated/cache directories.
- Added standalone package, CLI, tests, threat model, evaluation plan, runbook and independent CI.
- Integrated the repository intelligence demo and tests into the root QA gate.
- Expanded the portfolio to 36 project packages and added release-aware validation for independent project package versions.
- The analyzer does not execute source code, modify repositories or claim runtime test coverage.

# v2.3.0 — AI-Native Engineering Specialization

- Repositioned this repository as an active specialist track for AI-native software engineering and autonomous SDLC.
- Added Project 35: AI-Native SDLC Control System with typed test/review/verification gates, fail-closed promotion, artifact SHA-256 fingerprinting and explicit human release approval.
- Added standalone package, CLI, project validator, tests, threat model, evaluation plan, runbook and independent CI for Project 35.
- Integrated the Project 35 demo and tests into the root package.
- Updated project-layout and release-consistency validation for 35 project packages and independent project release versions.
- Clarified boundaries with the broader BARI Technologies AI/ML and Agentic Engineering Portfolio.
- No automatic repository mutation, merge, package publication or deployment capability is included in the new SDLC core.

