# QA & Demonstration Report

**Release:** v2.6.0

**Status:** PASS — GitHub Actions run [50516452010](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50516452010)

**Portfolio projects:** 38

**Runnable demos exercised:** 39

**Root automated tests:** 165/165 PASS

**Project 38 standalone tests:** 11/11 PASS — [standalone CI run](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50516171633)

**Code coverage:** 98%

## Verified engineering gates

- Python byte-code compilation: PASS
- Editable package installation and dependency check: PASS
- Unit/regression tests: 165/165 PASS
- 38 project package layout: PASS
- Release consistency: PASS (root v2.6.0; 38 project metadata sets)
- 39 runnable demonstrations: PASS
- Public-safe and secret-hygiene scans: PASS
- YAML/deployment-manifest syntax validation: PASS
- Production model-gateway and RAG adapter contract tests: PASS
- AgentOps/OpenTelemetry and FastAPI integration tests: PASS
- Tool-policy denial, workspace-escape and human-approval tests: PASS
- Project 38 Ed25519 signing and trusted-key verification: PASS (11/11 standalone tests)
- Wheel build: PASS

## Integrated Project 35–38 demonstration\n\nThe root QA run exercises the full reference chain: Project 36 repository impact analysis, Project 37 candidate workspace validation, Project 35 fail-closed SDLC gates and Project 38 signing/verification of the workspace-policy evidence. The signed evidence verifies, while the SDLC remains **awaiting human approval** and `release_authorized=false`. The demonstration explicitly does not execute staged source tests or authorize a release.\n\n## Project 38 evidence boundary

The signed attestation prototype binds a candidate SHA-256 digest to test results, policy checks, materials, signer identity and timestamp. Verification requires an independently configured trusted public key. The demo uses an ephemeral key and does not persist it.

The prototype does not establish that a test runner or policy scanner is honest, does not provide a managed trust registry, trusted timestamp, key rotation/revocation, SBOM generation, protected-branch enforcement or deployment authorization. A valid signature proves that the trusted key signed the recorded claims; it does not independently prove the claims are true.

## Portfolio publication boundary

The 34 inherited AI/ML packages are retained for continuity and overlap with the broader BARI Technologies portfolio; they are not 34 additional unique AI-native software-delivery capabilities. Projects 35–38 are the differentiated specialist engineering track.

These results demonstrate local automated QA and tested reference prototypes. They do not establish production operation, customer deployment or independently audited supply-chain provenance.
