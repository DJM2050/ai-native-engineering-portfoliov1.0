import json, os, subprocess, sys
from pathlib import Path

def test_project_cli_returns_waiting_state():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, "-m", "ai_native_portfolio"], cwd=root,
        env={**os.environ, "PYTHONPATH": "src"}, capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["status"] == "awaiting_approval"
    assert payload["approval_required"] is True
    assert payload["release_authorized"] is False
