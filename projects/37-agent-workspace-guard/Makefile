PYTHON ?= python

.PHONY: test demo validate qa

test:
	PYTHONPATH=src $(PYTHON) -m pytest -q

demo:
	PYTHONPATH=src $(PYTHON) -m ai_native_portfolio

validate:
	$(PYTHON) scripts/validate_project.py

qa: validate test demo
