# Runbook

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_portfolio
```

The CLI stages synthetic source and test files in a temporary directory, validates them and cleans the temporary workspace on exit.

Use `WorkspaceSession.temporary()` for a disposable staging directory. If using a caller-managed directory, keep it separate from the base repository and apply an explicit retention/cleanup policy. Do not run candidate files from this project.
