# Threat Model

## Assets
Candidate source files, workspace boundaries, file manifest and approval-ready change evidence.

## Threats
- path traversal or absolute-path write;
- symlink escape;
- credential or private-key staging;
- workspace resource exhaustion;
- candidate file tampering after validation;
- accidental mutation of the base repository;
- mistaken assumption that staging provides execution isolation.

## Controls
- path allowlists and normalized repository-relative paths;
- blocked secret filenames/extensions;
- symlink and resolved-path checks;
- per-file, total-byte and file-count limits;
- SHA-256 fingerprint and post-stage integrity check;
- disposable workspace support and tests for base-repository isolation;
- no shell, code execution, network, Git mutation or deployment.

## Residual risk
This is application-level file staging, not a kernel/container security boundary. A compromised process with access to the workspace can still bypass application checks. Production execution requires a separate hardened sandbox.
