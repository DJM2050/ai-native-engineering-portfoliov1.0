# Project 40 — Release Admission & Deployment Authorization Gate

A deterministic, fail-closed release decision engine that combines quality evidence, independent review, acceptance, SBOM policy, vulnerability results, GitHub SLSA provenance and explicit human approval.

## Decision flow

```mermaid
flowchart TD
  A[Candidate artifact + source commit] --> B[Verified SLSA provenance]
  B --> C[SBOM validation + dependency policy]
  C --> D[Vulnerability scan]
  D --> E[Tests + independent review + acceptance]
  E --> F[Human approval]
  F --> G[Rollback + runbook + change window]
  G --> H{All policy checks pass?}
  H -->|No| I[BLOCK with evidence]
  H -->|Yes| J[ALLOW release authorization]
  J --> K[External protected deployment system]
```

## Quick start

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_release_admission demo
```

The demo intentionally returns **BLOCK** because no human approval is present.

Evaluate a release evidence package:

```bash
ai-native-release-admission evaluate --evidence examples/approved_release.json --policy configs/default.json --output dist/release-admission.json
```

The command exits nonzero when the release is blocked. A successful decision only records `release_authorized=true`; it does not perform a deployment.

## Required evidence

- Candidate SHA-256 and source commit.
- Verified provenance result bound to the same artifact digest and source commit, repository, source ref and signer workflow.
- Validated SBOM and passed dependency policy.
- Successful vulnerability scan within the configured finding threshold.
- Passing tests, independent review and acceptance verification.
- Traceable human approval from someone other than the requesting agent.
- Allowed target, rollback plan, runbook and approved change window.

## Boundaries

This is an admission-policy reference implementation, not a deployment platform. It does not call cloud APIs, deploy workloads, merge pull requests, publish packages, execute candidate code or verify GitHub signatures itself. The upstream provenance result must already have passed GitHub CLI verification and Project 39 policy validation. Production adoption requires integration with an independently protected deployment system, approval identity provider, change-management system and rollback controller.
