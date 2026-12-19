# QA & Demonstration Report

**Release:** v2.7.0

**Status:** PASS — [root GitHub Actions run 50517418497](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50517418497)

**Portfolio projects:** 39

**Runnable demos exercised:** 40

**Root automated tests:** 165/165 PASS

**Code coverage:** 98%

**Project 38 standalone tests:** 11/11 PASS — [standalone CI](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50516171633)

**Project 39 standalone tests:** 13/13 PASS — [standalone CI](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50517418442)

## Verified engineering gates

- Python byte-code compilation: PASS
- Editable package installation and dependency check: PASS
- Root unit/regression tests: 165/165 PASS
- Project 38 standalone package and tests: PASS
- Project 39 standalone package and tests: PASS (13/13)
- 39 project package layout: PASS
- Release consistency: PASS (root v2.7.0; all 39 project metadata sets)
- 40 runnable demonstrations: PASS
- Public-safe and secret-hygiene scans: PASS
- YAML/deployment-manifest syntax validation: PASS
- Production model-gateway and RAG adapter contract tests: PASS
- AgentOps/OpenTelemetry and FastAPI integration tests: PASS
- Tool-policy denial, workspace-escape and human-approval tests: PASS
- CycloneDX 1.5 SBOM validation and exact-pin policy: PASS
- SBOM digest included in Project 38 signed materials: PASS
- Ed25519 signing and trusted-key verification: PASS
- Python wheel build: PASS

## Integrated Project 35–39 demonstration

The root QA run exercises the full reference chain: Project 36 repository impact analysis, Project 37 bounded candidate staging, Project 39 CycloneDX SBOM generation and dependency policy, Project 35 fail-closed SDLC gates, and Project 38 signing/verification of the evidence bundle.

The synthetic SBOM passes structure and exact-pin checks. Its SHA-256 digest is included as a signed material. Signature verification succeeds. The SDLC remains **awaiting human approval** and `release_authorized=false`. The demonstration does not execute staged source tests or authorize a release.

## Project 39 evidence boundary

Project 39 inventories declared dependencies from supplied Python metadata or requirements inputs. It does not resolve all transitive dependencies, query vulnerability databases, infer license compliance, validate downloaded package hashes or prove runtime environment completeness. A passing exact-pin policy is not a vulnerability-free result. A complete release SBOM requires a resolved lockfile and authoritative build inputs.

## Project 38 evidence boundary

Project 38 binds a candidate SHA-256 digest to test results, policy checks, materials, signer identity and timestamp. Verification requires an independently configured trusted public key. The demo uses an ephemeral key and does not persist it.

The prototype does not establish that test runners or policy scanners are honest, does not provide managed key custody, trusted timestamping, key rotation/revocation, CI identity attestation, protected-branch enforcement or deployment authorization. A valid signature proves that the trusted key signed the recorded claims; it does not independently prove those claims are true.

## Portfolio publication boundary

The 34 inherited AI/ML packages are retained for continuity and overlap with the broader BARI Technologies portfolio; they are not 34 additional unique AI-native software-delivery capabilities. Projects 35–39 are the differentiated specialist engineering track.

These results demonstrate local automated QA and tested reference prototypes. They do not establish production operation, customer deployment or independently audited supply-chain provenance.
