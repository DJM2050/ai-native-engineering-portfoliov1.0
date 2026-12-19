from __future__ import annotations

import argparse
import json
from pathlib import Path

from .admission import evaluate_release, load_json_object


def demo() -> dict:
    evidence = {
        "release_id": "RLS-DEMO-040",
        "requested_by": "agent-release-coordinator",
        "target": "production",
        "candidate": {"artifact_name": "service-1.0.0.whl", "sha256": "a" * 64, "source_commit": "b" * 40},
        "attestation": {
            "verified": True, "artifact_sha256": "a" * 64, "source_commit": "b" * 40,
            "repository": "DJM2050/ai-native-engineering-portfoliov1.0",
            "source_ref": "refs/heads/main",
            "signer_workflow": ".github/workflows/ci.yml",
        },
        "sbom": {"validated": True, "policy_passed": True, "sha256": "c" * 64},
        "vulnerabilities": {"scan_passed": True, "findings": 0},
        "quality": {"tests_passed": True, "review_passed": True, "acceptance_passed": True},
        "approval": {"approved": False, "approver": None, "approval_ref": None, "approved_at": None},
        "operations": {"rollback_plan": True, "runbook": True, "change_window": True},
    }
    policy = {
        "repository": "DJM2050/ai-native-engineering-portfoliov1.0",
        "source_ref": "refs/heads/main",
        "signer_workflow": ".github/workflows/ci.yml",
        "max_vulnerability_findings": 0,
        "allowed_targets": ["staging", "production"],
    }
    return evaluate_release(evidence, policy)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Fail-closed release admission policy gate")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("demo")
    evaluate = sub.add_parser("evaluate")
    evaluate.add_argument("--evidence", type=Path, required=True)
    evaluate.add_argument("--policy", type=Path, required=True)
    evaluate.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command in (None, "demo"):
        print(json.dumps(demo(), indent=2))
        return
    result = evaluate_release(load_json_object(args.evidence), load_json_object(args.policy))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not result["release_authorized"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
