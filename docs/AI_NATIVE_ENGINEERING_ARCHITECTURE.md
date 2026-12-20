# AI-Native Engineering Architecture

## Portfolio specialization

![AI-native engineering portfolio overview](../assets/diagrams/portfolio-overview.svg)

![Specialist engineering projects 35–40](../assets/diagrams/project-specialization-map.svg)
This repository's active engineering track focuses on AI-assisted software delivery: change contracts, agent planning, implementation adapters, automated quality gates, independent review, acceptance verification, human authorization and auditable release evidence.

The existing 34-project catalogue is retained for continuity from the prior AI/ML portfolio. It is not represented as 34 capabilities unique from the BARI Technologies AI/ML portfolio. New differentiated development is tracked in this repository's AI-native software engineering roadmap.

## Reference delivery lifecycle

![Controlled AI-native software delivery lifecycle](../assets/diagrams/sdlc-control-flow.svg)

```mermaid
flowchart TD
  A[Issue / change request] --> B[Requirements and acceptance contract]
  B --> C[Planner and task decomposition]
  C --> D[Isolated implementation adapter]
  D --> E[Automated tests and security checks]
  E --> F[Independent code review]
  F --> G[Acceptance verification]
  G --> H{Risk and policy gate}
  H -->|Approval required| I[Authorized human approval]
  H -->|Rejected or failed| J[Blocked with evidence]
  I --> K[Release authorization record]
  K --> L[Separate CI/CD release system]
```

## Software supply-chain inventory and provenance (Project 39)

Project 39 generates CycloneDX 1.5 SBOMs from declared Python dependencies, strict pip-compile-style lockfiles and installed environments. Lockfile mode preserves exact versions, SHA-256 hashes and environment markers. The supported flat lock format does not encode a complete dependency graph, so relationships are marked as not asserted.

Root CI resolves selected project extras into a hash-locked requirements file, downloads the locked distributions with pip hash enforcement, and independently verifies each downloaded wheel/source archive against the lockfile SHA-256 set. It then validates lockfile and installed-environment SBOMs and runs blocking pip-audit scans against both the resolved lock and installed environment.

CI uses two privilege-separated jobs. The QA/build job has only `contents: read`, checks out with `persist-credentials: false`, resolves and audits dependencies, verifies downloaded package hashes, runs the complete test gate, builds the wheel and uploads it as a named artifact. It has no OIDC or attestation permissions. On pushes to `main` only, a dependent attestation job downloads that exact wheel, checks out with persisted credentials disabled, and receives the narrowly scoped `id-token: write` and `attestations: write` permissions. It generates a GitHub Artifact Attestation with `actions/attest@v4`, then runs `gh attestation verify` constrained to the repository and exact `.github/workflows/ci.yml` signer workflow, `refs/heads/main`, GitHub Actions OIDC issuer and GitHub-hosted runners. Project 39 validates the verified certificate, SLSA v1 predicate, source commit and subject digest against the downloaded wheel. Pull-request runs never enter the attestation job. This prevents ordinary test/build steps and PR-controlled code from executing with the OIDC/attestation capability.

```mermaid
flowchart TD
  A[Declared Python dependencies] --> B[pip-compile hash lock]
  B --> C[Project 39 CycloneDX SBOM]
  B --> D[pip download --require-hashes]
  H[Lockfile SHA-256 hashes] --> E[Project 39 artifact verifier]
  D --> E
  E --> F[Artifact integrity gate]
  G[Installed CI environment] --> I[Environment SBOM]
  C --> J[SBOM validation and exact-pin policy]
  I --> K[pip-audit advisory scan]
  B --> L[pip-audit lockfile scan]
  J --> M[Supply-chain QA evidence]
  F --> M
  K --> M
  L --> M
  N[Built Python wheel] --> O[GitHub actions/attest]
  O --> P[Sigstore-signed SLSA v1 provenance]
  P --> Q[gh attestation verify]
  Q --> R[Repository + exact workflow identity gate]
  R --> M
```

