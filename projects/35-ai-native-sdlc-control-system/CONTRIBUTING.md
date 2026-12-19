# Contributing

1. Keep the orchestration core deterministic and side-effect-free.
2. Add tests for every new state transition, gate failure and policy boundary.
3. Preserve explicit separation between agent-generated output and human approval.
4. Do not add repository write, shell execution, merge or deployment behavior to this core.
5. Run `make qa` and document the evidence maturity accurately.
