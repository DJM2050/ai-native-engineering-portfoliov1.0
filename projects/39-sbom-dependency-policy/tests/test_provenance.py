import copy
import hashlib
import json

import pytest

from ai_native_sbom.provenance import ProvenancePolicyError, load_policy, verify_github_attestation


COMMIT = "a" * 40
POLICY = {
    "repository": "DJM2050/ai-native-engineering-portfoliov1.0",
    "source_repository_uri": "https://github.com/DJM2050/ai-native-engineering-portfoliov1.0",
    "source_ref": "refs/heads/main",
    "issuer": "https://token.actions.githubusercontent.com",
    "workflow_name": "portfolio-ci",
    "signer_uri": "https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/.github/workflows/ci.yml@refs/heads/main",
    "runner_environment": "github-hosted",
    "build_trigger": "push",
    "predicate_type": "https://slsa.dev/provenance/v1",
    "timestamp_authority": "https://rekor.sigstore.dev",
    "require_verified_timestamp": True,
}


def make_result(artifact, commit=COMMIT):
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    certificate = {
        "issuer": POLICY["issuer"],
        "githubWorkflowRepository": POLICY["repository"],
        "githubWorkflowRef": POLICY["source_ref"],
        "sourceRepositoryURI": POLICY["source_repository_uri"],
        "sourceRepositoryRef": POLICY["source_ref"],
        "runnerEnvironment": POLICY["runner_environment"],
        "buildTrigger": POLICY["build_trigger"],
        "githubWorkflowName": POLICY["workflow_name"],
        "buildSignerURI": POLICY["signer_uri"],
        "subjectAlternativeName": POLICY["signer_uri"],
        "sourceRepositoryDigest": commit,
        "githubWorkflowSHA": commit,
        "buildSignerDigest": commit,
        "buildConfigDigest": commit,
    }
    return {
        "verificationResult": {
            "signature": {"certificate": certificate},
            "statement": {
                "predicateType": POLICY["predicate_type"],
                "subject": [{"name": artifact.name, "digest": {"sha256": digest}}],
                "predicate": {"workflow_claims_are_untrusted": True},
            },
            "verifiedTimestamps": [{
                "type": "Tlog",
                "uri": POLICY["timestamp_authority"],
                "timestamp": "2026-12-19T20:06:39Z",
            }],
        }
    }


def test_valid_github_slsa_attestation_passes_policy(tmp_path):
    artifact = tmp_path / "service-1.0.0.whl"
    artifact.write_bytes(b"wheel bytes")
    result = verify_github_attestation([make_result(artifact)], artifact, POLICY, source_commit=COMMIT)
    assert result["passed"] is True
    assert result["attestations_policy_verified"] == 1
    assert result["verified"][0]["checks"]["verified_timestamps.transparency_log"] is True


@pytest.mark.parametrize(("field", "value"), [
    ("issuer", "https://evil.example"),
    ("githubWorkflowRepository", "attacker/other-repo"),
    ("githubWorkflowRef", "refs/heads/feature"),
    ("sourceRepositoryURI", "https://github.com/attacker/other-repo"),
    ("runnerEnvironment", "self-hosted"),
    ("buildTrigger", "pull_request"),
    ("githubWorkflowName", "untrusted-workflow"),
    ("buildSignerURI", "https://github.com/attacker/workflow.yml"),
    ("subjectAlternativeName", "https://github.com/attacker/workflow.yml"),
])
def test_certificate_identity_mismatch_fails_closed(tmp_path, field, value):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    entry = make_result(artifact)
    entry["verificationResult"]["signature"]["certificate"][field] = value
    result = verify_github_attestation([entry], artifact, POLICY, source_commit=COMMIT)
    assert result["passed"] is False
    assert any(field in error for error in result["errors"])


def test_wrong_source_commit_fails_closed(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    result = verify_github_attestation([make_result(artifact)], artifact, POLICY, source_commit="b" * 40)
    assert result["passed"] is False
    assert "sourceRepositoryDigest" in " ".join(result["errors"])


def test_wrong_predicate_type_fails_closed(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    entry = make_result(artifact)
    entry["verificationResult"]["statement"]["predicateType"] = "https://example.invalid/predicate"
    result = verify_github_attestation([entry], artifact, POLICY, source_commit=COMMIT)
    assert result["passed"] is False
    assert "unexpected attestation predicate type" in result["errors"]


def test_subject_digest_mismatch_fails_closed(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    entry = make_result(artifact)
    entry["verificationResult"]["statement"]["subject"][0]["digest"]["sha256"] = "0" * 64
    result = verify_github_attestation([entry], artifact, POLICY, source_commit=COMMIT)
    assert result["passed"] is False
    assert "attestation subject name or SHA-256 digest does not match artifact" in result["errors"]


def test_missing_verified_transparency_timestamp_fails_closed(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    entry = make_result(artifact)
    entry["verificationResult"]["verifiedTimestamps"] = []
    result = verify_github_attestation([entry], artifact, POLICY, source_commit=COMMIT)
    assert result["passed"] is False
    assert "no valid verified transparency-log timestamp" in result["errors"]


def test_missing_certificate_fails_closed(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    entry = make_result(artifact)
    entry["verificationResult"]["signature"]["certificate"] = {}
    result = verify_github_attestation([entry], artifact, POLICY, source_commit=COMMIT)
    assert result["passed"] is False


def test_multiple_results_pass_only_when_one_matches_policy(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    rejected = make_result(artifact)
    rejected["verificationResult"]["signature"]["certificate"]["issuer"] = "https://evil.example"
    accepted = make_result(artifact)
    result = verify_github_attestation([rejected, accepted], artifact, POLICY, source_commit=COMMIT)
    assert result["passed"] is True
    assert result["attestations_examined"] == 2
    assert result["attestations_policy_verified"] == 1


def test_empty_attestation_results_rejected(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    with pytest.raises(ProvenancePolicyError, match="non-empty JSON array"):
        verify_github_attestation([], artifact, POLICY, source_commit=COMMIT)


def test_invalid_source_commit_rejected(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    with pytest.raises(ProvenancePolicyError, match="40-character"):
        verify_github_attestation([make_result(artifact)], artifact, POLICY, source_commit="bad")


def test_missing_policy_fields_are_rejected(tmp_path):
    path = tmp_path / "policy.json"
    path.write_text(json.dumps({"repository": POLICY["repository"]}), encoding="utf-8")
    with pytest.raises(ProvenancePolicyError, match="missing required keys"):
        load_policy(path)


def test_non_tlog_timestamp_does_not_satisfy_timestamp_policy(tmp_path):
    artifact = tmp_path / "service.whl"
    artifact.write_bytes(b"wheel")
    entry = make_result(artifact)
    entry["verificationResult"]["verifiedTimestamps"][0]["type"] = "Unknown"
    result = verify_github_attestation([entry], artifact, POLICY, source_commit=COMMIT)
    assert result["passed"] is False
