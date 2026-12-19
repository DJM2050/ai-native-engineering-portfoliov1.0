import json, os, subprocess, sys
from pathlib import Path

def test_project_cli_returns_change_impact():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, "-m", "ai_native_portfolio"], cwd=root,
        env={**os.environ, "PYTHONPATH": "src"}, capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["changed_modules"] == ["service"]
    assert payload["affected_tests"] == ["tests.test_api"]
