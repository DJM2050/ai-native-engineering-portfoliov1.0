# Architecture — Repository Intelligence & Change Impact Analyzer

## Processing model
1. Discover Python source files under an explicit repository root.
2. Exclude common virtual-environment, cache and generated directories.
3. Parse source with Python AST; record syntax/encoding errors without executing files.
4. Resolve repository-local absolute and relative imports against discovered module names.
5. Build module dependencies and reverse dependency edges.
6. Map changed repository-relative paths to modules.
7. Traverse transitive dependents and identify affected test modules.
8. Report unknown paths and impacted modules without inferred test coverage.

## Data flow

```mermaid
flowchart LR
  SRC[Python files] --> AST[AST parser]
  AST --> GRAPH[Local dependency graph]
  CHANGE[Changed paths] --> MAP[Path-to-module map]
  GRAPH --> REV[Reverse dependency closure]
  MAP --> REV
  REV --> TESTS[Affected tests]
  TESTS --> OUT[Impact report + uncovered modules]
```

## Safety
Read-only file access; no source execution, network calls, repository writes or subprocesses. Static analysis has known limitations for dynamic imports and runtime loading.
