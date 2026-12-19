# Architecture

```mermaid
flowchart LR
  A[Candidate artifact] --> H[SHA-256 subject digest]
  T[Test results] --> P[Canonical evidence payload]
  C[Policy checks] --> P
  M[Materials and provenance] --> P
  H --> P
  P --> S[Ed25519 signer]
  S --> E[Signed attestation envelope]
  E --> V[Verifier + trusted key registry]
  V --> R[Verified evidence result]
  R --> G[Separate release policy gate]
```

The signature covers the complete canonical payload, including subject digest, test results, policy checks, materials, signer identity and timestamp. Verification checks an independently configured trust registry and can optionally re-hash the subject file.
