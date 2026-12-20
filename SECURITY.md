# Security Policy

Do not open public issues containing credentials, tokens, private datasets, customer information, or exploitable details that are not already public.

For a suspected vulnerability, provide the affected component, reproducible conditions, impact, and a minimal proof of concept through a private GitHub security advisory when available. Rotate any exposed credential immediately; removing it from the latest commit is not sufficient if it exists in Git history.

This repository is a reference portfolio. Production deployment requires environment-specific threat modelling, identity, secret management, network policy, dependency review, observability, load testing, backup/restore validation, and incident-response procedures.

## CI identity and permission boundaries

The root workflow keeps ordinary build and test execution in a job with `contents: read` only. Checkout uses `persist-credentials: false`. OIDC token issuance and artifact-attestation write permissions are confined to a dependent job that runs only for pushes to `main`, after the QA/build job succeeds. The attestation job downloads the built wheel as an artifact and signs/verifies that wheel; pull-request code does not execute in the attestation-capable job.

This reduces credential exposure but does not replace branch protection, required reviews, environment protection rules, trusted runner controls or independent verification by the deployment platform.

## Human approval identity

Project 40 accepts normalized identity claims only after a trusted upstream adapter has cryptographically verified the identity provider's token/signature, issuer, audience, expiry and authorization context. The policy pins the issuer and audience; the admission engine binds the stable subject and approval ID to the release, artifact digest, source commit and target. A caller-supplied `verified=true` is not proof of identity. The deployment controller must independently verify the original approval record and enforce protected-environment controls.
