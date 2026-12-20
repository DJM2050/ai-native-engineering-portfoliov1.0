# Security Policy

This reference package evaluates release evidence and emits an authorization decision. It never deploys, merges, publishes or executes candidate artifacts.

Report vulnerabilities through the repository's private security reporting process. Do not include credentials, private keys, production data or confidential attestation bundles in public issues.

The policy trusts upstream verification results only when they come from the expected verified evidence interfaces. It does not replace GitHub CLI Sigstore verification, Project 39 provenance validation, or Project 38 trusted-key verification.

## Approval identity and deployment

Do not trust a caller-provided `verified=true` field. A trusted adapter must validate the identity provider's cryptographic token/signature, issuer, audience, expiry and authorization context before setting normalized verification claims. Project 40 checks those claims and binds approval to the release, artifact digest, source commit and target; it does not perform cryptographic identity verification itself.

The deployment controller must independently verify the original approval and provenance evidence, enforce the protected environment and policy version, and record deployment outcome. An ALLOW decision is not itself a deployment credential.
