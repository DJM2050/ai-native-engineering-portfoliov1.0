from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any


class ProvenancePolicyError(ValueError):
    pass


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _timestamp_is_valid(value: str) -> bool:
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except (TypeError, ValueError):
        return False


def verify_github_attestation(
    attestation_results: list[dict[str, Any]],
    artifact_path: str | Path,
    policy: dict[str, Any],
    *,
    source_commit: str,
) -> dict[str, Any]:
    """Apply policy to JSON emitted by a successful GitHub CLI attestation verification.

    This function does not verify DSSE/Sigstore signatures itself. The input must be
    the JSON output of GitHub CLI verification, which must already have exited 0.
    It independently checks certificate claims, transparency-log timestamps,
    SLSA predicate type and the subject digest against the actual artifact bytes.
    """
    artifact = Path(artifact_path)
    if not artifact.is_file():
        raise ProvenancePolicyError(f"Artifact does not exist: {artifact}")
    if not isinstance(attestation_results, list) or not attestation_results:
        raise ProvenancePolicyError("GitHub CLI verification output must be a non-empty JSON array")
    if not source_commit or len(source_commit) != 40 or any(ch not in "0123456789abcdef" for ch in source_commit.lower()):
        raise ProvenancePolicyError("source_commit must be a 40-character Git commit SHA")

    actual_digest = _sha256(artifact)
    expected = {
        "issuer": policy.get("issuer"),
        "githubWorkflowRepository": policy.get("repository"),
        "githubWorkflowRef": policy.get("source_ref"),
        "sourceRepositoryURI": policy.get("source_repository_uri"),
        "sourceRepositoryRef": policy.get("source_ref"),
        "runnerEnvironment": policy.get("runner_environment"),
        "buildTrigger": policy.get("build_trigger"),
        "githubWorkflowName": policy.get("workflow_name"),
        "buildSignerURI": policy.get("signer_uri"),
        "subjectAlternativeName": policy.get("signer_uri"),
        "sourceRepositoryDigest": source_commit,
        "githubWorkflowSHA": source_commit,
        "buildSignerDigest": source_commit,
        "buildConfigDigest": source_commit,
    }
    predicate_type = policy.get("predicate_type", "https://slsa.dev/provenance/v1")
    timestamp_authority = policy.get("timestamp_authority", "https://rekor.sigstore.dev")
    failures: list[dict[str, Any]] = []
    verified: list[dict[str, Any]] = []

    for index, entry in enumerate(attestation_results):
        result = entry.get("verificationResult", {}) if isinstance(entry, dict) else {}
        signature = result.get("signature", {})
        certificate = signature.get("certificate", {}) if isinstance(signature, dict) else {}
        statement = result.get("statement", {})
        checks: dict[str, bool] = {}
        errors: list[str] = []

        if not certificate:
            errors.append("verified certificate is missing")
        for field, expected_value in expected.items():
            if expected_value is None:
                continue
            actual_value = certificate.get(field)
            passed = actual_value == expected_value
            checks[f"certificate.{field}"] = passed
            if not passed:
                errors.append(f"certificate claim mismatch: {field}")

        actual_predicate = statement.get("predicateType")
        checks["statement.predicateType"] = actual_predicate == predicate_type
        if actual_predicate != predicate_type:
            errors.append("unexpected attestation predicate type")

        subjects = statement.get("subject", [])
        subject_matches = any(
            subject.get("name") == artifact.name
            and subject.get("digest", {}).get("sha256") == actual_digest
            for subject in subjects
            if isinstance(subject, dict)
        )
        checks["statement.subject_digest"] = subject_matches
        if not subject_matches:
            errors.append("attestation subject name or SHA-256 digest does not match artifact")

        timestamps = result.get("verifiedTimestamps", [])
        timestamp_matches = any(
            item.get("type") == "Tlog"
            and item.get("uri") == timestamp_authority
            and _timestamp_is_valid(item.get("timestamp"))
            for item in timestamps
            if isinstance(item, dict)
        )
        checks["verified_timestamps.transparency_log"] = timestamp_matches
        if policy.get("require_verified_timestamp", True) and not timestamp_matches:
            errors.append("no valid verified transparency-log timestamp")

        checks["signature.certificate_present"] = bool(certificate)
        record = {
            "attestation_index": index,
            "passed": not errors,
            "checks": checks,
            "errors": errors,
            "certificate_identity": {
                key: certificate.get(key)
                for key in (
                    "issuer", "githubWorkflowRepository", "githubWorkflowRef",
                    "githubWorkflowName", "buildSignerURI", "runnerEnvironment",
                    "buildTrigger", "sourceRepositoryDigest",
                )
            },
            "predicate_type": actual_predicate,
            "verified_timestamps": timestamps,
        }
        if not errors:
            verified.append(record)
        else:
            failures.append(record)

    passed = bool(verified)
    return {
        "passed": passed,
        "verification_source": "GitHub CLI gh attestation verify JSON; signature verification is delegated to the CLI",
        "artifact": artifact.name,
        "artifact_sha256": actual_digest,
        "source_commit": source_commit,
        "expected_repository": policy.get("repository"),
        "expected_signer_uri": policy.get("signer_uri"),
        "predicate_type": predicate_type,
        "attestations_examined": len(attestation_results),
        "attestations_policy_verified": len(verified),
        "verified": verified,
        "rejected": failures,
        "errors": [] if passed else [error for item in failures for error in item["errors"]],
    }


def load_policy(path: str | Path) -> dict[str, Any]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ProvenancePolicyError("Provenance policy must be a JSON object")
    required = ("repository", "source_repository_uri", "source_ref", "issuer", "workflow_name", "signer_uri", "runner_environment", "build_trigger")
    missing = [key for key in required if not payload.get(key)]
    if missing:
        raise ProvenancePolicyError("Provenance policy missing required keys: " + ", ".join(missing))
    return payload
