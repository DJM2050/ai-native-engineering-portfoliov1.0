# Project 38 — Signed Evidence Bundle & Release Attestation

Binds a candidate artifact digest to test results, policy checks, materials and an Ed25519 signer. Verification requires a separately configured trusted public key; the key embedded in an envelope is never trusted by itself.

## Quick start

```bash
pip install -e ".[test]"
make qa
python -m ai_native_attestation demo
```

## Sign a candidate

Prepare an evidence JSON file with `test_results`, `policy_checks` and `materials`. Keep the private key outside the repository and restrict POSIX permissions to owner-only:

```bash
chmod 600 /secure/path/signing-key.pem
python -m ai_native_attestation sign \
  --subject dist/package.whl \
  --evidence reports/evidence.json \
  --private-key /secure/path/signing-key.pem \
  --output dist/package.attestation.json
```

## Verify independently

Provision the trusted public key through a separate secure channel, then run:

```bash
python -m ai_native_attestation verify \
  --subject dist/package.whl \
  --attestation dist/package.attestation.json \
  --trusted-public-key /secure/trust/release-signing.pub
```

The verifier recomputes the candidate digest and checks the signature and evidence statuses. An embedded key is not a trust anchor.

## Security properties and limitations

- Canonical JSON serialization, SHA-256 subject digest and Ed25519 signatures.
- Explicit trusted-key registry semantics; no trust-on-first-use.
- Fail-closed verification for unknown keys, malformed payloads, altered evidence, changed subjects and failed test/policy results.
- CLI refuses symlinked or group/world-readable private-key files on POSIX.
- Demo uses an ephemeral key; it does not persist the private key.
- No managed key custody, key rotation/revocation, trusted timestamping, CI identity attestation, merge or deployment.

Maturity: tested reference prototype. Production use requires managed signing service/HSM, independently governed trust registry, key lifecycle, trusted timestamps and protected release integration.
