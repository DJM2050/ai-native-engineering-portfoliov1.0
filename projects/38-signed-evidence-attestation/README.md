# Project 38 — Signed Evidence Bundle & Release Attestation

A reference implementation for binding a candidate artifact to test results, policy checks, materials and an Ed25519 signer. Verification requires an independently configured trusted public key; the embedded public key is not trusted by itself.

## Quick start

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_attestation
```

## Security properties

- Canonical JSON serialization before signing.
- SHA-256 subject digest and declared materials.
- Ed25519 signatures with signer key identifiers.
- Trust-on-first-use is deliberately not implemented; callers supply a trusted key registry.
- Fail-closed verification for unknown keys, malformed payloads, altered evidence and altered subjects.
- No private key persistence, key generation for production, repository writes, merge or deployment.

## Maturity

Tested reference prototype. The demo creates an ephemeral key only for demonstration. Production use requires managed key custody, identity lifecycle, revocation, timestamping and CI provenance controls.
