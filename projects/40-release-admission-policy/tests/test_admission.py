from copy import deepcopy

import pytest

from ai_native_release_admission.admission import AdmissionError, evaluate_release


COMMIT = "b" * 40
DIGEST = "a" * 64
POLICY = {
    "repository": "DJM2050/ai-native-engineering-portfoliov1.0",
    "source_ref": "refs/heads/main",
    "signer_workflow": ".github/workflows/ci.yml",
    "trusted_approval_issuer": "https://identity.example.org/approvals",
    "approval_audience": "ai-native-release-admission",
    "max_vulnerability_findings": 0,
    "allowed_targets": ["staging", "production"],
}


def approved_evidence():
    return {
        "release_id": "RLS-100",
        "requested_by": "release-agent",
        "target": "production",
        "candidate": {"artifact_name": "service.whl", "sha256": DIGEST, "source_commit": COMMIT},
        "attestation": {
            "verified": True, "artifact_sha256": DIGEST, "source_commit": COMMIT,
            "repository": POLICY["repository"], "source_ref": POLICY["source_ref"],
            "signer_workflow": POLICY["signer_workflow"],
        },
        "sbom": {"validated": True, "policy_passed": True, "sha256": "c" * 64},
        "vulnerabilities": {"scan_passed": True, "findings": 0},
        "quality": {"tests_passed": True, "review_passed": True, "acceptance_passed": True},
        "approval": {
            "approved": True, "approver": "oidc|workforce|user:12345",
            "approval_ref": "CHG-12345", "approved_at": "2026-12-19T20:00:00Z",
            "identity_verification": {
                "verified": True,
                "issuer": "https://identity.example.org/approvals",
                "audience": "ai-native-release-admission",
                "subject": "oidc|workforce|user:12345",
                "approval_id": "CHG-12345",
                "release_id": "RLS-100",
                "artifact_sha256": DIGEST,
                "source_commit": COMMIT,
                "target": "production",
            },
        },
        "operations": {"rollback_plan": True, "runbook": True, "change_window": True},
    }


def test_complete_release_evidence_is_authorized_without_deploying():
    result = evaluate_release(approved_evidence(), POLICY)
    assert result["decision"] == "ALLOW"
    assert result["release_authorized"] is True
    assert result["deployment_performed"] is False
    assert not result["blockers"]


def test_missing_human_approval_blocks_release():
    evidence = approved_evidence()
    evidence["approval"]["approved"] = False
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False
    assert "independent, traceable human approval is missing or invalid" in result["blockers"]


def test_agent_cannot_approve_its_own_request():
    evidence = approved_evidence()
    evidence["approval"]["approver"] = evidence["requested_by"]
    evidence["approval"]["identity_verification"]["subject"] = evidence["requested_by"]
    result = evaluate_release(evidence, POLICY)
    assert not result["release_authorized"]


@pytest.mark.parametrize(("section", "field", "value", "blocker"), [
    ("attestation", "verified", False, "GitHub provenance policy verification has not passed"),
    ("attestation", "repository", "attacker/repo", "attestation repository does not match release policy"),
    ("attestation", "source_ref", "refs/heads/feature", "attestation source ref does not match release policy"),
    ("attestation", "signer_workflow", "untrusted.yml", "attestation signer workflow does not match release policy"),
    ("attestation", "artifact_sha256", "0" * 64, "attested artifact digest does not match candidate"),
    ("attestation", "source_commit", "c" * 40, "attested source commit does not match candidate"),
    ("sbom", "validated", False, "SBOM structural validation has not passed"),
    ("sbom", "policy_passed", False, "SBOM dependency policy has not passed"),
    ("vulnerabilities", "scan_passed", False, "vulnerability scan did not complete successfully"),
    ("quality", "tests_passed", False, "required test suites have not passed"),
    ("quality", "review_passed", False, "independent review has not passed"),
    ("quality", "acceptance_passed", False, "acceptance verification has not passed"),
    ("operations", "rollback_plan", False, "rollback plan is missing"),
    ("operations", "runbook", False, "operational runbook is missing"),
    ("operations", "change_window", False, "approved change window is missing"),
])
def test_missing_or_mismatched_release_evidence_blocks(section, field, value, blocker):
    evidence = approved_evidence()
    evidence[section][field] = value
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False
    assert blocker in result["blockers"]


