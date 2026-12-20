# Threat Model

| Threat | Control | Residual risk |
|---|---|---|
| Agent self-approves release | Approver subject must differ from requester and be backed by verified identity evidence | Identity provider and approval adapter remain trusted |
| Forged approval metadata | Require upstream-verified identity issuer, exact audience, stable subject and approval ID | Project 40 does not validate JWT/OIDC signatures; integrator must provide verified claims |
| Approval replay against another release | Bind approval ID to release ID, artifact SHA-256, source commit and target | Approval provider must enforce one-time/expiry semantics |
| Artifact substituted after signing | Candidate digest must equal verified attestation digest | Does not inspect runtime behavior |
| Attestation from another repository/ref/workflow | Require upstream verified provenance and exact repository/ref/signer claims | Upstream verifier and policy source remain trusted |
| Missing or malformed SBOM | Require validated SBOM, passing dependency policy and valid digest | Does not infer license compliance |
| Known vulnerable dependencies | Require successful scan and enforce configured finding threshold | Advisory data is point-in-time |
| Tests or acceptance skipped | Require explicit passing test, review and acceptance evidence | Evidence producer integrity remains a concern |
| Rollback unprepared | Require rollback plan, runbook and change window | Does not execute or test rollback |
| Policy bypass through this package | No deployment or external side-effect capability exists | External deployment controller must independently enforce authorization |

## Approval identity contract

The approval adapter must verify the identity provider's cryptographic token/signature and map the verified claims into `approval.identity_verification`. Required claims are `verified=true`, the policy-pinned issuer and audience, a stable subject matching `approval.approver`, and an approval ID bound to the exact release ID, candidate SHA-256, source commit and deployment target. Project 40 validates these normalized claims; it does **not** validate raw OIDC/JWT signatures or query the identity provider. Never set `verified=true` based only on user-supplied JSON.

The output is a decision record, not a deployment command. Production use requires a separately protected deployment controller to re-verify the original evidence, approval identity, target, policy version and change window.
