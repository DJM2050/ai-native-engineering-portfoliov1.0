# Runbook

Install and validate:

```bash
python -m pip install -e ".[test]"
make qa
```

Run the approval-pending demo (expected decision: BLOCK):

```bash
python -m ai_native_release_admission demo
```

Evaluate the synthetic approved example (expected decision: ALLOW):

```bash
ai-native-release-admission evaluate --evidence examples/approved_release.json --policy configs/default.json --output dist/release-admission.json
```

A blocked decision exits with status 1 and writes the machine-readable blocker report. A successful decision records authorization only. The external deployment controller must independently verify the decision, approval identity, source evidence, target and change window. Never interpret a Project 40 ALLOW result as proof that deployment has occurred.
