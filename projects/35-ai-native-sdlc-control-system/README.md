# 35 — AI-Native SDLC Control System

A deterministic, policy-gated reference implementation for coordinating AI-assisted software delivery from a change request through planning, implementation, automated testing, independent review, acceptance verification and explicit human release approval.

## Why this project is different

The existing human-agent control-plane example demonstrates a short planner/coder/tester/critic/verifier sequence. This project adds a software-delivery contract around that sequence:

- A structured change request with repository, base commit, risk level and acceptance criteria.
- Typed evidence returned by test, review and verification adapters.
- A content fingerprint for the candidate artifact.
- Fail-closed promotion when any gate rejects or produces no valid evidence.
- Explicit human approval for release authorization.
- A release authorization record that does **not** merge code, publish packages or deploy systems.

The orchestration core does not execute generated code or grant agents repository write privileges. Tool execution, sandboxing, identity, credentials, branch protection and deployment remain separate integration responsibilities.

## Workflow

```mermaid
flowchart TD
    A[Change request + acceptance criteria] --> B[Planner]
    B --> C[Implementation adapter]
    C --> D[Candidate fingerprint]
    D --> E[Automated test gate]
    E -->|Fail| X[Blocked + trace]
    E -->|Pass| F[Independent review gate]
    F -->|Fail| X
    F -->|Pass| G[Acceptance verification]
    G -->|Fail| X
    G -->|Pass| H{Human approval required?}
    H -->|Yes, not approved| I[Awaiting approval]
    H -->|Approved| J[Release authorization]
    H -->|No| J
    J --> K[Separate release system]
```

## Quick start

Requires Python 3.11 or newer.

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_portfolio
```

Or run the smoke example:

```bash
python examples/smoke.py
```

The demo intentionally ends in `awaiting_approval`; no approval is fabricated by the example.

## API sketch

```python
from ai_native_portfolio.sdlc_orchestrator import (
    AINativeSDLCOrchestrator, GateResult, SDLCRequest
)

request = SDLCRequest(
    change_id="CHG-123",
    objective="Add input validation",
    repository="org/service",
    base_commit="trusted-base-sha",
    acceptance_criteria=("invalid input is rejected", "valid input succeeds"),
    risk_level="high",
    approval_required=True,
)

# Inject trusted adapters for planning, implementation, tests, review and verification.
# Call run(request, human_approval=True) only after an authorized human decision.
```

## Evidence and limitations

- Unit tests cover failed gates, invalid contracts, artifact fingerprints and approval behavior.
- The demo uses deterministic synthetic adapters; it does not call an LLM, GitHub API, shell, deployment platform or production repository.
- This is a tested reference prototype, not a production autonomous software engineer.
- Production use requires a separately secured execution sandbox, scoped credentials, branch protection, signed evidence, immutable audit storage, threat modelling and operator-owned release controls.

## Relationship to the portfolio

This is the first independently developed AI-native software delivery project in this repository. The earlier 34 AI/ML reference projects remain in Git history and are not presented as 34 additional unique capabilities relative to the BARI Technologies portfolio.

- [Project 36 — Repository Intelligence & Change Impact Analyzer](../36-repository-intelligence-change-impact/)\n- [Project 37 — Agent Workspace Guard & Change Staging](../37-agent-workspace-guard/)\n- [Project index](../../PROJECTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Evaluation plan](docs/EVALUATION.md)
- [Threat model](docs/THREAT_MODEL.md)
- [Runbook](docs/RUNBOOK.md)
- [BARI Technologies AI/ML and Agentic Engineering Portfolio](https://github.com/DJM2050/BARI_AI_ML_Agentic_Portfolio_v2.2.0)

## License

MIT. See [LICENSE](LICENSE).
