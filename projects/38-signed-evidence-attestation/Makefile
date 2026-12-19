PYTHON ?= python

.PHONY: test demo validate qa

test:
	$(PYTHON) -m pytest -q

demo:
	$(PYTHON) -m ai_native_attestation

validate:
	$(PYTHON) scripts/validate_project.py

qa: validate test demo
