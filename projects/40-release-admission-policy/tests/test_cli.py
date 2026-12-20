import json

import pytest

from ai_native_release_admission.cli import main


def evidence(approved=False):
    return {
        "release_id": "RLS-CLI",
        "requested_by": "agent",
        "target": "production",
        "candidate": {"artifact_name": "service.whl", "sha256": "a" * 64, "source_commit": "b" * 40},
        "attestation": {
            "verified": True, "artifact_sha256": "a" * 64, "source_commit": "b" * 40,
            "repository": "owner/repo", "source_ref": "refs/heads/main", "signer_workflow": "ci.yml",
        },
        "sbom": {"validated": True, "policy_passed": True, "sha256": "c" * 64},
        "vulnerabilities": {"scan_passed": True, "findings": 0},
        "quality": {"tests_passed": True, "review_passed": True, "acceptance_passed": True},
        "approval": {
            "approved": approved,
            "approver": "oidc|workforce|release-manager" if approved else None,
            "approval_ref": "CHG-123" if approved else None,
            "approved_at": "2026-12-19T20:00:00Z" if approved else None,
            "identity_verification": ({
                "verified": True,
                "issuer": "https://identity.example.org/approvals",
                "audience": "ai-native-release-admission",
                "subject": "oidc|workforce|release-manager",
                "approval_id": "CHG-123",
                "release_id": "RLS-CLI",
                "artifact_sha256": "a" * 64,
                "source_commit": "b" * 40,
                "target": "production",
            } if approved else {}),
        },
        "operations": {"rollback_plan": True, "runbook": True, "change_window": True},
    }


def test_demo_returns_blocked_decision_without_human_approval(capsys):
    main(["demo"])
    result = json.loads(capsys.readouterr().out)
    assert result["decision"] == "BLOCK"
    assert result["release_authorized"] is False
    assert result["deployment_performed"] is False


def test_evaluate_cli_writes_authorized_decision(tmp_path, capsys):
    evidence_path = tmp_path / "evidence.json"
    policy_path = tmp_path / "policy.json"
    output = tmp_path / "release-admission.json"
    evidence_path.write_text(json.dumps(evidence(approved=True)), encoding="utf-8")
    policy_path.write_text(json.dumps({
        "repository": "owner/repo", "source_ref": "refs/heads/main",
        "signer_workflow": "ci.yml", "trusted_approval_issuer": "https://identity.example.org/approvals",\n        "approval_audience": "ai-native-release-admission", "max_vulnerability_findings": 0,
        "allowed_targets": ["staging", "production"],
    }), encoding="utf-8")
    main(["evaluate", "--evidence", str(evidence_path), "--policy", str(policy_path), "--output", str(output)])
    result = json.loads(capsys.readouterr().out)
    assert result["release_authorized"] is True
    assert json.loads(output.read_text(encoding="utf-8"))["deployment_performed"] is False


def test_evaluate_cli_exits_nonzero_when_release_is_blocked(tmp_path):
    evidence_path = tmp_path / "evidence.json"
    policy_path = tmp_path / "policy.json"
    output = tmp_path / "release-admission.json"
    evidence_path.write_text(json.dumps(evidence(approved=False)), encoding="utf-8")
    policy_path.write_text(json.dumps({
        "repository": "owner/repo", "source_ref": "refs/heads/main",
        "signer_workflow": "ci.yml", "max_vulnerability_findings": 0,
        "allowed_targets": ["staging", "production"],
    }), encoding="utf-8")
    with pytest.raises(SystemExit) as error:
        main(["evaluate", "--evidence", str(evidence_path), "--policy", str(policy_path), "--output", str(output)])
    assert error.value.code == 1
    assert json.loads(output.read_text(encoding="utf-8"))["release_authorized"] is False
