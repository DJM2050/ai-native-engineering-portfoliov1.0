from hashlib import sha256
import pytest
from ai_native_portfolio.sdlc_orchestrator import AINativeSDLCOrchestrator, GateResult, SDLCRequest

def request(**overrides):
    values = dict(change_id="CHG-001", objective="Add validated API endpoint",
                  repository="example/service", base_commit="abc123",
                  acceptance_criteria=("valid input succeeds", "invalid input rejected"),
                  risk_level="medium", approval_required=True)
    values.update(overrides)
    return SDLCRequest(**values)

def orchestrator(*, test=True, review=True, verify=True, plan=("inspect", "implement", "validate")):
    return AINativeSDLCOrchestrator(
        planner=lambda req: plan,
        implementer=lambda req, steps: "candidate-artifact",
        tester=lambda req, artifact: GateResult(test, "tests passed" if test else "tests failed", "ci://run/1"),
        reviewer=lambda req, artifact: GateResult(review, "review passed" if review else "review rejected", "review://1"),
        verifier=lambda req, artifact: GateResult(verify, "acceptance passed" if verify else "acceptance failed", "eval://1"))

def test_successful_pipeline_waits_for_human_approval():
    result = orchestrator().run(request())
    assert result.status == "awaiting_approval" and not result.release_authorized
    assert result.trace[-1].stage == "human_approval" and result.trace[-1].status == "pending"

def test_explicit_human_approval_authorizes_release_gate_only():
    result = orchestrator().run(request(), human_approval=True)
    assert result.status == "release_authorized" and result.release_authorized
    assert result.trace[-1].stage == "release_gate"
    assert "no merge or deployment" in result.trace[-1].summary

@pytest.mark.parametrize(("kwargs", "stage"), [
    ({"test": False}, "automated_tests"), ({"review": False}, "independent_review"),
    ({"verify": False}, "acceptance_verification"), ({"plan": ()}, "planning")])
def test_failed_gate_blocks_promotion(kwargs, stage):
    result = orchestrator(**kwargs).run(request(), human_approval=True)
    assert result.status == "blocked" and not result.release_authorized
    assert result.trace[-1].stage == stage and result.trace[-1].status == "blocked"

def test_high_risk_change_cannot_disable_approval():
    with pytest.raises(ValueError, match="must require human approval"):
        orchestrator().run(request(risk_level="critical", approval_required=False))

def test_invalid_request_requires_acceptance_criteria():
    with pytest.raises(ValueError, match="acceptance criterion"):
        orchestrator().run(request(acceptance_criteria=()))

def test_artifact_fingerprint_is_deterministic():
    assert orchestrator().run(request()).artifact_sha256 == sha256(b"candidate-artifact").hexdigest()

def test_empty_implementation_is_blocked():
    flow = AINativeSDLCOrchestrator(lambda req: ("implement",), lambda req, steps: " ",
        lambda req, art: GateResult(True, "ok"), lambda req, art: GateResult(True, "ok"),
        lambda req, art: GateResult(True, "ok"))
    result = flow.run(request())
    assert result.status == "blocked" and result.trace[-1].stage == "implementation"

def test_approval_is_not_self_granted():
    result = orchestrator().run(request(), human_approval=False)
    assert result.approval_required and not result.approval_granted and not result.release_authorized

def test_unknown_risk_level_is_rejected():
    with pytest.raises(ValueError, match="Unsupported risk"):
        orchestrator().run(request(risk_level="extreme"))

def test_gate_must_return_typed_evidence():
    flow = AINativeSDLCOrchestrator(lambda req: ("implement",), lambda req, steps: "candidate",
        lambda req, art: True, lambda req, art: GateResult(True, "ok"), lambda req, art: GateResult(True, "ok"))
    with pytest.raises(TypeError, match="must return GateResult"):
        flow.run(request())
