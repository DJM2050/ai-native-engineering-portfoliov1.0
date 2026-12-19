# Runbook

## Local execution

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_portfolio
```

## Expected demo outcome
The deterministic demo should return `status: awaiting_approval`, with planning, implementation, automated tests, independent review and acceptance verification all passed.

## Troubleshooting
- Import errors: install the project or set `PYTHONPATH=src`.
- Validation errors: inspect the request contract and ensure at least one acceptance criterion exists.
- Blocked status: inspect the final stage in the trace and the typed gate evidence.
- Awaiting approval: this is expected for the demo; do not fabricate an approval.

## Release boundary
A `release_authorized` result is a decision record only. It is not a Git merge, package publication or deployment.
