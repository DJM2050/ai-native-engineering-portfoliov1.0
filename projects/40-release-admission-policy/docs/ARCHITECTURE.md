# Architecture

```mermaid
flowchart TD
  A[Candidate artifact + source commit] --> B[GitHub SLSA provenance policy result]
  B --> C[Project 39 SBOM + dependency policy]
  C --> D[Lockfile + environment vulnerability scans]
  D --> E[Project 38 signed evidence verification]
  E --> F[Tests + independent review + acceptance]
  F --> G[Trusted approval provider]
  G --> H[Verified issuer + audience + subject + approval ID]
  H --> I[Bind approval to release + digest + commit + target]
  I --> J[Rollback plan + runbook + change window]
  J --> K{Project 40 admission policy}
  K -->|Block| L[Machine-readable blockers]
  K -->|Allow| M[Authorization record + approval evidence]
  M --> N[External protected deployment controller]
  N --> O[Re-verify evidence + policy + approval]
  O --> P[Protected deployment system]
```

Project 40 is an evidence-composition layer. It checks that upstream evidence is present, passed and bound to the same artifact digest/source commit, then applies release policy and independent human approval rules. Approval identity claims must be cryptographically verified by a trusted upstream identity adapter; Project 40 validates the normalized issuer, audience, subject and release bindings but does not validate raw OIDC/JWT signatures.

The output is an authorization record, not a deployment instruction. A separately protected deployment controller must independently verify the original provenance, artifact digest, approval evidence, target, policy version and authorization record before performing any deployment. Project 40 itself never deploys, mutates repositories or executes candidate code.