The attestation binds the wheel digest to GitHub's recorded build provenance and signer workflow identity. It is not a claim that the source is secure or that the artifact is approved for deployment. GitHub's CLI verification validates the signature, certificate identity and predicate type; policy consumers must treat predicate fields as potentially workflow-controlled unless a trusted builder constrains them. Project 39's artifact hash verifier checks digest membership only; it does not inspect archive metadata or independently verify a deployed container.

Package license values are copied only when published in distribution metadata; they are not legal compliance determinations. Vulnerability scans are point-in-time advisory results.

## Signed evidence and release attestation (Project 38)

Project 38 signs a canonical evidence envelope binding the candidate SHA-256 digest to test results, policy checks, materials, signer key identifier and timestamp. The verifier requires an independently provisioned trusted public key; the key embedded in an envelope is not sufficient to establish trust. The reference implementation does not manage private keys, provide trusted timestamps, revoke keys, approve releases or deploy artifacts.

```mermaid
flowchart LR
  A[Project 37 candidate workspace] --> D[Candidate digest]
  T[CI test evidence] --> P[Canonical predicate]
  Q[Policy scan evidence] --> P
  D --> P --> S[Project 38 Ed25519 signer]
  S --> E[Signed evidence envelope]
  E --> V[Trusted-key verifier]
  V --> H[Project 35 human approval gate]
  H --> R[External protected release system]
```

## Release admission and deployment authorization (Project 40)

![Software supply-chain and release trust chain](../assets/diagrams/supply-chain-trust.svg)

Project 40 composes upstream evidence into a deterministic release decision. It requires the candidate digest to match the attested artifact, the attestation source commit to match the candidate, validated SBOM and dependency policy, successful vulnerability scan within threshold, passing tests/review/acceptance, identity-bound human approval, an allowed target, rollback plan, runbook and approved change window. Approval claims must match the trusted issuer/audience and bind the subject and approval ID to the exact release ID, candidate digest, source commit and target. A trusted upstream adapter must verify the raw identity token/signature; Project 40 validates normalized claims only. Any failed check yields BLOCK; all checks must pass for ALLOW.

The component emits a machine-readable authorization record with `deployment_performed=false`. It does not deploy, merge, publish or execute candidate code. A separately protected deployment controller must independently verify the original provenance, signed approval record, policy identity/version, candidate digest, target and authorization record before deployment.

```mermaid
flowchart TD
  A[Candidate digest + source commit] --> B[Project 39 SLSA provenance policy]
  B --> C[Project 39 SBOM + dependency policy]
  C --> D[Lockfile + environment vulnerability scans]
  D --> E[Project 38 signed evidence]
  E --> F[Tests + independent review + acceptance]
  F --> G[Independent human approval]
  G --> H[Rollback + runbook + change window]
  H --> I[Project 40 admission decision]
  I -->|BLOCK| J[Machine-readable blockers]
  I -->|ALLOW| K[Release authorization record]
  K --> L[External protected deployment controller]
```

## Core trust boundaries
- Agents propose plans and candidate artifacts; they do not approve their own work.
- Test, review and acceptance evidence are separate typed contracts.
- High and critical risk changes require human approval.
- GitHub SLSA provenance establishes build origin and signer workflow identity; it does not establish artifact safety or deployment authorization.
- The core records an artifact SHA-256 fingerprint and does not execute, merge or deploy it.
- Repository credentials and release authority belong to separately secured integrations.

## Integrated Project 35 + Project 36 flow

Project 36 supplies read-only repository context to a separately authorized planning/implementation workflow. It does not grant repository write access or execute generated code.

```mermaid
flowchart LR
  R[Repository source] --> I[Project 36: AST import graph]
  I --> C[Changed-module impact + affected tests]
  C --> P[Project 35: change contract and planner]
  P --> W[Isolated implementation adapter]
  W --> T[Automated tests]
  T --> V[Independent review + acceptance verification]
  V --> H[Human release approval]
  H --> A[Release authorization record]
```

Project 36 supplies repository context; Project 35 owns the release-gate state machine; Project 37 validates candidate file staging. None executes candidate code, performs Git writes, merges or deploys.
