from pathlib import Path
import json
import tomllib

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md", "pyproject.toml", "project.yaml", "Makefile", "Dockerfile",
    "SECURITY.md", "CONTRIBUTING.md", "configs/default.json", "data/sample.json",
    "docs/ARCHITECTURE.md", "docs/EVALUATION.md", "docs/EVIDENCE.md",
    "docs/THREAT_MODEL.md", "docs/RUNBOOK.md", "src/ai_native_portfolio/sdlc_orchestrator.py",
    "src/ai_native_portfolio/cli.py", "tests/test_sdlc_orchestrator.py",
    "tests/test_project_contract.py", ".github/workflows/ci.yml",
)

def main() -> None:
    missing = [path for path in REQUIRED if not (ROOT / path).exists()]
    if missing:
        raise SystemExit(f"PROJECT_VALIDATION=FAIL missing={missing}")
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    metadata = (ROOT / "project.yaml").read_text(encoding="utf-8")
    config = json.loads((ROOT / "configs/default.json").read_text(encoding="utf-8"))
    release_line = next((line for line in metadata.splitlines() if line.startswith("release:")), "")
    metadata_release = release_line.split(":", 1)[1].strip().replace(chr(34), "").replace(chr(39), "")
    if project["version"] != config["release"] or project["version"] != metadata_release:
        raise SystemExit("PROJECT_VALIDATION=FAIL release metadata mismatch")
    print(f"PROJECT_VALIDATION=PASS project=35 version={project['version']} files={len(REQUIRED)}")

if __name__ == "__main__":
    main()
