.PHONY: test qa demo report

test:
	PYTHONPATH=src pytest -q

qa:
	bash scripts/qa.sh

report:
	PYTHONPATH=src python scripts/generate_report.py

demo:
	@for d in quality-harness code-review-sentinel self-healing eval-lab context-memory finops-router control-plane secure-tool-gateway incident-copilot legacy-refactor; do \
		echo "=== $$d ==="; PYTHONPATH=src python -m ai_native_portfolio.cli $$d; \
	done
