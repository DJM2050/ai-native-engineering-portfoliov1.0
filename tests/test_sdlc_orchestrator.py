from hashlib import sha256
import pytest
from ai_native_portfolio.sdlc_orchestrator import AINativeSDLCOrchestrator, GateResult, SDLCRequest

def request(**overrides):
    values = dict(change_id="CHG-001", objective="Add validated API endpoint", repository="example/service",
        base_commit="abc123", acceptance_criteria=("valid input succeeds", "invalid input rejected"),
        risk_level="medium", approval_required=True)
    values.update(overrides)
    return SDLCRequest(**values)

def flow(*, test=True, review=True, verify=True, plan=("inspect", "implement", "validate")):
    return AINativeSDLCOrchestrator(lambda req: plan, lambda req, steps: "candidate-artifact",
        lambda req, art: GateResult(test, "test result", "ci://1"),
        lambda req, art: GateResult(review, "review result", "review://1"),
        lambda req, art: GateResult(verify, "verification result", "eval://1"))

def test_success_waits_for_human_approval():
    result = flow().run(request())
    assert result.status == "awaiting_approval" and not result.release_authorized

def test_human_approval_authorizes_only_release_gate():
    result = flow().run(request(), human_approval=True)
    assert result.status == "release_authorized" and result.release_authorized
    assert "no merge or deployment" in result.trace[-1].summary

@pytest.mark.parametrize(("kwargs", "stage"), [
    ({"test": False}, "automated_tests"), ({"review": False}, "independent_review"),
    ({"verify": False}, "acceptance_verification"), ({"plan": ()}, "planning")])
def test_failed_gate_blocks(kwargs, stage):
    result = flow(**kwargs).run(request(), human_approval=True)
    assert result.status == "blocked" and not result.release_authorized
    assert result.trace[-1].stage == stage

def test_high_risk_cannot_disable_approval():
    with pytest.raises(ValueError, match="must require human approval"):
        flow().run(request(risk_level="critical", approval_required=False))

def test_acceptance_criteria_required():
    with pytest.raises(ValueError, match="acceptance criterion"):
        flow().run(request(acceptance_criteria=()))

def test_artifact_fingerprint():
    assert flow().run(request()).artifact_sha256 == sha256(b"candidate-artifact").hexdigest()

def test_empty_artifact_blocks():
    pipeline = AINativeSDLCOrchestrator(lambda r: ("step",), lambda r, p: " ",
        lambda r, a: GateResult(True, "ok"), lambda r, a: GateResult(True, "ok"),
        lambda r, a: GateResult(True, "ok"))
    assert pipeline.run(request()).status == "blocked"

def test_approval_not_self_granted():
    result = flow().run(request(), human_approval=False)
    assert result.approval_required and not result.approval_granted

def test_unknown_risk_rejected():
    with pytest.raises(ValueError, match="Unsupported risk"):
        flow().run(request(risk_level="extreme"))

def test_gate_requires_typed_evidence():
    pipeline = AINativeSDLCOrchestrator(lambda r: ("step",), lambda r, p: "candidate",
        lambda r, a: True, lambda r, a: GateResult(True, "ok"), lambda r, a: GateResult(True, "ok"))
    with pytest.raises(TypeError, match="must return GateResult"):
        pipeline.run(request())


def test_root_cli_exposes_ai_native_sdlc_demo():
    from ai_native_portfolio.cli import demo
    result = demo("ai-native-sdlc")
    assert result["repository_impact"]["affected_tests"] == ("tests.test_api",)
    assert result["sdlc"]["status"] == "awaiting_approval"
    assert result["sdlc"]["release_authorized"] is False
    assert result["workspace"]["valid"] is True
    assert result["workspace"]["file_count"] == 2
    assert result["attestation"]["verification"]["valid"] is True
    assert result["attestation"]["private_key_persisted"] is False
    assert result["sbom"]["validation"]["valid"] is True
    assert result["sbom"]["policy"]["passed"] is True
    assert any(
        material["name"] == "cyclonedx-sbom-1.5" and material["sha256"] == result["sbom"]["sha256"]
        for material in result["attestation"]["envelope"]["predicate"]["materials"]
    )
    assert any("tests.test_api" in step for step in result["sdlc"]["plan"])