def test_vulnerability_threshold_blocks_findings():
    evidence = approved_evidence()
    evidence["vulnerabilities"]["findings"] = 1
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False
    assert any("exceed policy threshold" in item for item in result["blockers"])


def test_invalid_vulnerability_count_blocks_release():
    evidence = approved_evidence()
    evidence["vulnerabilities"]["findings"] = "zero"
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False
    assert "vulnerability finding count is missing or malformed" in result["blockers"]


def test_unapproved_deployment_target_blocks_release():
    evidence = approved_evidence()
    evidence["target"] = "unmanaged"
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False
    assert "deployment target is not allowed by policy" in result["blockers"]


def test_invalid_approval_timestamp_blocks_release():
    evidence = approved_evidence()
    evidence["approval"]["approved_at"] = "yesterday"
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False


def test_malformed_candidate_digest_blocks_release():
    evidence = approved_evidence()
    evidence["candidate"]["sha256"] = "not-a-digest"
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False
    assert "candidate artifact SHA-256 is missing or malformed" in result["blockers"]


def test_missing_sbm_digest_blocks_release():
    evidence = approved_evidence()
    evidence["sbom"]["sha256"] = "bad"
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False


def test_policy_can_allow_staging_with_same_human_gate():
    evidence = approved_evidence()
    evidence["target"] = "staging"
    evidence["approval"]["identity_verification"]["target"] = "staging"
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is True


def test_evidence_is_not_mutated_by_evaluation():
    evidence = approved_evidence()
    before = deepcopy(evidence)
    evaluate_release(evidence, POLICY)
    assert evidence == before

def test_malformed_nested_evidence_fails_closed_without_exception():
    evidence = approved_evidence()
    evidence["attestation"] = None
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False
    assert "GitHub provenance policy verification has not passed" in result["blockers"]

def test_malformed_allowed_targets_fails_closed():
    evidence = approved_evidence()
    policy = deepcopy(POLICY)
    policy["allowed_targets"] = "production"
    result = evaluate_release(evidence, policy)
    assert result["release_authorized"] is False
    assert "deployment target is not allowed by policy" in result["blockers"]

def test_missing_requester_blocks_independent_approval():
    evidence = approved_evidence()
    evidence["requested_by"] = None
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False

def test_timezone_naive_approval_timestamp_is_rejected():
    evidence = approved_evidence()
    evidence["approval"]["approved_at"] = "2026-12-19T20:00:00"
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False

@pytest.mark.parametrize(("field", "value"), [
    ("verified", False),
    ("issuer", "https://attacker.example.org"),
    ("audience", "untrusted-client"),
    ("subject", "agent-release-coordinator"),
    ("approval_id", "CHG-OTHER"),
    ("release_id", "RLS-OTHER"),
    ("artifact_sha256", "0" * 64),
    ("source_commit", "d" * 40),
    ("target", "unmanaged"),
])
def test_unverified_or_unbound_identity_approval_blocks_release(field, value):
    evidence = approved_evidence()
    evidence["approval"]["identity_verification"][field] = value
    result = evaluate_release(evidence, POLICY)
    assert result["decision"] == "BLOCK"
    assert result["release_authorized"] is False
    assert result["checks"]["approval.identity_verified"] is False


def test_approval_identity_must_match_approver_subject():
    evidence = approved_evidence()
    evidence["approval"]["approver"] = "different-human"
    result = evaluate_release(evidence, POLICY)
    assert result["release_authorized"] is False


def test_approval_identity_requires_trusted_issuer_and_audience_policy():
    evidence = approved_evidence()
    policy = deepcopy(POLICY)
    policy["trusted_approval_issuer"] = "https://wrong.example.org"
    result = evaluate_release(evidence, policy)
    assert result["release_authorized"] is False
