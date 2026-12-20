# Runbook

Install and validate:

```bash
python -m pip install -e ".[test]"
make qa
```

Run the approval-pending demo (expected decision: BLOCK):

```bash
python -m ai_native_release_admission demo
```

Evaluate the synthetic identity-bound example (expected decision: ALLOW):

```bash
ai-native-release-admission evaluate --evidence examples/approved_release.json --policy configs/default.json --output dist/release-admission.json
```

A blocked decision exits with status 1 and writes the machine-readable blocker report. A successful decision records authorization only. The external deployment controller must independently verify the original provenance, approval identity claims, policy version, artifact digest, target and change window. Never interpret a Project 40 ALLOW result as proof that deployment has occurred.

## Trusted approval integration

1. Authenticate the approver through the organization's approved identity provider.
2. Verify the token/signature, issuer, audience, expiry and required authentication context in a trusted adapter.
3. Resolve the stable subject and authorization decision from the approval system; do not trust display names or caller-supplied booleans.
4. Bind the approval ID to release ID, candidate SHA-256, source commit and target.
5. Pass only normalized, verified claims to Project 40.
6. Preserve the original signed approval record for independent deployment-controller verification.
