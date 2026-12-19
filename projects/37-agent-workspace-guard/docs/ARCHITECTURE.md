# Architecture — Agent Workspace Guard

## Components
- **Path validator:** normalizes repository-relative POSIX paths and rejects traversal.
- **Prefix/extension policy:** limits the writable area and accepted text file types.
- **Secret guard:** blocks common credential filenames and private-key/certificate extensions.
- **Workspace budget:** enforces file count, per-file and aggregate byte limits.
- **Symlink guard:** rejects symlink path components and resolved paths outside the workspace.
- **Integrity manifest:** records SHA-256 for staged files and detects post-stage changes.
- **Test evidence gate:** requires a staged test file when code files are changed.

```mermaid
sequenceDiagram
    actor Agent
    participant Guard as Workspace Guard
    participant FS as Disposable Workspace
    participant Gate as Validation Gate
    Agent->>Guard: Stage relative path + text
    Guard->>Guard: Validate path, extension, secrets, symlinks and budgets
    alt Policy rejected
        Guard-->>Agent: Reject with policy error
    else Policy accepted
        Guard->>FS: Write only inside workspace
        Guard-->>Agent: SHA-256 staged-file record
    end
    Agent->>Gate: Validate staged workspace
    Gate->>FS: Re-read staged files
    Gate->>Gate: Check integrity, budgets and test evidence
    Gate-->>Agent: Valid / blocked report
```

The component does not run source, shell commands, tests or deployment actions.
