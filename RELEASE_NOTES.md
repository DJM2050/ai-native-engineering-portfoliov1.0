# v2.4.0 — Repository Intelligence & Change Impact

- Added Project 36: Repository Intelligence & Change Impact Analyzer.
- Added read-only Python AST scanning, repository-local import graph construction, transitive reverse-dependency traversal and inferred affected-test mapping.
- Added uncovered impacted module, unknown path and parse-error reporting.
- Added path traversal protection and exclusions for common generated/cache directories.
- Added standalone package, CLI, tests, threat model, evaluation plan, runbook and independent CI.
- Integrated the repository intelligence demo and tests into the root QA gate.
- Expanded the portfolio to 36 project packages and added release-aware validation for independent project package versions.
- The analyzer does not execute source code, modify repositories or claim runtime test coverage.

# v2.3.0 — AI-Native Engineering Specialization

- Repositioned this repository as an active specialist track for AI-native software engineering and autonomous SDLC.
- Added Project 35: AI-Native SDLC Control System with typed test/review/verification gates, fail-closed promotion, artifact SHA-256 fingerprinting and explicit human release approval.
- Added standalone package, CLI, project validator, tests, threat model, evaluation plan, runbook and independent CI for Project 35.
- Integrated the Project 35 demo and tests into the root package.
- Updated project-layout and release-consistency validation for 35 project packages and independent project release versions.
- Clarified boundaries with the broader BARI Technologies AI/ML and Agentic Engineering Portfolio.
- No automatic repository mutation, merge, package publication or deployment capability is included in the new SDLC core.

