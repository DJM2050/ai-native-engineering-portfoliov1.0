import json, os, subprocess, sys
from pathlib import Path

def test_project_cli_reports_valid_workspace():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, "-m", "ai_native_portfolio"], cwd=root,
        env={**os.environ, "PYTHONPATH": "src"}, capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["valid"] is True
    assert payload["file_count"] == 2
    assert payload["test_evidence_present"] is True
