import json
import os
import pytest

from ai_native_attestation.attestation import generate_keypair_pem
from ai_native_attestation.cli import demo, main


def test_demo_verifies_without_persisting_private_key():
    result = demo()
    assert result["verification"]["valid"] is True
    assert result["private_key_persisted"] is False


def test_cli_sign_and_verify_round_trip(tmp_path, capsys):
    subject = tmp_path / "candidate.whl"
    subject.write_bytes(b"synthetic wheel bytes")
    evidence = tmp_path / "evidence.json"
    evidence.write_text(json.dumps({
        "test_results": [{"suite": "unit", "status": "passed", "count": 5}],
        "policy_checks": [{"policy": "secret-scan", "status": "passed"}],
        "materials": [{"name": "fixture", "sha256": "a" * 64}],
    }), encoding="utf-8")
    private, public = generate_keypair_pem()
    private_path, public_path = tmp_path / "signing.pem", tmp_path / "trusted.pem"
    private_path.write_bytes(private)
    private_path.chmod(0o600)
    public_path.write_bytes(public)
    envelope_path = tmp_path / "candidate.attestation.json"

    main(["sign", "--subject", str(subject), "--evidence", str(evidence),
          "--private-key", str(private_path), "--output", str(envelope_path)])
    signed = json.loads(capsys.readouterr().out)
    assert signed["signed"] is True
    assert envelope_path.exists()

    main(["verify", "--subject", str(subject), "--attestation", str(envelope_path),
          "--trusted-public-key", str(public_path)])
    verified = json.loads(capsys.readouterr().out)
    assert verified["valid"] is True


@pytest.mark.skipif(os.name == "nt", reason="POSIX permission bits are not enforced on Windows")
def test_cli_refuses_private_key_with_broad_permissions(tmp_path):
    subject = tmp_path / "candidate.bin"
    subject.write_bytes(b"x")
    evidence = tmp_path / "evidence.json"
    evidence.write_text('{"test_results":[{"status":"passed"}],"policy_checks":[{"status":"passed"}]}')
    private, _ = generate_keypair_pem()
    private_path = tmp_path / "private.pem"
    private_path.write_bytes(private)
    private_path.chmod(0o644)
    with pytest.raises(SystemExit, match="chmod 600"):
        main(["sign", "--subject", str(subject), "--evidence", str(evidence),
              "--private-key", str(private_path), "--output", str(tmp_path / "out.json")])
