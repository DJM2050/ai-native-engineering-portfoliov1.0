from __future__ import annotations
from dataclasses import asdict, dataclass
from hashlib import sha256
from typing import Callable, Sequence

@dataclass(frozen=True, slots=True)
class SDLCRequest:
    change_id: str
    objective: str
    repository: str
    base_commit: str
    acceptance_criteria: tuple[str, ...]
    risk_level: str = "medium"
    approval_required: bool = True

@dataclass(frozen=True, slots=True)
class GateResult:
    passed: bool
    summary: str
    evidence_ref: str = ""

@dataclass(frozen=True, slots=True)
class SDLCStage:
    stage: str
    status: str
    summary: str
    evidence_ref: str = ""

@dataclass(frozen=True, slots=True)
class SDLCResult:
    change_id: str
    status: str
    plan: tuple[str, ...]
    artifact_sha256: str
    approval_required: bool
    approval_granted: bool
    release_authorized: bool
    trace: tuple[SDLCStage, ...]

    def to_dict(self) -> dict:
        return asdict(self)

Planner = Callable[[SDLCRequest], Sequence[str]]
Implementer = Callable[[SDLCRequest, tuple[str, ...]], str]
Gate = Callable[[SDLCRequest, str], GateResult]

class AINativeSDLCOrchestrator:
    """Deterministic SDLC gates; never executes code, merges or deploys."""
    ALLOWED_RISKS = {"low", "medium", "high", "critical"}

    def __init__(self, planner: Planner, implementer: Implementer, tester: Gate, reviewer: Gate, verifier: Gate) -> None:
        self.planner, self.implementer = planner, implementer
        self.tester, self.reviewer, self.verifier = tester, reviewer, verifier

    @staticmethod
    def _validate(request: SDLCRequest) -> None:
        required = {"change_id": request.change_id, "objective": request.objective,
                    "repository": request.repository, "base_commit": request.base_commit}
        missing = [name for name, value in required.items() if not value.strip()]
        if missing:
            raise ValueError(f"Missing required request fields: {', '.join(missing)}")
        if not request.acceptance_criteria or any(not item.strip() for item in request.acceptance_criteria):
            raise ValueError("At least one non-empty acceptance criterion is required")
        if request.risk_level not in AINativeSDLCOrchestrator.ALLOWED_RISKS:
            raise ValueError(f"Unsupported risk level: {request.risk_level}")
        if request.risk_level in {"high", "critical"} and not request.approval_required:
            raise ValueError("High and critical changes must require human approval")

    @staticmethod
    def _result(request, status, plan, digest, approval, authorized, trace):
        return SDLCResult(request.change_id, status, plan, digest, request.approval_required,
                          approval, authorized, tuple(trace))

    def run(self, request: SDLCRequest, *, human_approval: bool = False) -> SDLCResult:
        self._validate(request)
        trace: list[SDLCStage] = []
        plan = tuple(item.strip() for item in self.planner(request) if item and item.strip())
        if not plan:
            trace.append(SDLCStage("planning", "blocked", "Planner returned no actionable steps"))
            return self._result(request, "blocked", plan, "", human_approval, False, trace)
        trace.append(SDLCStage("planning", "passed", f"Produced {len(plan)} scoped implementation steps"))
        artifact = self.implementer(request, plan)
        if not isinstance(artifact, str) or not artifact.strip():
            trace.append(SDLCStage("implementation", "blocked", "Implementation adapter returned an empty artifact"))
            return self._result(request, "blocked", plan, "", human_approval, False, trace)
        digest = sha256(artifact.encode("utf-8")).hexdigest()
        trace.append(SDLCStage("implementation", "passed", "Candidate fingerprint recorded", digest))
        for stage, gate in (("automated_tests", self.tester), ("independent_review", self.reviewer),
                            ("acceptance_verification", self.verifier)):
            result = gate(request, artifact)
            if not isinstance(result, GateResult):
                raise TypeError(f"{stage} adapter must return GateResult")
            trace.append(SDLCStage(stage, "passed" if result.passed else "blocked",
                                   result.summary, result.evidence_ref))
            if not result.passed:
                return self._result(request, "blocked", plan, digest, human_approval, False, trace)
        if request.approval_required and not human_approval:
            trace.append(SDLCStage("human_approval", "pending", "Explicit human release approval is required"))
            return self._result(request, "awaiting_approval", plan, digest, False, False, trace)
        if request.approval_required:
            trace.append(SDLCStage("human_approval", "approved", "Human approval explicitly supplied by caller"))
        trace.append(SDLCStage("release_gate", "authorized",
                               "Candidate authorized for separate release operation; no merge or deployment performed"))
        return self._result(request, "release_authorized", plan, digest, human_approval, True, trace)
