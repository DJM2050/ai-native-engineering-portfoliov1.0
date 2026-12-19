from pathlib import Path
import json, tomllib
ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ("README.md","pyproject.toml","project.yaml","Makefile","Dockerfile","SECURITY.md","CONTRIBUTING.md","configs/default.json","examples/requirements.txt","docs/ARCHITECTURE.md","docs/EVALUATION.md","docs/EVIDENCE.md","docs/THREAT_MODEL.md","docs/RUNBOOK.md","src/ai_native_sbom/sbom.py","src/ai_native_sbom/__main__.py","tests/test_sbom.py","tests/test_cli.py",".github/workflows/ci.yml")
def main():
    missing = [p for p in REQUIRED if not (ROOT/p).exists()]
    if missing: raise SystemExit(f"PROJECT_VALIDATION=FAIL missing={missing}")
    version = tomllib.loads((ROOT/"pyproject.toml").read_text())["project"]["version"]
    config = json.loads((ROOT/"configs/default.json").read_text())
    line = next(x for x in (ROOT/"project.yaml").read_text().splitlines() if x.startswith("release:"))
    release = line.split(":",1)[1].strip().replace(chr(34),"").replace(chr(39),"")
    if version != release or version != config["release"]: raise SystemExit("PROJECT_VALIDATION=FAIL release mismatch")
    print(f"PROJECT_VALIDATION=PASS project=39 version={version} files={len(REQUIRED)}")
if __name__ == "__main__": main()
