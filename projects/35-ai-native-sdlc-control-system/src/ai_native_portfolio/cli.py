from __future__ import annotations
import json
from .sdlc_orchestrator import AINativeSDLCOrchestrator, GateResult, SDLCRequest

def demo() -> dict:
    flow = AINativeSDLCOrchestrator(
        planner=lambda req: ("inspect repository", "implement scoped change", "run tests",
                             "independent review", "verify acceptance"),
        implementer=lambda req, plan: "synthetic-candidate-artifact",
        tester=lambda req, art: GateResult(True, "Synthetic tests passed", "test://local/35"),
        reviewer=lambda req, art: GateResult(True, "Independent review passed", "review://local/35"),
        verifier=lambda req, art: GateResult(True, "Acceptance verified", "eval://local/35"))
    req = SDLCRequest("DEMO-35", "Demonstrate a governed AI-native delivery gate",
        "synthetic/example-service", "synthetic-base-sha",
        ("tests pass", "review passes", "acceptance verified"), "medium", True)
    return flow.run(req).to_dict()

def main() -> None:
    print(json.dumps(demo(), indent=2))

if __name__ == "__main__":
    main()
