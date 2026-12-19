from pathlib import Path

import pytest

from ai_native_portfolio.repo_intelligence import RepositoryAnalyzer


def build_repo(tmp_path: Path) -> Path:
    (tmp_path / "service.py").write_text("def calculate(x): return x + 1\n", encoding="utf-8")
    (tmp_path / "api.py").write_text("from service import calculate\ndef handle(x): return calculate(x)\n", encoding="utf-8")
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_api.py").write_text("from api import handle\ndef test_handle(): assert handle(1) == 2\n", encoding="utf-8")
    return tmp_path


def test_scan_builds_local_dependency_graph(tmp_path):
    snapshot = RepositoryAnalyzer(build_repo(tmp_path)).scan()
    assert snapshot.dependencies["api"] == ("service",)
    assert snapshot.dependencies["tests.test_api"] == ("api",)


def test_changed_module_finds_transitive_dependents_and_tests(tmp_path):
    snapshot = RepositoryAnalyzer(build_repo(tmp_path)).scan()
    impact = snapshot.analyze_changes(["service.py"])
    assert impact.changed_modules == ("service",)
    assert set(impact.impacted_modules) == {"service", "api", "tests.test_api"}
    assert impact.affected_tests == ("tests.test_api",)


def test_unknown_non_python_path_is_reported(tmp_path):
    snapshot = RepositoryAnalyzer(build_repo(tmp_path)).scan()
    impact = snapshot.analyze_changes(["README.md"])
    assert impact.unknown_paths == ("README.md",)
    assert impact.changed_modules == ()


def test_path_traversal_is_rejected(tmp_path):
    snapshot = RepositoryAnalyzer(build_repo(tmp_path)).scan()
    with pytest.raises(ValueError, match="repository-relative"):
        snapshot.analyze_changes(["../outside.py"])


def test_excluded_virtual_environment_is_not_indexed(tmp_path):
    root = build_repo(tmp_path)
    ignored = root / ".venv" / "lib"
    ignored.mkdir(parents=True)
    (ignored / "noise.py").write_text("secret = True\n", encoding="utf-8")
    snapshot = RepositoryAnalyzer(root).scan()
    assert all(".venv" not in path for path in snapshot.path_to_module)


def test_parse_error_is_reported_without_crashing(tmp_path):
    root = build_repo(tmp_path)
    (root / "broken.py").write_text("def invalid(:\n", encoding="utf-8")
    snapshot = RepositoryAnalyzer(root).scan()
    assert any("broken.py: SyntaxError" in error for error in snapshot.parse_errors)


def test_test_mapping_is_distinct_from_production_modules(tmp_path):
    snapshot = RepositoryAnalyzer(build_repo(tmp_path)).scan()
    assert snapshot.test_modules == ("tests.test_api",)


def test_uncovered_impacted_modules_are_reported(tmp_path):
    root = tmp_path
    (root / "orphan.py").write_text("def run(): return True\n", encoding="utf-8")
    snapshot = RepositoryAnalyzer(root).scan()
    impact = snapshot.analyze_changes(["orphan.py"])
    assert impact.uncovered_modules == ("orphan",)


def test_absolute_paths_are_rejected(tmp_path):
    snapshot = RepositoryAnalyzer(build_repo(tmp_path)).scan()
    with pytest.raises(ValueError, match="repository-relative"):
        snapshot.analyze_changes([str(tmp_path / "service.py")])


def test_root_cli_exposes_repository_intelligence_demo():
    from ai_native_portfolio.cli import demo
    result = demo("repo-intelligence")
    assert result["changed_modules"] == ("service",)
    assert result["affected_tests"] == ("tests.test_api",)
    assert result["uncovered_modules"] == ()



def test_project_subtrees_are_namespaced_in_monorepo_scan(tmp_path):
    package = tmp_path / "projects" / "01-example" / "src" / "ai_native_portfolio"
    package.mkdir(parents=True)
    (package / "module.py").write_text("def run(): return True" + chr(10), encoding="utf-8")
    tests = tmp_path / "projects" / "01-example" / "tests"
    tests.mkdir(parents=True)
    test_source = "from ai_native_portfolio.module import run" + chr(10)
    test_source += "def test_run(): assert run()" + chr(10)
    (tests / "test_module.py").write_text(test_source, encoding="utf-8")
    snapshot = RepositoryAnalyzer(tmp_path).scan()
    assert snapshot.dependencies["project_01_example.tests.test_module"] == (
        "project_01_example.ai_native_portfolio.module",
    )
    impact = snapshot.analyze_changes(["projects/01-example/src/ai_native_portfolio/module.py"])
    assert "project_01_example.tests.test_module" in impact.affected_tests
