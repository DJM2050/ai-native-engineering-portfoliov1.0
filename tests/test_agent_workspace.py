from pathlib import Path

import pytest

from ai_native_portfolio.agent_workspace import WorkspacePolicy, WorkspacePolicyError, WorkspaceSession


def test_valid_code_and_test_changes_produce_manifest(tmp_path):
    workspace = WorkspaceSession(tmp_path / "workspace")
    workspace.stage_file("src/service.py", "def run(): return True\n")
    workspace.stage_file("tests/test_service.py", "def test_run(): assert True\n")
    report = workspace.validate()
    assert report.valid
    assert report.file_count == 2
    assert report.test_evidence_present
    assert len(report.manifest[0].sha256) == 64


def test_code_without_tests_is_blocked(tmp_path):
    workspace = WorkspaceSession(tmp_path / "workspace")
    workspace.stage_file("src/service.py", "def run(): return True\n")
    report = workspace.validate()
    assert not report.valid
    assert "Code changes require at least one staged test file" in report.violations


@pytest.mark.parametrize("path", ["../outside.py", "/tmp/outside.py", "src/../../outside.py", "src\\outside.py"])
def test_path_traversal_and_ambiguous_separators_are_rejected(tmp_path, path):
    workspace = WorkspaceSession(tmp_path / "workspace")
    with pytest.raises(WorkspacePolicyError):
        workspace.stage_file(path, "safe")


@pytest.mark.parametrize("path", ["src/.env", "src/.env.production", "configs/credentials.json", "src/private.pem", "src/id_rsa"])
def test_secret_bearing_files_are_rejected(tmp_path, path):
    workspace = WorkspaceSession(tmp_path / "workspace")
    with pytest.raises(WorkspacePolicyError):
        workspace.stage_file(path, "secret")


def test_disallowed_extension_is_rejected(tmp_path):
    workspace = WorkspaceSession(tmp_path / "workspace")
    with pytest.raises(WorkspacePolicyError, match="extension"):
        workspace.stage_file("src/archive.zip", "binary")


def test_allowed_prefix_is_enforced(tmp_path):
    workspace = WorkspaceSession(tmp_path / "workspace")
    with pytest.raises(WorkspacePolicyError, match="prefixes"):
        workspace.stage_file("deploy/production.yaml", "unsafe")


def test_file_and_total_size_limits_are_enforced(tmp_path):
    policy = WorkspacePolicy(max_file_bytes=8, max_total_bytes=10)
    workspace = WorkspaceSession(tmp_path / "workspace", policy)
    with pytest.raises(WorkspacePolicyError, match="max_file_bytes"):
        workspace.stage_file("docs/large.md", "012345678")
    workspace.stage_file("docs/a.md", "123456")
    with pytest.raises(WorkspacePolicyError, match="max_total_bytes"):
        workspace.stage_file("docs/b.md", "12345")


def test_max_file_count_is_enforced(tmp_path):
    workspace = WorkspaceSession(tmp_path / "workspace", WorkspacePolicy(max_files=1))
    workspace.stage_file("docs/a.md", "a")
    with pytest.raises(WorkspacePolicyError, match="max_files"):
        workspace.stage_file("docs/b.md", "b")


def test_overwrite_updates_size_accounting(tmp_path):
    workspace = WorkspaceSession(tmp_path / "workspace", WorkspacePolicy(max_total_bytes=5))
    workspace.stage_file("docs/a.md", "1234")
    workspace.stage_file("docs/a.md", "12")
    workspace.stage_file("docs/b.md", "345")
    assert workspace.validate().total_bytes == 5


def test_post_stage_tampering_is_detected(tmp_path):
    workspace = WorkspaceSession(tmp_path / "workspace")
    workspace.stage_file("docs/plan.md", "approved")
    (workspace.root / "docs" / "plan.md").write_text("changed", encoding="utf-8")
    report = workspace.validate()
    assert not report.valid
    assert any("changed after staging" in item for item in report.violations)


def test_base_repository_is_not_modified(tmp_path):
    base = tmp_path / "base"
    base.mkdir()
    original = base / "service.py"
    original.write_text("original", encoding="utf-8")
    workspace = WorkspaceSession(tmp_path / "workspace")
    workspace.stage_file("src/service.py", "candidate")
    assert original.read_text(encoding="utf-8") == "original"


def test_temporary_workspace_is_cleaned_up():
    workspace = WorkspaceSession.temporary()
    root = workspace.root
    assert root.exists()
    workspace.close()
    assert not root.exists()
    with pytest.raises(RuntimeError, match="closed"):
        workspace.stage_file("docs/a.md", "no")


def test_symlink_escape_is_rejected_when_supported(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    workspace_root = tmp_path / "workspace"
    workspace_root.mkdir()
    link = workspace_root / "src"
    try:
        link.symlink_to(outside, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not supported in this environment")
    workspace = WorkspaceSession(workspace_root)
    with pytest.raises(WorkspacePolicyError, match="Symlink"):
        workspace.stage_file("src/escape.py", "not allowed")


def test_root_cli_exposes_agent_workspace_demo():
    from ai_native_portfolio.cli import demo
    result = demo("agent-workspace")
    assert result["valid"] is True
    assert result["file_count"] == 2
    assert result["test_evidence_present"] is True
