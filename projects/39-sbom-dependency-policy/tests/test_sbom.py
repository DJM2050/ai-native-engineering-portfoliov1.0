import copy
import json
import pytest
from ai_native_sbom.sbom import SBOMError, build_sbom, evaluate_policy, parse_requirement, read_requirements, sbom_digest, validate_sbom

def test_exact_requirement_parses_normalized_package_and_version():
    assert parse_requirement("My_Package==1.2.3") == {"name": "my-package", "version": "1.2.3", "constraint": "==1.2.3"}

def test_unpinned_requirement_is_explicit():
    item = parse_requirement("requests>=2.30")
    assert item["version"] is None
    assert item["constraint"] == ">=2.30"

def test_nested_requirements_are_rejected():
    with pytest.raises(SBOMError):
        parse_requirement("-r base.txt")

def test_cyclonedx_sbom_is_valid_and_deterministic():
    root = {"name": "sample-app", "version": "1.0.0"}
    deps = [parse_requirement("pytest==9.2.0"), parse_requirement("cryptography==46.0.7")]
    first = build_sbom(root, deps, timestamp="2026-12-19T00:00:00Z")
    second = build_sbom(root, deps, timestamp="2026-12-19T00:00:00Z")
    assert validate_sbom(first)["valid"]
    assert first["serialNumber"] == second["serialNumber"]
    assert sbom_digest(first) == sbom_digest(second)
    assert first["specVersion"] == "1.5"

def test_duplicate_dependencies_are_collapsed():
    bom = build_sbom({"name": "app", "version": "1"}, [parse_requirement("pytest==9"), parse_requirement("pytest==9")])
    assert len(bom["components"]) == 1

def test_unpinned_dependency_fails_default_policy():
    bom = build_sbom({"name": "app", "version": "1"}, [parse_requirement("pytest>=8")])
    result = evaluate_policy(bom)
    assert not result["passed"]
    assert "not exactly pinned" in result["violations"][0]

def test_denied_package_fails_policy():
    bom = build_sbom({"name": "app", "version": "1"}, [parse_requirement("bad-lib==1.0")])
    assert not evaluate_policy(bom, denied_packages=("bad_lib",))["passed"]

def test_unknown_dependency_reference_is_rejected():
    bom = build_sbom({"name": "app", "version": "1"}, [parse_requirement("pytest==9")])
    altered = copy.deepcopy(bom)
    altered["dependencies"][0]["dependsOn"].append("pkg:pypi/unknown@1")
    assert not validate_sbom(altered)["valid"]

def test_requirements_file_reader(tmp_path):
    path = tmp_path / "requirements.txt"
    path.write_text("# fixture\npytest==9.2.0\nrequests>=2.0\n")
    assert len(read_requirements(path)) == 2


def test_conflicting_duplicate_dependency_declarations_are_rejected():
    with pytest.raises(SBOMError, match="Conflicting dependency"):
        build_sbom({"name": "app", "version": "1"}, [
            parse_requirement("pytest==8.0"),
            parse_requirement("pytest==9.0"),
        ])


def test_pyproject_reader_includes_base_and_optional_dependencies(tmp_path):
    from ai_native_sbom.sbom import read_pyproject
    path = tmp_path / "pyproject.toml"
    path.write_text(
        '[project]\nname = "demo_app"\nversion = "1.2.0"\ndependencies = ["requests==2.32.0"]\n'
        '[project.optional-dependencies]\ntest = ["pytest==9.2.0"]\n',
        encoding="utf-8",
    )
    root, dependencies = read_pyproject(path)
    assert root == {"name": "demo_app", "version": "1.2.0"}
    assert {item["name"] for item in dependencies} == {"requests", "pytest"}
