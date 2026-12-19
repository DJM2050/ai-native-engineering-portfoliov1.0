#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH="${PYTHONPATH:-}:src"
python -m compileall -q src
python -m pip install -e . --no-build-isolation >/tmp/bari_portfolio_install.log
python -m pip install -e projects/40-release-admission-policy --no-build-isolation
pytest --cov=ai_native_portfolio --cov-report=json:reports/coverage.json -q
PYTHONPATH="projects/38-signed-evidence-attestation/src:src" python -m pytest -o addopts= -q projects/38-signed-evidence-attestation/tests | tee reports/project-38-tests.txt
PYTHONPATH="projects/39-sbom-dependency-policy/src:src" python -m pytest -o addopts= -q projects/39-sbom-dependency-policy/tests | tee reports/project-39-tests.txt
python projects/40-release-admission-policy/scripts/validate_project.py
PYTHONPATH="projects/40-release-admission-policy/src:src" python -m pytest -o addopts= -q projects/40-release-admission-policy/tests | tee reports/project-40-tests.txt
# generate_report executes every registered demo and fails if any demo fails.
python scripts/generate_report.py
python scripts/public_safe_scan.py
python scripts/secret_hygiene_scan.py
python scripts/validate_yaml.py
python scripts/check_release_consistency.py
python scripts/check_project_layout.py
PYTHONPATH=src python -m ai_native_portfolio.cli production-readiness >/tmp/bari_production_readiness.json
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git diff --check
fi
echo "PACKAGE_INSTALL=PASS"
echo "PRODUCTION_ARTIFACT_READINESS=PASS"
echo "QA_GATE=PASS"
