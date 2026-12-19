from __future__ import annotations
import json
import tomllib
from pathlib import Path

from ai_native_release_admission.admission import evaluate_release

ROOT = Path(__file__).resolve().parents[1]
config = json.loads((ROOT / "configs/default.json").read_text(encoding="utf-8"))
metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
if config["project_id"] != "40" or config["release"] != metadata["project"]["version"]:
    raise SystemExit("PROJECT_VALIDATION=FAIL metadata/config mismatch")
policy = config
approved = json.loads((ROOT / "examples/approved_release.json").read_text(encoding="utf-8"))
pending = json.loads((ROOT / "examples/approval_pending.json").read_text(encoding="utf-8"))
if not evaluate_release(approved, policy)["release_authorized"]:
    raise SystemExit("PROJECT_VALIDATION=FAIL approved example must produce ALLOW")
if evaluate_release(pending, policy)["release_authorized"]:
    raise SystemExit("PROJECT_VALIDATION=FAIL approval-pending example must produce BLOCK")
print(f"PROJECT_VALIDATION=PASS project=40 version={metadata['project']['version']} examples=ALLOW,BLOCK")
