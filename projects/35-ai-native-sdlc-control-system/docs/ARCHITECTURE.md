# Architecture — AI-Native SDLC Control System

## Components

- **Change contract:** immutable request identity, repository/base reference, risk and acceptance criteria.
- **Planner adapter:** returns bounded, explicit implementation steps.
- **Implementation adapter:** returns a candidate artifact; the core never executes it.
- **Automated test gate:** returns typed pass/fail evidence.
- **Independent review gate:** checks maintainability, security and change scope.
- **Acceptance verifier:** checks the stated acceptance criteria independently of the implementation adapter.
- **Human approval gate:** records a caller-supplied approval decision; an agent cannot approve itself.
- **Release authorization:** emits a release-ready decision and content fingerprint. It does not perform a merge or deployment.

## Sequence

```mermaid
sequenceDiagram
    actor Engineer
    participant API as SDLC Orchestrator
    participant Plan as Planner Adapter
    participant Build as Implementation Adapter
    participant Test as Test Gate
    participant Review as Independent Review
    participant Verify as Acceptance Verifier
    participant Human as Authorized Approver

    Engineer->>API: Change request + criteria
    API->>Plan: Plan within request scope
    Plan-->>API: Ordered steps
    API->>Build: Implement request
    Build-->>API: Candidate artifact
    API->>API: Compute SHA-256 fingerprint
    API->>Test: Candidate + acceptance contract
    Test-->>API: Typed test evidence
    API->>Review: Candidate + diff context
    Review-->>API: Typed review evidence
    API->>Verify: Candidate + acceptance criteria
    Verify-->>API: Verification evidence
    alt Any gate fails
        API-->>Engineer: Blocked with stage trace
    else Gates pass
        API->>Human: Request explicit release approval
        Human-->>API: Approve / withhold
        API-->>Engineer: Awaiting approval or release authorized
    end
```

## Security boundary

The package contains no shell, network, Git write, merge or deployment adapter. Any production connector must be separately implemented with scoped identity, isolated execution, branch protection and independently verified evidence.
