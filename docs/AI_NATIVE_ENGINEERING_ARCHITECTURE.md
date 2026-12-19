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

## Software supply-chain inventory (Project 39)\n\nProject 39 generates a CycloneDX 1.5 SBOM from declared Python dependencies, validates its internal dependency references, applies exact-version pinning/deny-list checks and calculates a canonical SHA-256 digest. The integrated demonstration includes that digest as a material in the Project 38 signed evidence. The prototype does not resolve transitive dependencies, query vulnerability databases or infer license compliance.\n\n```mermaid\nflowchart LR\n  D[Declared dependency metadata] --> S[Project 39 CycloneDX SBOM]\n  S --> V[Structure validation]\n  S --> P[Pinning and deny-list policy]\n  V --> H[Canonical SBOM digest]\n  P --> H\n  H --> A[Project 38 signed materials]\n```\n\nProject 39 also inventories the installed Python distributions visible to the CI interpreter. The build workflow validates and publishes this snapshot and its canonical digest. Environment mode deliberately leaves dependency ancestry unasserted; the snapshot is not a lockfile, vulnerability scan or artifact attestation. Package license metadata is copied only when present and is not treated as a compliance determination.\n\n## Signed evidence and release attestation (Project 38)\n\nProject 38 signs a canonical evidence envelope binding the candidate SHA-256 digest to test results, policy checks, materials, signer key identifier and timestamp. The verifier requires an independently provisioned trusted public key; the key embedded in an envelope is not sufficient to establish trust. The reference implementation does not manage private keys, provide trusted timestamps, revoke keys, approve releases or deploy artifacts.\n\n```mermaid\nflowchart LR\n  A[Project 37 candidate workspace] --> D[Candidate digest]\n  T[CI test evidence] --> P[Canonical predicate]\n  Q[Policy scan evidence] --> P\n  D --> P --> S[Project 38 Ed25519 signer]\n  S --> E[Signed evidence envelope]\n  E --> V[Trusted-key verifier]\n  V --> H[Project 35 human approval gate]\n  H --> R[External protected release system]\n```\n\n## Core trust boundaries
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
