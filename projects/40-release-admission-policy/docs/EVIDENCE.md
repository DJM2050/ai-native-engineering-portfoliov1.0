# Evidence

- Package: `ai-native-release-admission-policy` **1.1.0**.
- Standalone CI: [Project 40 run 50569060372](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50569060372).
- Project validation: **PASS**, package/config version **1.1.0**, synthetic examples assert ALLOW and BLOCK.
- Standalone tests: **44/44 passing**.
- Added identity issuer, audience, stable subject, approval ID, release ID, artifact digest, source commit and target binding checks.
- CLI: `demo`, `evaluate`.
- Example `approved_release.json`: synthetic staging authorization with identity-bound approval claims; project validation asserts ALLOW.
- Example `approval_pending.json`: intentionally blocked; project validation asserts BLOCK.
- Output contract: `decision`, `release_authorized`, per-control `checks`, `blockers`, `evidence_summary`, and `deployment_performed=false`.

Maturity: tested reference policy engine. It validates normalized claims from a trusted identity adapter but does not verify raw OIDC/JWT signatures, contact an identity provider, deploy, merge, publish or execute candidate code. The synthetic identity in the example is not a live identity integration.
