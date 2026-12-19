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
