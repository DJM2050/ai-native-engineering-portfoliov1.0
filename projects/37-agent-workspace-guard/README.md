# 37 — Agent Workspace Guard & Change Staging

A bounded filesystem staging layer for AI-generated software changes. It accepts candidate text files only inside an isolated workspace, applies path and file policies, fingerprints staged content, detects post-stage tampering and requires test files when code changes are staged.

## Security controls

- Repository-relative paths only; reject traversal, absolute paths and ambiguous separators.
- Allowlisted workspace prefixes and source/documentation file extensions.
- Block common credential, key and secret-bearing filenames/extensions.
- Enforce per-file, total-byte and file-count limits.
- Reject symlink paths and resolved paths outside the workspace.
- Detect files modified after their initial staging fingerprint.
- Require at least one test file when code files are staged.
- Never execute candidate code, invoke shell commands, mutate the base repository, merge or deploy.

## Workflow

```mermaid
flowchart TD
  A[Agent candidate file] --> B[Path normalization]
  B --> C{Path and extension allowed?}
  C -->|No| X[Reject]
  C -->|Yes| D[Secret and symlink checks]
  D --> E[File / workspace budget checks]
  E --> F[Write to disposable workspace]
  F --> G[SHA-256 staging manifest]
  G --> H[Validate test evidence and tamper state]
  H -->|Fail| X
  H -->|Pass| I[Candidate workspace report]
  I --> J[Separate test/review/release controls]
```

## Quick start

Python 3.11+:

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_portfolio
```

## API

```python
from ai_native_portfolio.agent_workspace import WorkspaceSession

with WorkspaceSession.temporary() as workspace:
    workspace.stage_file("src/service.py", "def run(): return True")
    workspace.stage_file("tests/test_service.py", "def test_run(): assert True")
    report = workspace.validate()
    assert report.valid
```

## Evidence boundary

This is a tested reference implementation for controlled file staging. It is not an operating-system sandbox and does not safely execute untrusted code. Production use requires a separately isolated runtime, OS/container enforcement, resource quotas, identity controls, secrets isolation, immutable audit logs and security validation.

- [Architecture](docs/ARCHITECTURE.md)
- [Evaluation](docs/EVALUATION.md)
- [Threat model](docs/THREAT_MODEL.md)
- [Runbook](docs/RUNBOOK.md)
- [Project 35 — SDLC Control System](../35-ai-native-sdlc-control-system/)
- [Project 36 — Repository Intelligence](../36-repository-intelligence-change-impact/)
