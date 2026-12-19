# Evaluation Plan

## Objective
Verify that AI-assisted changes cannot progress to release authorization without passing every independent gate and receiving required human approval.

## Test dimensions
- request validation and risk-policy enforcement;
- deterministic stage order;
- typed evidence contracts;
- fail-closed behavior at planning, implementation, test, review and acceptance stages;
- artifact SHA-256 integrity fingerprint;
- explicit approval semantics;
- absence of merge/deployment side effects.

## Acceptance criteria
1. All unit and contract tests pass.
2. Standalone CLI returns a valid JSON trace.
3. The demo ends in `awaiting_approval`.
4. A failed gate returns `blocked` and cannot authorize release.
5. High/critical changes cannot disable human approval.
6. The project validator and CI workflow pass.

## Limitations
Synthetic callbacks do not measure real LLM quality, repository-scale change success, build reproducibility, or production deployment reliability. Those require integration-specific test environments and retained evidence.
