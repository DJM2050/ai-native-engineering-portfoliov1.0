# AI-Native Engineering Portfolio


> **BARI Technologies** · *Technology That Moves Business Forward.*  
> This is BARI Technologies' specialist AI-native software engineering showcase. It complements, rather than duplicates, the canonical broad [BARI AI/ML & Agentic Engineering Portfolio](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0). Shared corporate identity and portfolio governance are maintained under the BARI Technologies master brand.

<p align="center">
  <img src="https://img.shields.io/badge/AI--Native%20Engineering-Active-0F766E?style=for-the-badge" alt="Active AI-native engineering portfolio" />
  <img src="https://img.shields.io/badge/Release-2.14.0-1D4ED8?style=for-the-badge" alt="Release 2.14.0" />
  <img src="https://img.shields.io/badge/Projects-40-334155?style=for-the-badge" alt="40 project packages" />
</p>

<p align="center"><img src="assets/diagrams/portfolio-overview.svg" alt="Portfolio overview: delivery control, agent governance, quality evidence and release trust" width="100%" /></p>

**An engineering portfolio focused on AI-native software delivery, autonomous development workflows, agent governance, quality engineering and verifiable release controls.**

This repository is evolving into a specialist engineering track for the software development lifecycle. Its six independently developed engineering projects now cover SDLC control (Project 35), repository intelligence (Project 36), bounded agent workspaces (Project 37), signed release evidence (Project 38), software supply-chain inventory and provenance policy (Project 39), and fail-closed release admission (Project 40). The earlier 34-project AI/ML catalogue is retained for continuity; those projects overlap substantially with the broader [BARI Technologies AI/ML & Agentic Engineering Portfolio](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0) and are not presented as 34 additional unique capabilities.


## Governed AI-native delivery architecture

<p align="center"><img src="assets/diagrams/ai-native-governed-sdlc-reference.svg" alt="Governed AI-native SDLC from requirements and bounded agent planning through staged changes, independent assurance, human approval and separate release authorization" width="100%"/></p>

The lifecycle treats agent output as an untrusted candidate. Independent verification, provenance and policy evidence precede human release approval; deployment remains a separate authorized operation.

## Featured engineering track

![Six-project specialist engineering map](assets/diagrams/project-specialization-map.svg)

<details open>
<summary><strong>Project 35 — AI-Native SDLC Control System</strong></summary>

A deterministic control layer for coordinating AI-assisted change delivery:

![AI-native SDLC control flow](assets/diagrams/sdlc-control-flow.svg)

- Fail-closed quality gates with typed evidence.
- Independent test, review and acceptance checks.
- SHA-256 candidate fingerprint.
- Explicit human approval, mandatory for high/critical risk.
- No generated-code execution, automatic merge or deployment.

[Explore Project 35](projects/35-ai-native-sdlc-control-system/) · [Architecture](docs/AI_NATIVE_ENGINEERING_ARCHITECTURE.md) · [Roadmap](docs/AI_NATIVE_ENGINEERING_ROADMAP.md)

</details>

## Project 36 — Repository Intelligence & Change Impact Analyzer

A read-only Python AST analyzer that builds local import graphs, follows transitive dependencies, maps affected tests and flags uncovered impacted modules. It is designed to provide deterministic repository context to Project 35's planning and verification adapters.

[Explore Project 36](projects/36-repository-intelligence-change-impact/) · [Architecture](projects/36-repository-intelligence-change-impact/docs/ARCHITECTURE.md)

## Project 37 — Agent Workspace Guard & Change Staging

A bounded staging layer for AI-generated changes. It enforces repository-relative paths, allowlisted folders and extensions, secret-name blocks, symlink checks, file and byte budgets, SHA-256 integrity manifests and test-evidence requirements. It does not execute code or provide an OS sandbox.

[Explore Project 37](projects/37-agent-workspace-guard/) · [Architecture](projects/37-agent-workspace-guard/docs/ARCHITECTURE.md)

