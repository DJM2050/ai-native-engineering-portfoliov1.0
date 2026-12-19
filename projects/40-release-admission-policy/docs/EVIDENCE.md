# Evidence

- Package: `ai-native-release-admission-policy` 1.0.0.
- Standalone CI: [Project 40 run 50536047869](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50536047869).
- Root CI: [portfolio run 50536047874](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50536047874).
- Standalone tests: **33/33 passing**; root QA executes the same suite.
- CLI: `demo`, `evaluate`.
- Example `approved_release.json`: synthetic staging authorization with complete evidence and independent approval; project validation asserts ALLOW.
- Example `approval_pending.json`: intentionally blocked; project validation asserts BLOCK.
- Root integrated demo: BLOCK while independent human approval is pending.
- Output contract: `decision`, `release_authorized`, `checks`, `blockers`, `evidence_summary`, and `deployment_performed=false`.

Maturity: tested reference policy engine. It does not deploy, merge, publish, execute candidate code or authenticate human approvers independently.
