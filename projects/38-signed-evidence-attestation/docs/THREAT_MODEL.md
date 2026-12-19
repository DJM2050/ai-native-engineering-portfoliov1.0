# Threat Model

| Threat | Control | Residual risk |
|---|---|---|
| Evidence altered after signing | Ed25519 signature over canonical payload | Trust registry compromise |
| Candidate artifact replaced | SHA-256 digest recheck | Hash proves integrity, not artifact safety |
| Attacker embeds own public key | Explicit trusted-key registry required | Trust onboarding remains external |
| Failed tests presented as passing | Fail-closed evidence status validation | Test runner honesty and provenance remain external |
| Private key leaked | No private-key persistence in demo | Production custody is out of scope |
| Replay or stale attestation | Timestamp included in signed payload | Trusted timestamp, expiry and revocation are not implemented |
| Malicious evidence source | Evidence is signed but not independently proven by this library | CI identity and provenance verification required |
