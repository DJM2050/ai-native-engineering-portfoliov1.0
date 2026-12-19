from __future__ import annotations

import argparse
import json
import os
import stat
import tempfile
from pathlib import Path

from .attestation import create_attestation, generate_keypair_pem, public_key_id, verify_attestation


def demo() -> dict:
    with tempfile.TemporaryDirectory(prefix="attestation-demo-") as directory:
        subject = Path(directory) / "candidate.txt"
        subject.write_text("synthetic candidate artifact\n", encoding="utf-8")
        private_pem, public_pem = generate_keypair_pem()
        envelope = create_attestation(
            subject,
            subject_name="synthetic-candidate.txt",
            test_results=[{"suite": "unit", "status": "passed", "count": 12}],
            policy_checks=[{"policy": "secret-scan", "status": "passed"}],
            materials=[{"name": "synthetic-fixture", "sha256": "0" * 64}],
            private_key_pem=private_pem,
            created_at="2026-12-19T00:00:00+00:00",
        )
        result = verify_attestation(
            envelope,
            trusted_keys={public_key_id(public_pem): public_pem},
            subject_path=subject,
        )
        return {"verification": result, "attestation": envelope, "private_key_persisted": False}


def _read_private_key(path: Path) -> bytes:
    if path.is_symlink():
        raise SystemExit("Refusing a symlinked private-key path")
    if not path.is_file():
        raise SystemExit("Private-key path must be a regular file")
    if os.name != "nt" and stat.S_IMODE(path.stat().st_mode) & 0o077:
        raise SystemExit("Private-key file permissions are too broad; use chmod 600")
    return path.read_bytes()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Create and verify signed AI-native release evidence")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("demo", help="run a synthetic ephemeral-key demonstration")
    sign = sub.add_parser("sign", help="sign evidence for a candidate artifact")
    sign.add_argument("--subject", required=True, type=Path)
    sign.add_argument("--evidence", required=True, type=Path, help="JSON containing test_results, policy_checks and materials")
    sign.add_argument("--private-key", required=True, type=Path, help="Ed25519 PEM key; POSIX permissions must be 0600")
    sign.add_argument("--output", required=True, type=Path)
    sign.add_argument("--subject-name")
    verify = sub.add_parser("verify", help="verify against an independently trusted public key")
    verify.add_argument("--subject", required=True, type=Path)
    verify.add_argument("--attestation", required=True, type=Path)
    verify.add_argument("--trusted-public-key", required=True, type=Path)
    args = parser.parse_args(argv)

    if args.command in (None, "demo"):
        print(json.dumps(demo(), indent=2))
        return
    if args.command == "sign":
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        envelope = create_attestation(
            args.subject,
            subject_name=args.subject_name or args.subject.name,
            test_results=evidence.get("test_results", []),
            policy_checks=evidence.get("policy_checks", []),
            materials=evidence.get("materials", []),
            private_key_pem=_read_private_key(args.private_key),
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(envelope, indent=2, sort_keys=True) + "\\n", encoding="utf-8")
        print(json.dumps({"signed": True, "output": str(args.output), "key_id": envelope["signer"]["key_id"]}))
        return
    if args.command == "verify":
        envelope = json.loads(args.attestation.read_text(encoding="utf-8"))
        public_pem = args.trusted_public_key.read_bytes()
        result = verify_attestation(
            envelope,
            trusted_keys={public_key_id(public_pem): public_pem},
            subject_path=args.subject,
        )
        print(json.dumps(result, indent=2))
        return
    parser.error("A supported command is required")


if __name__ == "__main__":
    main()
