# Runbook

## Validate the project

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_attestation demo
```

## Sign a build artifact

1. Generate test and policy evidence in JSON from trusted CI jobs.
2. Obtain a signing key from an approved secret manager or HSM; do not create or store a production key in this repository.
3. On POSIX systems, restrict any temporary private-key file to mode 0600.
4. Run the `sign` subcommand with the artifact, evidence JSON, key path and output attestation path.
5. Publish the artifact and attestation as an immutable pair.

## Verify before release

1. Retrieve the public key from an independently governed trust registry.
2. Verify the attestation and re-hash the candidate artifact.
3. Reject unknown signers, altered artifacts, failed test results and failed policy checks.
4. Bind the verification result to a separate human approval and protected release process.

This reference CLI does not manage production key custody, rotation, revocation, trusted timestamps, CI identity or deployment. Never store signing keys in this repository or CI logs.
