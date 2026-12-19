# Evaluation

The standalone suite covers:
- Fully evidenced release authorization.
- Missing human approval and self-approval rejection.
- Missing/invalid attestation, artifact digest, source commit, repository, ref and signer workflow.
- Missing SBOM validation or dependency policy.
- Failed vulnerability scan, malformed finding count and threshold violations.
- Failed tests, review or acceptance.
- Missing rollback plan, runbook or change window.
- Disallowed targets and malformed candidate digest.
- Invalid approval timestamp.
- CLI output, successful authorization and nonzero exit for blocked releases.
- Non-mutation of supplied evidence.

Acceptance criteria:
- Any failed required check yields `decision=BLOCK` and `release_authorized=false`.
- All required checks plus independent human approval yield `decision=ALLOW`.
- The result always states `deployment_performed=false`.
- No code path calls a deployment, repository write, merge, publication or execution API.
