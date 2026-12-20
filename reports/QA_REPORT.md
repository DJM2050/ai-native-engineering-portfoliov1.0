# QA Report — v2.13.0

**Status:** PASS — [privilege-separated CI and SLSA verification run 50558766492](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50558766492)

- **Portfolio:** 40 project packages · 41 runnable demos
- **Root automated tests:** 165/165 PASS
- **Code coverage:** 97%
- **Project 38 standalone tests:** 11/11 PASS
- **Project 39 standalone tests:** 47/47 PASS — [Project 39 CI](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50534825867)
- **Project 40 standalone tests:** 33/33 PASS — [Project 40 CI](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50536047869)

## Supply-chain evidence

| Control | Verified result |
|---|---:|
| Resolved lockfile packages | 45 |
| SHA-256 package hashes | 1,101 |
| Downloaded artifacts verified | 45/45 |
| Unmatched downloaded artifacts | 0 |
| Lockfile vulnerability findings | 0 across 44 packages |
| Installed-environment vulnerability findings | 0 across 71 components |
| Resolved cryptography version | 50.0.2 |

Lockfile SBOM SHA-256: `20b3aafe4503d0830e8d14e6f8e4d86f90e10c12022c3d0b2bdf5f60e2a4bcd4`.

GitHub SLSA v1 provenance generation and Project 39 policy verification: **PASS**. The QA/build job ran with `contents: read` only and checkout credentials disabled; the dependent main-branch-only attestation job alone received OIDC and attestation write permissions. The policy validated the GitHub Actions OIDC issuer, repository, `refs/heads/main`, exact signer workflow, source commit, GitHub-hosted runner, push trigger, wheel subject digest and verified Rekor timestamp. [GitHub Artifact Attestation 83994384](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/attestations/83994384).

## Project 40 — Release admission

- The approved synthetic example returns **ALLOW**.
- The approval-pending example returns **BLOCK**.
- The integrated demo intentionally returns **BLOCK** because no independent human approval is present.
- Every decision records `deployment_performed=false`; Project 40 does not deploy, merge, publish or execute candidate code.

## Scope and limitations

Project 39's provenance policy consumes JSON from a successful GitHub CLI verification; it does not implement Sigstore/DSSE signature verification itself. Project 40 composes upstream evidence and human approval into an authorization decision; it does not authenticate approvers independently or enforce the decision in a deployment platform. Vulnerability scans are point-in-time; license compliance, trusted reusable-builder isolation and deployment admission remain external controls.
