# Evidence

- Package: `ai-native-release-admission-policy` 1.0.0.
- CLI: `demo`, `evaluate`.
- Test suite: **31 passing tests** covering deterministic allow/block decisions, fail-closed evidence checks, approval separation and CLI exit behavior.
- Example `approval_pending.json`: intentionally blocked because independent human approval is absent.
- Example `approved_release.json`: synthetic staging authorization with complete evidence and independent approval; project validation asserts ALLOW.
- Project validation asserts `approval_pending.json` returns BLOCK.
- Output contract: `decision`, `release_authorized`, `checks`, `blockers`, `evidence_summary`, and `deployment_performed=false`.

Maturity: tested reference policy engine. It does not deploy, merge, publish, execute candidate code or authenticate human approvers independently.
