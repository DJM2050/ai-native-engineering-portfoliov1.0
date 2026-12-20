from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


class AdmissionError(ValueError):
    pass


def _is_sha256(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _valid_timestamp(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except ValueError:
        return False


def evaluate_release(evidence: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    """Evaluate release evidence and return an authorization decision; never deploy."""
    if not isinstance(evidence, dict) or not isinstance(policy, dict):
        raise AdmissionError("evidence and policy must be JSON objects")

    def object_or_empty(value: Any) -> dict[str, Any]:
        return value if isinstance(value, dict) else {}

    candidate = object_or_empty(evidence.get("candidate"))
    attestation = object_or_empty(evidence.get("attestation"))
    sbom = object_or_empty(evidence.get("sbom"))
    vulnerabilities = object_or_empty(evidence.get("vulnerabilities"))
    quality = object_or_empty(evidence.get("quality"))
    approval = object_or_empty(evidence.get("approval"))
    operations = object_or_empty(evidence.get("operations"))

    checks: dict[str, bool] = {}
    blockers: list[str] = []

    def check(name: str, passed: bool, message: str) -> None:
        checks[name] = bool(passed)
        if not passed:
            blockers.append(message)

    artifact_digest = candidate.get("sha256")
    source_commit = candidate.get("source_commit")
    check("release_id.present", isinstance(evidence.get("release_id"), str) and bool(evidence["release_id"].strip()), "release identifier is missing")
    check("candidate.sha256_format", _is_sha256(artifact_digest), "candidate artifact SHA-256 is missing or malformed")
    check("candidate.source_commit", isinstance(source_commit, str) and len(source_commit) == 40 and re.fullmatch(r"[0-9a-f]{40}", source_commit) is not None, "candidate source commit is missing or malformed")

    check("attestation.verified", attestation.get("verified") is True, "GitHub provenance policy verification has not passed")
    check("attestation.artifact_digest", _is_sha256(artifact_digest) and attestation.get("artifact_sha256") == artifact_digest, "attested artifact digest does not match candidate")
    check("attestation.source_commit", bool(source_commit) and attestation.get("source_commit") == source_commit, "attested source commit does not match candidate")
    check("attestation.repository", attestation.get("repository") == policy.get("repository"), "attestation repository does not match release policy")
    check("attestation.source_ref", attestation.get("source_ref") == policy.get("source_ref"), "attestation source ref does not match release policy")
    check("attestation.signer_workflow", attestation.get("signer_workflow") == policy.get("signer_workflow"), "attestation signer workflow does not match release policy")

    check("sbom.validated", sbom.get("validated") is True, "SBOM structural validation has not passed")
    check("sbom.policy_passed", sbom.get("policy_passed") is True, "SBOM dependency policy has not passed")
    check("sbom.digest", _is_sha256(sbom.get("sha256")), "SBOM digest is missing or malformed")

    findings = vulnerabilities.get("findings")
    max_findings = int(policy.get("max_vulnerability_findings", 0))
    findings_valid = isinstance(findings, int) and not isinstance(findings, bool) and findings >= 0
    check("vulnerability.scan_passed", vulnerabilities.get("scan_passed") is True, "vulnerability scan did not complete successfully")
    check("vulnerability.findings_format", findings_valid, "vulnerability finding count is missing or malformed")
    check("vulnerability.threshold", findings_valid and findings <= max_findings, f"vulnerability findings exceed policy threshold ({max_findings})")

    check("quality.tests_passed", quality.get("tests_passed") is True, "required test suites have not passed")
    check("quality.review_passed", quality.get("review_passed") is True, "independent review has not passed")
    check("quality.acceptance_passed", quality.get("acceptance_passed") is True, "acceptance verification has not passed")

    approver = approval.get("approver")
    requester = evidence.get("requested_by")
    requester_valid = isinstance(requester, str) and bool(requester.strip())
    identity = object_or_empty(approval.get("identity_verification"))
    identity_subject = identity.get("subject")
    identity_valid = (
        identity.get("verified") is True
        and identity.get("issuer") == policy.get("trusted_approval_issuer")
        and identity.get("audience") == policy.get("approval_audience")
        and isinstance(identity_subject, str) and bool(identity_subject.strip())
        and identity_subject == approver
        and identity.get("approval_id") == approval.get("approval_ref")
        and identity.get("release_id") == evidence.get("release_id")
        and identity.get("artifact_sha256") == artifact_digest
        and identity.get("source_commit") == source_commit
        and identity.get("target") == evidence.get("target")
    )
    check("approval.identity_verified", identity_valid, "approval identity is unverified, untrusted or not bound to this release, artifact, commit and target")
    approval_valid = (
        approval.get("approved") is True
        and requester_valid
        and isinstance(approver, str) and bool(approver.strip())
        and isinstance(approval.get("approval_ref"), str) and bool(approval["approval_ref"].strip())
        and _valid_timestamp(approval.get("approved_at"))
        and approver != requester
        and identity_valid
    )
    check("approval.human_authorization", approval_valid, "independent, traceable human approval is missing or invalid")

    target = evidence.get("target")
    allowed_targets = policy.get("allowed_targets", [])
    check("operations.target_allowed", isinstance(target, str) and isinstance(allowed_targets, list) and target in allowed_targets, "deployment target is not allowed by policy")
    check("operations.rollback_plan", operations.get("rollback_plan") is True, "rollback plan is missing")
    check("operations.runbook", operations.get("runbook") is True, "operational runbook is missing")
    check("operations.change_window", operations.get("change_window") is True, "approved change window is missing")

    authorized = bool(checks) and all(checks.values())
    return {
        "release_id": evidence.get("release_id"),
        "decision": "ALLOW" if authorized else "BLOCK",
        "release_authorized": authorized,
        "deployment_performed": False,
        "target": target,
        "checks": checks,
        "blockers": blockers,
        "evidence_summary": {
            "artifact_name": candidate.get("artifact_name"),
            "artifact_sha256": artifact_digest,
            "source_commit": source_commit,
            "sbom_sha256": sbom.get("sha256"),
            "attestation_verified": attestation.get("verified") is True,
            "vulnerability_findings": findings,
            "human_approver": approver,
            "approval_issuer": identity.get("issuer"),
            "approval_subject": identity_subject,
            "approval_id": identity.get("approval_id"),
            "approval_bound_to_release": identity_valid,
        },
        "boundary": "admission decision only; this component does not deploy, merge, publish or execute artifacts",
    }


def load_json_object(path: str | Path) -> dict[str, Any]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise AdmissionError(f"Expected a JSON object: {path}")
    return payload
