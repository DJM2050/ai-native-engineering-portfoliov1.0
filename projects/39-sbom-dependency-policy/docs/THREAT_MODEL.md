# Threat Model

| Threat | Control | Residual risk |
|---|---|---|
| Dependency omitted from source input | Separate declared, lockfile and installed-environment modes | Each mode only covers its supplied source or current interpreter |
| Floating dependency silently accepted | Exact-pin policy gate; lockfile mode requires exact versions | Pinning does not prove package safety |
| Malformed lockfile or directive injection | Strict pip-compile syntax; unsupported directives fail closed | Other lockfile formats require separate parsers |
| Artifact hash tampering | SHA-256 hashes retained in CycloneDX components | Generator records hashes; it does not fetch and verify artifact bytes |
| Malformed SBOM graph | Internal dependency reference validation | Not full CycloneDX schema validation; ancestry is not inferred |
| Known vulnerable package | Blocking pip-audit scans of lockfile and installed environment | Advisory feeds are point-in-time; deployed artifacts need separate scans |
| False license claims | Copy only declared package metadata; no compliance inference | Requires authoritative license intelligence and legal review |
| SBOM tampering | Canonical SHA-256 digest for later attestation | Signature and trust handled by Project 38 |
