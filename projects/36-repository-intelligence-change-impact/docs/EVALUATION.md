# Evaluation Plan

## Acceptance tests
- Resolve local absolute and relative imports.
- Traverse direct and transitive reverse dependencies.
- Identify tests importing impacted modules.
- Report impacted modules without mapped tests.
- Reject absolute and parent-traversal paths.
- Exclude virtual environments and common generated folders.
- Report syntax errors without aborting the entire scan.
- Keep output deterministic and sorted.

## Limitations
Affected tests are inferred from static import relationships, not executed tests or measured coverage. Dynamic imports, reflection, generated modules and non-Python languages are outside the current model.
