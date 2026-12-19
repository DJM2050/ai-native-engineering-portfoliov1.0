# Evaluation Plan

- Reject absolute, parent-traversal and ambiguous backslash paths.
- Reject files outside allowed prefixes and unsupported extensions.
- Reject credential-like names and private-key/certificate extensions.
- Enforce file-count, per-file and aggregate byte budgets.
- Reject symlink traversal.
- Detect post-stage tampering through SHA-256 comparison.
- Require tests when source code is staged.
- Verify temporary workspace cleanup and base-repository non-mutation.
