# AI-Native Engineering Portfolio

**Dereje Mitiku — AI-Native Engineering, Agentic Systems, Quality Engineering & Platform Reliability**

This repository is a QA-gated portfolio of ten small, runnable engineering systems. The emphasis is not on generating the most code with AI; it is on building **human + AI workflows that produce understandable, testable, measurable and governable software**.

## What this portfolio demonstrates

- Human/AI engineering workflow with explicit intent, scope and acceptance criteria.
- AI code review that judges security, maintainability and operational risk, not syntax alone.
- Independent tester/critic/verifier stages for agent-produced work.
- Behavioral evaluation and regression detection for agents.
- Repository context/memory for durable engineering decisions.
- Cost-, quality- and latency-aware model routing.
- Policy-constrained tools with auditability and human approval boundaries.
- Observability-driven incident reasoning and bounded remediation.
- Refactoring analysis focused on technical debt and safe change.
- Measured local quality evidence with no inflated production claims.

## Architecture

```mermaid
flowchart LR
    H[Human Intent / Acceptance Criteria] --> P[Planner]
    P --> C[Coder / Agent]
    C --> T[Automated Tests]
    T --> R[Code Review Sentinel]
    R --> CR[Critic]
    CR --> V[Verifier]
    V --> G{Policy Gate}
    G -->|approved| A[Tool / Change Execution]
    G -->|high risk| HA[Human Approval]
    A --> O[Observability + Metrics]
    O --> E[Eval / Regression Lab]
    E --> M[Context / Decision Memory]
    M --> H
    F[FinOps Router] --> C
    I[Incident Copilot] --> P
```

## Ten portfolio projects

| # | Project | Engineering signal |
|---|---|---|
| 01 | [AI-Native Quality Harness](projects/01-quality-harness/) | Quality yardstick, focused diff, measurable before/after evidence |
| 02 | [Agentic Code Review Sentinel](projects/02-code-review-sentinel/) | Security/maintainability review and risk scoring |
| 03 | [Self-Healing API Reliability Agent](projects/03-self-healing-api/) | Bounded remediation, rollback/escalation controls |
| 04 | [Agent Evaluation & Regression Lab](projects/04-agent-eval-lab/) | Behavioral tests, pass rate, regression detection |
| 05 | [Repository Context Memory](projects/05-context-memory/) | Durable ADR/design context retrieval |
| 06 | [AI FinOps Model Router](projects/06-finops-router/) | Quality/latency/budget constrained model selection |
| 07 | [Human-Agent Engineering Control Plane](projects/07-human-agent-control-plane/) | Planner → coder → tester → critic → verifier workflow |
| 08 | [Secure Tool Gateway](projects/08-secure-tool-gateway/) | Policy checks, sandbox boundaries, human approval |
| 09 | [AI Incident Investigation Copilot](projects/09-incident-copilot/) | Evidence-based hypothesis ranking |
| 10 | [Legacy Refactoring Factory](projects/10-legacy-refactor-factory/) | Duplicate-code discovery and bounded modernization |

## QA gate

```bash
make qa
```

The gate compiles the source, runs the full automated test suite, executes all ten demos, and regenerates QA evidence. GitHub publication proceeds only after this local gate passes and the repository owner explicitly approves release. The owner has approved v1.0.0 for publication.

## Measured demonstration

The quality-harness sample starts with a deliberately inefficient profile flow that loads the same user record twice. The focused change loads it once and preserves output. The local metric is therefore **2 → 1 datastore requests per operation (50% reduction)**. This is a controlled demonstration, not a claim of production-wide savings.

## Quest-ready evidence

- [`docs/quest/intent.md`](docs/quest/intent.md)
- [`docs/quest/directive.md`](docs/quest/directive.md)
- [`docs/quality-yardstick.md`](docs/quality-yardstick.md)
- [`docs/ai-review-example.md`](docs/ai-review-example.md)
- [`docs/code-review-example.md`](docs/code-review-example.md)
- [`docs/adr/0001-portfolio-architecture.md`](docs/adr/0001-portfolio-architecture.md)
- [`docs/handoff.md`](docs/handoff.md)
- [`reports/QA_REPORT.md`](reports/QA_REPORT.md)
- [`dashboard/index.html`](dashboard/index.html)

## Run individual demos

```bash
PYTHONPATH=src python -m ai_native_portfolio.cli quality-harness
PYTHONPATH=src python -m ai_native_portfolio.cli code-review-sentinel
PYTHONPATH=src python -m ai_native_portfolio.cli control-plane
```

Run `make demo` to execute all ten.

## Engineering position

AI-generated code is treated as a **candidate change**. A human remains accountable for problem definition, scope, risk acceptance, metric claims and final merge. High-risk actions require explicit authorization. Agent reliability is measured with executable tests and regression evidence rather than confidence language.

## Repository status

**Phase:** QA-verified portfolio release v1.0.0

**GitHub publishing:** Owner authorized; pending repository availability in the connected GitHub integration
**License:** MIT
