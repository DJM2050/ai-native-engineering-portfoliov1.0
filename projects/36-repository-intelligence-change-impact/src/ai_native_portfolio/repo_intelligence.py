from __future__ import annotations

import ast
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from pathlib import Path


EXCLUDED_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build", ".tox", ".mypy_cache", ".pytest_cache"}


@dataclass(frozen=True, slots=True)
class ChangeImpact:
    changed_paths: tuple[str, ...]
    changed_modules: tuple[str, ...]
    impacted_modules: tuple[str, ...]
    affected_tests: tuple[str, ...]
    uncovered_modules: tuple[str, ...]
    unknown_paths: tuple[str, ...]
    parse_errors: tuple[str, ...]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class RepositorySnapshot:
    root: str
    dependencies: dict[str, tuple[str, ...]]
    path_to_module: dict[str, str]
    test_modules: tuple[str, ...]
    parse_errors: tuple[str, ...]

    def analyze_changes(self, changed_paths: tuple[str, ...] | list[str]) -> ChangeImpact:
        changed_modules: set[str] = set()
        unknown_paths: set[str] = set()
        normalized: set[str] = set()
        for value in changed_paths:
            candidate = Path(value)
            if candidate.is_absolute() or ".." in candidate.parts:
                raise ValueError(f"Changed path must be repository-relative: {value}")
            path = candidate.as_posix()
            normalized.add(path)
            module = self.path_to_module.get(path)
            if module is None:
                unknown_paths.add(path)
            else:
                changed_modules.add(module)

        reverse: dict[str, set[str]] = defaultdict(set)
        for module, imports in self.dependencies.items():
            for dependency in imports:
                reverse[dependency].add(module)

        impacted = set(changed_modules)
        queue = deque(changed_modules)
        while queue:
            current = queue.popleft()
            for dependent in reverse.get(current, set()):
                if dependent not in impacted:
                    impacted.add(dependent)
                    queue.append(dependent)

        affected_tests = {
            test for test in self.test_modules
            if test in impacted or bool(set(self.dependencies.get(test, ())) & impacted)
        }
        covered_modules: set[str] = set()
        for test in affected_tests:
            pending = list(self.dependencies.get(test, ()))
            visited: set[str] = set()
            while pending:
                dependency = pending.pop()
                if dependency in visited:
                    continue
                visited.add(dependency)
                pending.extend(self.dependencies.get(dependency, ()))
            covered_modules.update(visited & impacted)
        covered_modules.update(affected_tests & impacted)
        uncovered = {
            module for module in impacted
            if module not in self.test_modules and module not in covered_modules
        }

        return ChangeImpact(
            changed_paths=tuple(sorted(normalized)),
            changed_modules=tuple(sorted(changed_modules)),
            impacted_modules=tuple(sorted(impacted)),
            affected_tests=tuple(sorted(affected_tests)),
            uncovered_modules=tuple(sorted(uncovered)),
            unknown_paths=tuple(sorted(unknown_paths)),
            parse_errors=self.parse_errors,
        )


class RepositoryAnalyzer:
    """Build a deterministic Python import graph and estimate test impact."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise ValueError(f"Repository root is not a directory: {self.root}")

    @staticmethod
    def _scope_prefix(relative: Path) -> str:
        if len(relative.parts) >= 2 and relative.parts[0] == "projects":
            return "project_" + relative.parts[1].replace("-", "_")
        return ""

    @staticmethod
    def _module_name(relative: Path) -> str:
        parts = list(relative.with_suffix("").parts)
        scope = ""
        if len(parts) >= 3 and parts[0] == "projects":
            scope = "project_" + parts[1].replace("-", "_")
            parts = parts[2:]
            if parts and parts[0] == "src":
                parts = parts[1:]
        if parts and parts[-1] == "__init__":
            parts.pop()
        module = ".".join(parts)
        return f"{scope}.{module}" if scope and module else scope or module

    @staticmethod
    def _local_imports(tree: ast.AST, module: str, relative: Path, known: set[str]) -> tuple[str, ...]:
        found: set[str] = set()
        scope = RepositoryAnalyzer._scope_prefix(relative)

        def scoped(candidate: str) -> str:
            if scope and (candidate == "ai_native_portfolio" or candidate.startswith("ai_native_portfolio.")):
                return f"{scope}.{candidate}"
            return candidate
        if relative.name == "__init__.py":
            package_parts = module.split(".") if module else []
        else:
            package_parts = module.split(".")[:-1]

        def add_candidate(candidate: str) -> None:
            candidate = candidate.strip(".")
            while candidate:
                if candidate in known:
                    found.add(candidate)
                    return
                candidate = candidate.rpartition(".")[0]

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    add_candidate(scoped(alias.name))
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    keep = max(0, len(package_parts) - (node.level - 1))
                    base_parts = package_parts[:keep]
                    if node.module:
                        base_parts.extend(node.module.split("."))
                    base = ".".join(base_parts)
                else:
                    base = node.module or ""
                if base:
                    base = scoped(base)
                    add_candidate(base)
                    for alias in node.names:
                        if alias.name != "*":
                            add_candidate(f"{base}.{alias.name}")
                else:
                    for alias in node.names:
                        if alias.name != "*":
                            add_candidate(".".join(package_parts + [alias.name]))
        return tuple(sorted(found))

    def scan(self) -> RepositorySnapshot:
        source_files = []
        for path in self.root.rglob("*.py"):
            relative = path.relative_to(self.root)
            if any(part in EXCLUDED_DIRS for part in relative.parts):
                continue
            resolved = path.resolve()
            if self.root not in resolved.parents and resolved != self.root:
                continue
            source_files.append((relative, path))

        module_paths: dict[str, Path] = {}
        path_to_module: dict[str, str] = {}
        for relative, path in sorted(source_files, key=lambda item: item[0].as_posix()):
            module = self._module_name(relative)
            if not module:
                continue
            if module in module_paths:
                continue
            module_paths[module] = path
            path_to_module[relative.as_posix()] = module

        known = set(module_paths)
        dependencies: dict[str, tuple[str, ...]] = {}
        parse_errors: list[str] = []
        test_modules: list[str] = []
        for relative, path in sorted(source_files, key=lambda item: item[0].as_posix()):
            module = path_to_module.get(relative.as_posix())
            if module is None:
                continue
            if "tests" in relative.parts or relative.name.startswith("test_"):
                test_modules.append(module)
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=relative.as_posix())
            except (SyntaxError, UnicodeDecodeError) as exc:
                parse_errors.append(f"{relative.as_posix()}: {type(exc).__name__}")
                dependencies[module] = ()
                continue
            dependencies[module] = self._local_imports(tree, module, relative, known)

        return RepositorySnapshot(
            root=str(self.root),
            dependencies=dependencies,
            path_to_module=path_to_module,
            test_modules=tuple(sorted(set(test_modules))),
            parse_errors=tuple(sorted(parse_errors)),
        )
