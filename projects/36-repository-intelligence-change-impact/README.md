# 36 — Repository Intelligence & Change Impact Analyzer

A deterministic Python repository analyzer that builds a local import dependency graph and estimates which modules and tests are affected by a proposed change.

## Engineering capabilities

- Parse Python modules with the standard-library AST parser.
- Resolve local absolute and relative imports against discovered repository modules.
- Build a dependency graph and reverse dependency map.
- Trace direct and transitive dependents of changed files.
- Identify affected tests, uncovered impacted modules, unknown paths and syntax errors.
- Reject absolute paths and parent-directory traversal in change inputs.
- Exclude common virtual environments, caches and generated directories.

## Architecture

```mermaid
flowchart TD
    A[Repository root] --> B[Python source discovery]
    B --> C[AST parsing]
    C --> D[Local import resolution]
    D --> E[Dependency graph]
    F[Changed file list] --> G[Path validation]
    G --> H[Changed module mapping]
    E --> I[Reverse dependency traversal]
    H --> I
    I --> J[Impacted module set]
    J --> K[Test impact mapping]
    K --> L[Uncovered module report]
    L --> M[Structured change-impact evidence]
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
from ai_native_portfolio.repo_intelligence import RepositoryAnalyzer

snapshot = RepositoryAnalyzer(".").scan()
impact = snapshot.analyze_changes(["src/service.py"])
print(impact.to_dict())
```

## Scope and limitations

- Python source only; this is not a multi-language compiler or full semantic analyzer.
- Dynamic imports, reflection, runtime plugin loading and generated code may not be represented in the static graph.
- Import relationships are repository-local; external package dependencies are intentionally excluded.
- Affected tests are inferred from imports, not measured code coverage or runtime execution.
- The analyzer reads source files only. It does not execute repository code, call models, access networks or modify files.

This is a deterministic engineering intelligence component that can supply context to Project 35's planning and verification adapters. It is a tested reference prototype, not a production code intelligence service.

- [Architecture](docs/ARCHITECTURE.md)
- [Evaluation](docs/EVALUATION.md)
- [Threat model](docs/THREAT_MODEL.md)
- [Runbook](docs/RUNBOOK.md)
- [Project 37 — Agent Workspace Guard & Change Staging](../37-agent-workspace-guard/)\n- [Project index](../../PROJECTS.md)
- [AI-Native SDLC Control System](../35-ai-native-sdlc-control-system/)
