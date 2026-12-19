from ai_native_portfolio.agent_workspace import WorkspaceSession

if __name__ == "__main__":
    with WorkspaceSession.temporary() as workspace:
        workspace.stage_file("src/example.py", "def run(): return True")
        workspace.stage_file("tests/test_example.py", "def test_run(): assert True")
        report = workspace.validate()
        print(f"Workspace valid: {report.valid}; files: {report.file_count}")
