# Threat Model

| Threat | Control | Residual risk |
|---|---|---|
| Dependency omitted from source input | Explicitly scope output to supplied metadata | Lockfile/environment resolution still required |
| Floating dependency silently accepted | Exact-pin policy gate | Pinning does not prove package safety |
| Malformed SBOM graph | Reference validation | Not full CycloneDX schema validation |
| Malicious package | No package installation/execution | No CVE/reputation scanning |
| False license claims | No inferred license facts | Requires authoritative license metadata |
| SBOM tampering | SHA-256 digest for later attestation | Signature/trust handled by Project 38 |
