from __future__ import annotations
import json
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
config = json.loads((ROOT / "configs/default.json").read_text(encoding="utf-8"))
metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
if config["project_id"] != "40" or config["release"] != metadata["project"]["version"]:
    raise SystemExit("PROJECT_VALIDATION=FAIL metadata/config mismatch")
print(f"PROJECT_VALIDATION=PASS project=40 version={metadata['project']['version']}")
