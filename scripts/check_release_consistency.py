#!/usr/bin/env python3
from __future__ import annotations
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read_toml_version(path: Path) -> str:
    return str(tomllib.loads(path.read_text(encoding="utf-8"))["project"]["version"])

def read_init_version(path: Path):
    if not path.exists():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("__version__") and "=" in line:
            return line.split("=", 1)[1].strip().replace(chr(34), "").replace(chr(39), "")
    return None

def read_project_release(path: Path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("release:"):
            return line.split(":", 1)[1].strip().replace(chr(34), "").replace(chr(39), "")
    return None

def main() -> int:
    release = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    failures = []
    root_pkg = read_toml_version(ROOT / "pyproject.toml")
    root_init = read_init_version(ROOT / "src/ai_native_portfolio/__init__.py")
    if root_pkg != release:
        failures.append(f"root pyproject version {root_pkg!r} != VERSION {release!r}")
    if root_init != release:
        failures.append(f"root __version__ {root_init!r} != VERSION {release!r}")
    projects = sorted((ROOT / "projects").glob("[0-9][0-9]-*"))
    if len(projects) != 38:
        failures.append(f"expected 38 project directories, found {len(projects)}")
    for project in projects:
        try:
            package_version = read_toml_version(project / "pyproject.toml")
        except Exception as exc:
            failures.append(f"{project.name}: invalid pyproject.toml: {exc}")
            continue
        metadata_version = read_project_release(project / "project.yaml")
        if metadata_version != package_version:
            failures.append(f"{project.name}: project.yaml release {metadata_version!r} != package {package_version!r}")
        init_version = read_init_version(project / "src/ai_native_portfolio/__init__.py")
        if init_version is not None and init_version != package_version:
            failures.append(f"{project.name}: __version__ {init_version!r} != package {package_version!r}")
        config = project / "configs/default.json"
        if config.exists():
            try:
                config_version = str(json.loads(config.read_text(encoding="utf-8"))["release"])
            except Exception as exc:
                failures.append(f"{project.name}: invalid configs/default.json: {exc}")
            else:
                if config_version != package_version:
                    failures.append(f"{project.name}: config release {config_version!r} != package {package_version!r}")
    if failures:
        print("RELEASE_CONSISTENCY=FAIL")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"RELEASE_CONSISTENCY=PASS root_version={release} projects={len(projects)} (project package versions validated independently)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
