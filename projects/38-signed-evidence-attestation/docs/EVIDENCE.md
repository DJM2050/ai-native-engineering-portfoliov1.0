# Evidence

- Source: `src/ai_native_attestation/attestation.py`
- Tests: `tests/test_attestation.py` and `tests/test_cli.py`
- Demo: `python -m ai_native_attestation`
- CI: standalone Project 38 workflow.
- Synthetic demo creates an ephemeral Ed25519 key and does not persist the private key.

Maturity: tested reference prototype after CI passes. No production key custody, trusted timestamp, revocation or deployment integration is claimed.
