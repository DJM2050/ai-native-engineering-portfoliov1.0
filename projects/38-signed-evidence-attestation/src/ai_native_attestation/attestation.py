from __future__ import annotations

import base64
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


PREDICATE_TYPE = "https://baritechnologies.com/ai-native/attestation/v1"


class AttestationError(ValueError):
    """Raised when an attestation cannot be safely created or verified."""


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def generate_keypair_pem() -> tuple[bytes, bytes]:
    private_key = Ed25519PrivateKey.generate()
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return private_pem, public_pem


def public_key_id(public_key_pem: bytes) -> str:
    key = serialization.load_pem_public_key(public_key_pem)
    if not isinstance(key, Ed25519PublicKey):
        raise AttestationError("Only Ed25519 public keys are accepted")
    raw = key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return hashlib.sha256(raw).hexdigest()[:24]


def create_attestation(
    subject_path: str | Path,
    *,
    subject_name: str,
    test_results: list[dict[str, Any]],
    policy_checks: list[dict[str, Any]],
    materials: list[dict[str, str]],
    private_key_pem: bytes,
    created_at: str | None = None,
) -> dict[str, Any]:
    if not subject_name.strip():
        raise AttestationError("subject_name must not be empty")
    if not test_results or not policy_checks:
        raise AttestationError("At least one test result and one policy check are required")
    private_key = serialization.load_pem_private_key(private_key_pem, password=None)
    if not isinstance(private_key, Ed25519PrivateKey):
        raise AttestationError("Only Ed25519 private keys are accepted")
    public_pem = private_key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    payload: dict[str, Any] = {
        "predicate_type": PREDICATE_TYPE,
        "subject": {"name": subject_name, "sha256": sha256_file(subject_path)},
        "predicate": {
            "test_results": test_results,
            "policy_checks": policy_checks,
            "materials": materials,
        },
        "signer": {
            "key_id": public_key_id(public_pem),
            "public_key_pem": base64.b64encode(public_pem).decode("ascii"),
        },
        "created_at": created_at or datetime.now(timezone.utc).isoformat(),
    }
    signature = private_key.sign(canonical_json(payload))
    return {**payload, "signature": base64.b64encode(signature).decode("ascii")}


def verify_attestation(
    envelope: dict[str, Any],
    *,
    trusted_keys: dict[str, bytes],
    subject_path: str | Path | None = None,
) -> dict[str, Any]:
    required = {"predicate_type", "subject", "predicate", "signer", "created_at", "signature"}
    if set(envelope) != required:
        raise AttestationError("Attestation envelope has missing or unexpected fields")
    if envelope["predicate_type"] != PREDICATE_TYPE:
        raise AttestationError("Unsupported predicate type")
    signer = envelope["signer"]
    key_id = signer.get("key_id")
    trusted_pem = trusted_keys.get(key_id)
    if trusted_pem is None:
        raise AttestationError("Signer key is not in the trusted key registry")
    embedded_pem = base64.b64decode(signer.get("public_key_pem", ""), validate=True)
    if embedded_pem != trusted_pem or public_key_id(trusted_pem) != key_id:
        raise AttestationError("Embedded signer key does not match trusted key registry")
    public_key = serialization.load_pem_public_key(trusted_pem)
    if not isinstance(public_key, Ed25519PublicKey):
        raise AttestationError("Trusted key is not Ed25519")
    payload = {key: value for key, value in envelope.items() if key != "signature"}
    signature = base64.b64decode(envelope["signature"], validate=True)
    try:
        public_key.verify(signature, canonical_json(payload))
    except InvalidSignature as exc:
        raise AttestationError("Signature verification failed") from exc
    if subject_path is not None and sha256_file(subject_path) != envelope["subject"].get("sha256"):
        raise AttestationError("Subject artifact digest does not match attested digest")
    predicate = envelope["predicate"]
    if not predicate.get("test_results") or not predicate.get("policy_checks"):
        raise AttestationError("Required test and policy evidence is missing")
    failed_tests = [item for item in predicate["test_results"] if item.get("status") != "passed"]
    failed_policies = [item for item in predicate["policy_checks"] if item.get("status") != "passed"]
    if failed_tests or failed_policies:
        raise AttestationError("Attestation contains failed test or policy evidence")
    return {"valid": True, "key_id": key_id, "subject_sha256": envelope["subject"]["sha256"]}
