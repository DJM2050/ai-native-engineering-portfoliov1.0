# Runbook

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_attestation
```

For production evaluation, obtain public keys from a separately governed trust registry, protect private keys with a managed signing service or HSM, bind attestations to immutable CI run identities, implement key rotation/revocation and timestamp/expiry policy, then integrate verification into a protected release gate. Do not store signing keys in this repository or CI logs.
