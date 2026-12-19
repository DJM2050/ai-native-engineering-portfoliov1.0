# Threat Model

## Assets
Repository source paths, module names, import relationships and change-impact reports.

## Threats
- path traversal to files outside the approved root;
- symlink escape;
- accidental scanning of virtual environments, caches or generated files;
- source execution during analysis;
- misleading test-impact claims where static imports do not reflect runtime behavior.

## Controls
- repository-relative changed paths only;
- resolved file paths must remain inside the selected root;
- read-only AST parsing, no `exec`, shell, network or write operations;
- excluded directory list;
- syntax errors surfaced as findings;
- explicit distinction between affected-test inference and actual test coverage.

## Residual risk
Static imports do not reveal runtime plugin loading, reflection, dynamically generated modules or all test-to-code relationships.
