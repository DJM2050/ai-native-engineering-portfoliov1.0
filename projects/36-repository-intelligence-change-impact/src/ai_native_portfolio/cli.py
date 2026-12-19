from __future__ import annotations
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .repo_intelligence import RepositoryAnalyzer

def demo() -> dict:
    with TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "service.py").write_text("def calculate(x): return x + 1\n", encoding="utf-8")
        (root / "api.py").write_text("from service import calculate\ndef handle(x): return calculate(x)\n", encoding="utf-8")
        tests = root / "tests"
        tests.mkdir()
        (tests / "test_api.py").write_text("from api import handle\ndef test_handle(): assert handle(1) == 2\n", encoding="utf-8")
        snapshot = RepositoryAnalyzer(root).scan()
        return snapshot.analyze_changes(["service.py"]).to_dict()

def main() -> None:
    print(json.dumps(demo(), indent=2))

if __name__ == "__main__":
    main()
