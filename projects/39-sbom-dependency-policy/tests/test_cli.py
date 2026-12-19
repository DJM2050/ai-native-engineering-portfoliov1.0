import json
import pytest
from ai_native_sbom.cli import main

def test_generate_and_check_cli_round_trip(tmp_path, capsys):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("pytest==9.2.0\ncryptography==50.0.0\n", encoding="utf-8")
    output = tmp_path / "dist" / "sbom.json"
    main(["generate", "--requirements", str(requirements), "--name", "sample-app", "--version", "1.0.0", "--output", str(output)])
    generated = json.loads(capsys.readouterr().out)
    assert generated["generated"] is True
    sbom = json.loads(output.read_text(encoding="utf-8"))
    assert sbom["bomFormat"] == "CycloneDX"
    main(["check", "--sbom", str(output)])
    checked = json.loads(capsys.readouterr().out)
    assert checked["validation"]["valid"] is True
    assert checked["policy"]["passed"] is True

def test_check_cli_fails_unpinned_policy(tmp_path):
    from ai_native_sbom.sbom import build_sbom, parse_requirement
    path = tmp_path / "sbom.json"
    bom = build_sbom({"name": "sample-app", "version": "1.0.0"}, [parse_requirement("requests>=2.0")])
    path.write_text(json.dumps(bom), encoding="utf-8")
    with pytest.raises(SystemExit) as error:
        main(["check", "--sbom", str(path)])
    assert error.value.code == 1

def test_lockfile_cli_generates_and_checks_sbom(tmp_path, capsys):
    lockfile = tmp_path / "requirements.lock"
    lockfile.write_text("pytest==9.2.0\n", encoding="utf-8")
    output = tmp_path / "dist" / "locked-sbom.json"
    main(["lockfile", "--lockfile", str(lockfile), "--name", "locked-service", "--version", "1.0.0", "--output", str(output)])
    generated = json.loads(capsys.readouterr().out)
    assert generated["generated"] is True
    sbom = json.loads(output.read_text(encoding="utf-8"))
    assert sbom["metadata"]["properties"][0]["value"] == "resolved-lockfile"
    main(["check", "--sbom", str(output)])
    checked = json.loads(capsys.readouterr().out)
    assert checked["validation"]["valid"] is True
    assert checked["policy"]["passed"] is True

def test_lockfile_cli_generates_and_checks_sbom(tmp_path, capsys):
    lockfile = tmp_path / "requirements.lock"
    lockfile.write_text("pytest==9.2.0\n", encoding="utf-8")
    output = tmp_path / "dist" / "locked-sbom.json"
    main(["lockfile", "--lockfile", str(lockfile), "--name", "locked-service", "--version", "1.0.0", "--output", str(output)])
    generated = json.loads(capsys.readouterr().out)
    assert generated["generated"] is True
    sbom = json.loads(output.read_text(encoding="utf-8"))
    assert sbom["metadata"]["properties"][0]["value"] == "resolved-lockfile"
    main(["check", "--sbom", str(output)])
    checked = json.loads(capsys.readouterr().out)
    assert checked["validation"]["valid"] is True
    assert checked["policy"]["passed"] is True

def test_lockfile_cli_rejects_invalid_lockfile(tmp_path):
    lockfile = tmp_path / "requirements.lock"
    lockfile.write_text("requests>=2.0\n", encoding="utf-8")
    output = tmp_path / "sbom.json"
    with pytest.raises(Exception):
        main(["lockfile", "--lockfile", str(lockfile), "--name", "app", "--version", "1", "--output", str(output)])
    assert not output.exists()

def test_verify_artifacts_cli_writes_a_verification_report(tmp_path, capsys):
    import hashlib
    payload = b"wheel payload"
    digest = hashlib.sha256(payload).hexdigest()
    lockfile = tmp_path / "requirements.lock"
    lockfile.write_text(f"sample==1.0.0 --hash=sha256:{digest}\\n", encoding="utf-8")
    artifacts = tmp_path / "downloads"
    artifacts.mkdir()
    (artifacts / "sample-1.0.0.whl").write_bytes(payload)
    output = tmp_path / "reports" / "artifact-verification.json"
    main(["verify-artifacts", "--lockfile", str(lockfile), "--artifacts-dir", str(artifacts), "--output", str(output)])
    result = json.loads(capsys.readouterr().out)
    assert result["passed"] is True
    assert json.loads(output.read_text(encoding="utf-8"))["artifacts_verified"] == 1
