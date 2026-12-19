# Architecture

```mermaid
flowchart TD
  A[Candidate artifact + source commit] --> B[GitHub SLSA provenance policy result]
  B --> C[Project 39 SBOM + dependency policy]
  C --> D[Lockfile + environment vulnerability scans]
  D --> E[Project 38 signed evidence verification]
  E --> F[Tests + independent review + acceptance]
  F --> G[Human approval from independent approver]
  G --> H[Rollback plan + runbook + change window]
  H --> I{Project 40 admission policy}
  I -->|Block| J[Machine-readable blockers]
  I -->|Allow| K[Release authorization record]
  K --> L[External protected deployment controller]
```

Project 40 is an evidence-composition layer. It does not re-run upstream cryptographic verification, mutate repositories, deploy workloads or execute candidate code. It checks that upstream evidence is present, passed and bound to the same artifact digest/source commit, then applies the release policy and independent human approval rule.
