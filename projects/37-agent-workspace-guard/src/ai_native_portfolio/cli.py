from __future__ import annotations
import json
from .agent_workspace import WorkspaceSession

def demo() -> dict:
    with WorkspaceSession.temporary() as workspace:
        workspace.stage_file("src/service.py", "def run(): return True")
        workspace.stage_file("tests/test_service.py", "def test_run(): assert True")
        return workspace.validate().to_dict()

def main() -> None:
    print(json.dumps(demo(), indent=2))

if __name__ == "__main__":
    main()
