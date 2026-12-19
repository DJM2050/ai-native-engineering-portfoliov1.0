from ai_native_attestation.cli import demo


def test_demo_verifies_without_persisting_private_key():
    result = demo()
    assert result["verification"]["valid"] is True
    assert result["private_key_persisted"] is False
