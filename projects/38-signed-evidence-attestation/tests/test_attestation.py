import copy
import json

import pytest

from ai_native_attestation.attestation import (
    AttestationError, create_attestation, generate_keypair_pem, public_key_id, verify_attestation
)


@pytest.fixture
def signed(tmp_path):
    subject = tmp_path / "candidate.py"
    subject.write_text("def answer(): return 42\n", encoding="utf-8")
    private_pem, public_pem = generate_keypair_pem()
    envelope = create_attestation(
        subject,
        subject_name="candidate.py",
        test_results=[{"suite": "unit", "status": "passed", "count": 3}],
        policy_checks=[{"policy": "secret-scan", "status": "passed"}],
        materials=[{"name": "fixture", "sha256": "a" * 64}],
        private_key_pem=private_pem,
        created_at="2026-12-19T00:00:00+00:00",
    )
    return subject, public_pem, envelope


def test_valid_signature_and_subject_digest_verify(signed):
    subject, public_pem, envelope = signed
    result = verify_attestation(envelope, trusted_keys={public_key_id(public_pem): public_pem}, subject_path=subject)
    assert result["valid"] is True
    assert len(result["subject_sha256"]) == 64


def test_tampered_evidence_invalidates_signature(signed):
    subject, public_pem, envelope = signed
    altered = copy.deepcopy(envelope)
    altered["predicate"]["test_results"][0]["count"] = 999
    with pytest.raises(AttestationError, match="Signature"):
        verify_attestation(altered, trusted_keys={public_key_id(public_pem): public_pem}, subject_path=subject)


def test_unknown_signer_is_rejected(signed):
    subject, _, envelope = signed
    with pytest.raises(AttestationError, match="trusted key registry"):
        verify_attestation(envelope, trusted_keys={}, subject_path=subject)


def test_subject_tampering_is_rejected(signed, tmp_path):
    subject, public_pem, envelope = signed
    subject.write_text("modified artifact", encoding="utf-8")
    with pytest.raises(AttestationError, match="digest"):
        verify_attestation(envelope, trusted_keys={public_key_id(public_pem): public_pem}, subject_path=subject)


def test_failed_test_evidence_is_rejected(tmp_path):
    subject = tmp_path / "candidate.txt"
    subject.write_text("candidate", encoding="utf-8")
    private_pem, public_pem = generate_keypair_pem()
    envelope = create_attestation(
        subject, subject_name="candidate.txt",
        test_results=[{"suite": "unit", "status": "failed"}],
        policy_checks=[{"policy": "secrets", "status": "passed"}],
        materials=[], private_key_pem=private_pem,
    )
    with pytest.raises(AttestationError, match="failed test"):
        verify_attestation(envelope, trusted_keys={public_key_id(public_pem): public_pem})


def test_missing_evidence_is_rejected(tmp_path):
    subject = tmp_path / "candidate.txt"
    subject.write_text("candidate", encoding="utf-8")
    private_pem, public_pem = generate_keypair_pem()
    with pytest.raises(AttestationError, match="required"):
        create_attestation(subject, subject_name="candidate.txt", test_results=[], policy_checks=[], materials=[], private_key_pem=private_pem)


def test_envelope_extra_fields_are_rejected(signed):
    subject, public_pem, envelope = signed
    altered = {**envelope, "unexpected": True}
    with pytest.raises(AttestationError, match="fields"):
        verify_attestation(altered, trusted_keys={public_key_id(public_pem): public_pem}, subject_path=subject)


def test_signature_is_not_a_trust_anchor_by_itself(signed):
    subject, _, envelope = signed
    embedded = envelope["signer"]["public_key_pem"].encode()
    with pytest.raises(AttestationError):
        verify_attestation(envelope, trusted_keys={}, subject_path=subject)
