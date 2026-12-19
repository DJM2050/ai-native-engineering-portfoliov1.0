# QA & Demonstration Report

**Release:** v2.11.0

**Status:** PASS — [root GitHub Actions run 50534826756](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50534826756) · [Project 39 standalone run 50534825867](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50534825867)

**Portfolio projects:** 39

**Runnable demos exercised:** 40

**Root automated tests:** 165/165 PASS

**Code coverage:** 98%

**Project 38 standalone tests:** 11/11 PASS — [standalone CI](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50529306627)

**Project 39 standalone tests:** 47/47 PASS — [standalone CI](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50534825867)

## Verified engineering gates

- Root Python byte-code compilation, package installation and dependency consistency: PASS
- Root unit/regression tests: 165/165 PASS
- Project 38 signed-evidence standalone package and tests: 11/11 PASS
- Project 39 SBOM standalone package and tests: 47/47 PASS
- 39 project package layout and release consistency: PASS
- 40 runnable demonstrations: PASS
- Public-safe and secret-hygiene scans: PASS
- YAML/deployment-manifest syntax validation: PASS
- Production model-gateway and RAG adapter contract tests: PASS
- AgentOps/OpenTelemetry and FastAPI integration tests: PASS
- Tool-policy denial, workspace-escape and human-approval tests: PASS
- CycloneDX 1.5 declared-dependency and resolved-lockfile SBOM validation: PASS
- Exact-version policy and SHA-256 component-hash validation: PASS
- Ed25519 signing and trusted-key verification: PASS
- Python wheel build: PASS
- GitHub SLSA v1 provenance generation, GitHub CLI signature verification and Project 39 certificate/subject policy gate: PASS

## Software supply-chain evidence

The root CI run resolves the selected project extras into a hash-locked pip-compile requirements file and generates a CycloneDX 1.5 lockfile SBOM.

| Measure | Verified result |
|---|---:|
| Resolved lockfile packages | 45 |
| SHA-256 package hashes retained | 1,101 |
| Downloaded artifacts verified | 45/45 |
| Unmatched downloaded artifacts | 0 |
| Installed environment components | 73 |
| Lockfile pip-audit findings | 0 across 44 locked packages |
| Environment pip-audit findings | 0 across 71 installed components |
| Resolved cryptography | 50.0.2 |

Lockfile SBOM SHA-256: `dda058e7534f7f9c7e4d4cd2b0d936b27aeae76060c2a41e374b0f3faee346f2`.

The lockfile parser preserves exact package versions, environment markers and SHA-256 hashes. CI downloaded 45 distribution files and verified all 45 file digests against the lockfile, with zero unmatched artifacts. The verifier confirms hash membership only; it does not inspect package metadata or verify the final application wheel/container. GitHub Artifact Attestations verified the built wheel's SLSA v1 provenance. Project 39 then validated the certificate issuer, repository, exact signer workflow, `refs/heads/main`, source commit/workflow digests, GitHub-hosted runner, push trigger, wheel SHA-256 subject and one verified Rekor timestamp. Cryptographic verification remains delegated to GitHub CLI. It does not infer parent-child dependency edges that are not encoded by the supported lockfile format. Both pip-audit reports are point-in-time scans of the resolved lockfile and installed CI environment; they are not guarantees about separately deployed artifacts or future dependency resolutions.

## Integrated Project 35–39 demonstration

The root QA run exercises the reference chain: Project 36 repository impact analysis, Project 37 bounded candidate staging, Project 39 CycloneDX SBOM, dependency and SLSA provenance policy, Project 35 fail-closed SDLC gates, and Project 38 signing/verification of the evidence bundle.

The synthetic SBOM passes structure and exact-pin checks. Its SHA-256 digest is included as a signed material. Signature verification succeeds. The SDLC remains **awaiting human approval** and `release_authorized=false`. The demonstration does not execute staged source tests or authorize a release.

## Security remediation

The CI audit originally identified four cryptography advisories against version 46.0.7. The root and Project 38 dependency floors were raised to `cryptography>=50,<51`; CI resolved 50.0.2 and the current pip-audit report contains zero vulnerability records. Details and advisory references are recorded in [Security Advisory Remediation](../docs/SECURITY_ADVISORY_REMEDIATION.md).

## Portfolio and production boundaries

The 34 inherited AI/ML packages are retained for continuity and overlap with the broader BARI Technologies portfolio; they are not 34 additional unique AI-native software-delivery capabilities. Projects 35–39 are the differentiated specialist engineering track.

These results demonstrate automated CI evidence and tested reference prototypes. They do not establish customer deployment, production operation, full license compliance, trusted reusable-builder isolation, deployment authorization, or the contents of an independently deployed artifact. The Project 39 provenance policy consumes GitHub CLI verification output; it does not implement cryptographic signature verification itself.
