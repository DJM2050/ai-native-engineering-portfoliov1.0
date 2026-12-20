# Project 40 — Release Admission & Deployment Authorization Gate

A deterministic, fail-closed release decision engine that combines quality evidence, independent review, acceptance, SBOM policy, vulnerability results, GitHub SLSA provenance and identity-bound human approval.

## Decision flow

![Project 40 identity-bound release trust chain](../../assets/diagrams/supply-chain-trust.svg)

```mermaid
flowchart TD
  A[Candidate + verified provenance] --> B[SBOM + vulnerability + quality gates]
  B --> C[Trusted approval identity adapter]
  C --> D[Issuer / audience / subject verification]
  D --> E[Bind approval to release / digest / commit / target]
  E --> F{All evidence and policy checks pass?}
  F -->|No| G[BLOCK with machine-readable evidence]
  F -->|Yes| H[ALLOW authorization record]
  H --> I[External protected deployment controller]
  I --> J[Re-verify before deployment]
```

## Quick start

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_release_admission demo
```

The demo intentionally returns **BLOCK** because no independently verified human approval is present.

Evaluate a release evidence package:

```bash
ai-native-release-admission evaluate --evidence examples/approved_release.json --policy configs/default.json --output dist/release-admission.json
```

The command exits nonzero when the release is blocked. A successful decision only records `release_authorized=true`; it does not perform a deployment.

## Approval identity contract

A trusted identity adapter must verify the identity provider's cryptographic token/signature before creating `approval.identity_verification`. Project 40 then checks:

- Exact trusted issuer and audience pinned in policy.
- Stable identity subject matching the approval actor and distinct from the requester.
- Approval ID matching the traceable approval reference.
- Approval binding to the exact release ID, artifact SHA-256, source commit and target.

Project 40 does not verify raw OIDC/JWT signatures or contact an identity provider. Never accept a caller-supplied `verified=true` without upstream cryptographic verification.

## Required evidence

- Candidate SHA-256 and source commit.
- Verified provenance bound to the candidate artifact, source commit, repository, source ref and signer workflow.
- Validated SBOM and passed dependency policy.
- Successful vulnerability scan within the configured finding threshold.
- Passing tests, independent review and acceptance verification.
- Identity-verified human approval bound to this release, artifact, commit and target.
- Allowed target, rollback plan, runbook and approved change window.

## Deployment boundary

The admission engine emits a decision record with `deployment_performed=false`. A protected deployment controller must independently verify the original provenance and approval evidence, policy identity/version, artifact digest, target and change window before deployment. The reference package does not call cloud APIs, deploy workloads, merge pull requests, publish packages or execute candidate code.

Production adoption requires a trusted approval adapter, protected deployment controller, branch/environment protection and rollback integration.