## Project 38 — Signed Evidence Bundle & Release Attestation

Creates Ed25519-signed evidence envelopes binding a candidate SHA-256 digest to test results, policy checks, materials and a signer. Verification requires an independently trusted public-key registry; unknown signers and tampered artifacts/evidence fail closed. The demo uses an ephemeral key and does not persist it. Production key custody, revocation and trusted timestamping remain external controls.

[Explore Project 38](projects/38-signed-evidence-attestation/) · [Architecture](projects/38-signed-evidence-attestation/docs/ARCHITECTURE.md)

## Project 39 — SBOM Generator & Dependency Policy Gate

Generates CycloneDX 1.5 SBOMs from declared dependencies, strict pip-compile-style resolved lockfiles, and installed Python environments. Lockfile mode preserves exact package versions, SHA-256 artifact hashes and environment markers; a separate verifier checks downloaded distribution bytes against the lockfile. It does not invent parent-child dependency edges. Root CI also runs pip-audit as a blocking advisory gate. The reusable `verify-provenance` policy command validates the verified GitHub certificate, repository, main ref, signer workflow, source commit, OIDC issuer, hosted runner, SLSA predicate, wheel digest and Rekor timestamp after `gh attestation verify` succeeds. The SBOM digest can be included as a signed material in Project 38. License compliance is not inferred.

[Explore Project 39](projects/39-sbom-dependency-policy/) · [Architecture](projects/39-sbom-dependency-policy/docs/ARCHITECTURE.md)


## Project 40 — Release Admission & Deployment Authorization Gate

A deterministic, fail-closed decision engine that composes verified SLSA provenance, candidate artifact digest, SBOM validation, dependency policy, vulnerability results, tests, independent review, acceptance evidence, rollback readiness, runbook and change window. It requires upstream-verified human identity claims with a policy-pinned issuer and audience; the stable approver subject and approval ID must bind to the release ID, artifact SHA-256, source commit and target, and differ from the requester. It returns ALLOW or BLOCK with machine-readable checks and blockers; it never deploys, merges, publishes or executes candidate code.

[Explore Project 40](projects/40-release-admission-policy/) · [Architecture](projects/40-release-admission-policy/docs/ARCHITECTURE.md) · [Threat model](projects/40-release-admission-policy/docs/THREAT_MODEL.md)

## CI software-supply-chain evidence

![Software supply-chain trust chain](assets/diagrams/supply-chain-trust.svg)

The root CI workflow resolves selected project extras into a hash-locked pip-compile requirements file, generates and validates a lockfile SBOM, downloads the locked distributions and verifies their SHA-256 digests, inventories the actual Python build-runner environment, and runs pip-audit against the PyPI Advisory Database as a blocking security gate. The v2.14.0 verified run checked 45 of 45 downloaded distributions against 1,101 recorded hashes and reported zero findings in both vulnerability scans. On main-branch pushes, the built wheel also receives a GitHub SLSA v1 provenance attestation; CI verifies the signature with GitHub CLI, then Project 39 applies a reusable fail-closed policy to the repository identity, exact signer workflow, `refs/heads/main`, source commit, GitHub OIDC issuer, GitHub-hosted runner, SLSA predicate, actual wheel digest and Rekor timestamp. Latest verified wheel provenance: [CI provenance-evidence artifact from run 50569330257](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50569330257/artifacts/17342288545).

The `qa-evidence` artifact retains the lockfile, lockfile SBOM, environment SBOM, downloaded-artifact verification report, vulnerability reports, GitHub provenance verification JSON, Project 38/39/40 standalone test summaries and canonical SBOM digests. Project 40's demonstration intentionally returns BLOCK while independent human approval is pending. The lockfile parser preserves hashes but does not infer dependency ancestry; the environment SBOM is a separate installed-environment snapshot.

