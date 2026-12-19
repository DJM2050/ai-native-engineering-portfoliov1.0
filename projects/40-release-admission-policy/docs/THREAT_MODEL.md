# Threat Model

| Threat | Control | Residual risk |
|---|---|---|
| Agent self-approves release | Approver must be present, traceable and different from requester | Identity provider and approval reference must be trusted |
| Artifact substituted after signing | Candidate digest must equal verified attestation digest | Does not inspect runtime behavior |
| Attestation from another repository/ref/workflow | Require upstream verified provenance and exact repository/ref/signer claims | Upstream verifier and policy source remain trusted |
| Missing or malformed SBOM | Require validated SBOM, passing dependency policy and valid digest | Does not infer license compliance |
| Known vulnerable dependencies | Require successful scan and enforce configured finding threshold | Advisory data is point-in-time |
| Tests or acceptance skipped | Require explicit passing test, review and acceptance evidence | Evidence producer integrity remains a concern |
| Rollback unprepared | Require rollback plan, runbook and change window | Does not execute or test rollback |
| Malformed evidence object | Type/format checks and fail-closed decision | Integrators must validate provenance of evidence sources |
| Policy bypass through this package | No deployment or external side-effect capability exists | External deployment controller must independently enforce authorization |

The output is a decision record, not a deployment command. Production use requires a separately protected deployment controller that verifies this record and the original evidence.
