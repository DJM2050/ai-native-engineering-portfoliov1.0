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
