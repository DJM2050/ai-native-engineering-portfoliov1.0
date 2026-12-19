# Architecture

```mermaid
flowchart TD
  D[Declared dependencies] --> P[Requirement parser]
  L[Resolved pip-compile lock] --> P
  P --> S[CycloneDX 1.5 SBOM]
  L --> H[Exact pins + SHA-256 hashes]
  L --> DL[Hash-verified package download]
  H --> AV[Downloaded artifact verifier]
  DL --> AV
  E[Installed Python environment] --> I[Environment inventory]
  I --> ES[Environment SBOM]
  S --> SP[SBOM structure + dependency policy]
  ES --> SP
  AV --> G[Supply-chain integrity gate]
  L --> LA[pip-audit lock scan]
  E --> EA[pip-audit environment scan]
  LA --> G
  EA --> G
  W[Built portfolio wheel] --> GH[GitHub gh attestation verify]
  GH --> PV[Project 39 provenance policy]
  POL[Repository/workflow/ref/OIDC policy] --> PV
  PV --> G
  SP --> G
  S --> D1[Canonical SBOM digest]
  D1 --> P38[Project 38 signed materials]
```

## Data and trust boundaries

- Declared-dependency mode records supplied constraints; it does not resolve packages.
- Lockfile mode accepts strict pip-compile-style exact pins, optional SHA-256 hashes and environment markers. The flat lock format does not encode a complete dependency graph; ancestry is marked not asserted.
- Installed-environment mode inventories distributions visible to the current interpreter. It does not prove project dependency ancestry or deployed-artifact contents.
- Artifact verification streams downloaded wheel/source bytes and checks digest membership against the lockfile. It does not inspect package metadata or attest to separately deployed files.
- Both resolved-lockfile and installed-environment pip-audit scans are blocking CI gates; findings are point-in-time advisory data.
- GitHub CLI performs Sigstore/DSSE attestation verification. The Project 39 provenance policy gate consumes the CLI's verified JSON and independently checks the certificate claims, repository, main ref, workflow identity, OIDC issuer, hosted-runner claim, source commit, SLSA predicate, subject digest and Rekor timestamp. The policy module does not implement cryptographic signature verification itself.
- The provenance gate does not authorize deployment or prove that signed source code is safe. A compromised authorized workflow can still attest an unsafe build.
- License metadata is copied only when published by distributions; no compliance conclusion is inferred.