Security remediation evidence: [Cryptography advisory findings, dependency floor and verified zero-finding CI audit](docs/SECURITY_ADVISORY_REMEDIATION.md).

## Engineering domains## Agentic coding toolchain & interoperability

The specialist portfolio now references a shared BARI toolchain catalogue for coding agents, orchestration frameworks, visual workflow builders and enterprise agent platforms. The catalogue maps tools to Projects 02, 07, 08 and 18 and defines a common evaluation contract rather than treating vendor-specific agent behavior as trusted by default.

- [BARI Agentic AI Toolchain Ecosystem](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0/blob/main/docs/AGENTIC_AI_TOOLCHAIN_ECOSYSTEM.md)
- [Machine-readable toolchain registry](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0/blob/main/config/agentic-toolchain-registry.yaml)

**Coding-agent control boundary:** Claude Code, OpenHands, Augment Code, Kilo Code, Parade and other execution agents are candidate development interfaces. Project 37 stages bounded changes; Project 35 evaluates delivery evidence; Project 38 verifies signed attestations; Project 39 validates software-supply-chain evidence; Project 40 makes a fail-closed release-admission decision. None of these controls should be bypassed by a coding agent. Tool listing is not evidence of an installed adapter or production integration.



| Domain | Focus |
|---|---|
| AI-native SDLC | Requirements, task decomposition, coding agents, test automation, independent review, release governance |
| Agentic engineering | Bounded autonomy, human-agent control planes, secure tool interfaces, evidence-driven execution and controlled candidate staging |
| Quality engineering | Regression testing, evaluation, code review, verification and reliability |
| Repository intelligence | Architecture context, dependency/change impact and engineering memory (roadmap) |
| AI/ML engineering references | Retained catalogue of RAG, MLOps, fine-tuning, inference and model evaluation examples |

## Quick start

Requires Python 3.11+.

```bash
python -m pip install -e ".[dev,service,observability]"
make qa
python -m ai_native_portfolio.cli ai-native-sdlc
python -m ai_native_portfolio.cli repo-intelligence
python -m ai_native_portfolio.cli agent-workspace
python -m ai_native_portfolio.cli release-attestation
python -m ai_native_portfolio.cli sbom-policy
python -m ai_native_portfolio.cli release-admission
```

Run Project 35 independently:

```bash
cd projects/35-ai-native-sdlc-control-system
python -m pip install -e ".[test]"
make qa
```

The sample workflow intentionally returns `awaiting_approval`. It does not fabricate a human approval or perform a release.

## Repository map

- [Project catalogue](PROJECTS.md)
- [AI-native engineering architecture](docs/AI_NATIVE_ENGINEERING_ARCHITECTURE.md)
- [AI-native engineering roadmap](docs/AI_NATIVE_ENGINEERING_ROADMAP.md)
- [Packaging architecture](docs/PACKAGING_ARCHITECTURE.md)
- [Release notes](RELEASE_NOTES.md)
- [QA reports](reports/QA_REPORT.md)
- [Security policy](SECURITY.md)
- [Contribution guide](CONTRIBUTING.md)

## Portfolio boundaries

- **This repository:** specialist AI-native software engineering and SDLC automation.
- **BARI Technologies portfolio:** broader AI/ML engineering, RAG, MLOps, enterprise AI and agentic systems.
- **Telecom:** [Telecom ML & AI Engineering](https://github.com/DJM2050/Telecom-ML-AI-Engineering).
- **Digital health:** [Digital Health AI Portfolio](https://github.com/DJM2050/digital-health-ai-portfolio).
- **Data science:** [Data Science Project](https://github.com/DJM2050/Data-Science-Project).

## Evidence standard

Project status is labeled according to actual implementation and validation. A passing local test suite establishes tested prototype evidence, not production operation. Production claims require target-environment testing, security review, operational ownership and measured service outcomes.

Maintained by [DJM2050](https://github.com/DJM2050).
