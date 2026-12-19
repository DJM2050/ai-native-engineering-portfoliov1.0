# Threat Model

| Threat | Control | Residual risk |
|---|---|---|
| Dependency omitted from source input | Separate declared, resolved-lockfile and installed-environment modes | Each mode only covers its supplied source or current interpreter |
| Floating dependency silently accepted | Exact-pin policy gate; lockfile mode requires exact versions | Pinning does not prove package safety |
| Malformed lockfile or directive injection | Strict pip-compile syntax; unsupported directives fail closed | Other lockfile formats require separate parsers |
| Downloaded package tampering | Require SHA-256 hashes for every lock entry; verify actual downloaded wheel/sdist bytes | Digest membership does not inspect package metadata or deployed images |
| Malformed SBOM graph | Internal dependency reference validation | Not full CycloneDX schema validation; ancestry is not inferred |
| Known vulnerable package | Blocking pip-audit scans of lockfile and installed environment | Advisory feeds are point-in-time; deployed artifacts need separate scans |
| False license claims | Copy only declared package metadata; no compliance inference | Requires authoritative license intelligence and legal review |
| Unverified attestation JSON supplied to policy gate | Root CI first requires successful gh attestation verify; Project 39 accepts only normalized verification output | The policy module itself does not verify Sigstore/DSSE signatures; callers must preserve CLI exit status and provenance |
| Attestation from wrong repository, branch, workflow, issuer or runner | Exact certificate claim policy for repository, refs/heads/main, workflow URI, GitHub OIDC issuer, push trigger and GitHub-hosted runner | Compromised authorized workflow or GitHub identity remains a trust risk |
| Artifact substituted after attestation | Compare in-toto subject name and SHA-256 against the actual wheel bytes | Does not validate application behavior or deployment environment |
| Missing/forged timestamp evidence | Require a verified Rekor transparency-log timestamp in GitHub CLI output | Depends on GitHub CLI and Sigstore transparency-log trust |
| SBOM/evidence tampering | Canonical SHA-256 digest and Project 38 signing integration | Project 38 key custody/revocation remain external |
