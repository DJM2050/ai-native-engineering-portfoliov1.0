# AI-Native Engineering Architecture

## Portfolio specialization
This repository's active engineering track focuses on AI-assisted software delivery: change contracts, agent planning, implementation adapters, automated quality gates, independent review, acceptance verification, human authorization and auditable release evidence.

The existing 34-project catalogue is retained for continuity from the prior AI/ML portfolio. It is not represented as 34 capabilities unique from the BARI Technologies AI/ML portfolio. New differentiated development is tracked in this repository's AI-native software engineering roadmap.

## Reference delivery lifecycle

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

## Software supply-chain inventory (Project 39)

Project 39 generates CycloneDX 1.5 SBOMs from declared Python dependencies, strict pip-compile-style lockfiles and installed environments. Lockfile mode preserves exact versions, SHA-256 hashes and environment markers. Root CI resolves the selected project extras with pip-compile, emits the hash-locked requirements artifact and generates a lockfile SBOM. Because the supported lockfile format does not encode a complete dependency graph, the SBOM records package relationships as not asserted rather than inventing ancestry. Root CI downloads the locked distributions with pip hash enforcement, then independently verifies every downloaded wheel/source archive against the lockfile SHA-256 set. The verification report records matched packages, file digests and unmatched artifacts. Root CI also runs pip-audit against both the resolved lockfile and installed environment as blocking gates, publishing separate CycloneDX vulnerability reports for each scan.

```mermaid
flowchart LR
  D[Declared dependencies] --> S[Project 39 CycloneDX SBOM]
  L[Resolved pip-compile lock] --> S
  H[SHA-256 artifact hashes] --> S
  L --> D[Downloaded distributions]
  D --> VFY[Project 39 artifact hash verifier]
  H --> VFY
  L --> D[Downloaded distributions]
  D --> VFY[Project 39 artifact hash verifier]
  H --> VFY
  E[Installed CI environment] --> I[Environment inventory]
  I --> A[pip-audit advisory scan]
  S --> V[SBOM validation and policy]
  VFY --> G[Artifact integrity gate]
  VFY --> R[Artifact integrity gate]
  V --> X[Canonical SBOM digest]
  A --> R[CI security gate]
  X --> P[Project 38 signed materials]
```

Environment inventory is a snapshot of distributions visible to the CI interpreter, not a project lockfile or deployed-artifact inventory. The pip-audit report is a point-in-time scan of the installed CI environment. Neither report alone proves the contents of a separately deployed artifact. Package license values are copied only when published in package metadata and are not compliance determinations.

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

## Core trust boundaries
- Agents propose plans and candidate artifacts; they do not approve their own work.
- Test, review and acceptance evidence are separate typed contracts.
- High and critical risk changes require human approval.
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

The three projects are separately testable. Project 36 supplies repository context; Project 35 owns the release-gate state machine; Project 37 validates candidate file staging. None executes candidate code, performs Git writes, merges or deploys.
