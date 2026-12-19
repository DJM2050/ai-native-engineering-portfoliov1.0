from __future__ import annotations

from dataclasses import asdict, dataclass, field
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory


CODE_SUFFIXES = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt", ".swift"}
BLOCKED_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".keystore", ".jks"}
BLOCKED_NAMES = {".env", "credentials.json", "secrets.json", "id_rsa", "id_ed25519", "token.txt"}


class WorkspacePolicyError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class WorkspacePolicy:
    allowed_prefixes: tuple[str, ...] = ("src", "tests", "docs", "configs", "examples")
    allowed_extensions: tuple[str, ...] = (
        ".py", ".md", ".json", ".yaml", ".yml", ".toml", ".txt", ".sh", ".sql",
        ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt", ".swift", ".html", ".css",
    )
    max_files: int = 50
    max_file_bytes: int = 131072
    max_total_bytes: int = 1048576
    require_tests_for_code_changes: bool = True
    reject_symlinks: bool = True


@dataclass(frozen=True, slots=True)
class StagedFile:
    path: str
    size_bytes: int
    sha256: str


@dataclass(frozen=True, slots=True)
class WorkspaceReport:
    valid: bool
    file_count: int
    total_bytes: int
    test_evidence_present: bool
    violations: tuple[str, ...]
    manifest: tuple[StagedFile, ...]

    def to_dict(self) -> dict:
        return asdict(self)


class WorkspaceSession:
    """File-staging boundary for agent output; deliberately does not execute code."""

    def __init__(self, root: str | Path, policy: WorkspacePolicy | None = None) -> None:
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.policy = policy or WorkspacePolicy()
        self._staged: dict[str, StagedFile] = {}
        self._temporary: TemporaryDirectory | None = None
        self._closed = False

    @classmethod
    def temporary(cls, policy: WorkspacePolicy | None = None) -> "WorkspaceSession":
        temporary = TemporaryDirectory(prefix="ai-native-agent-workspace-")
        session = cls(temporary.name, policy)
        session._temporary = temporary
        return session

    @staticmethod
    def _normalize(relative_path: str) -> PurePosixPath:
        if not relative_path or "\\" in relative_path:
            raise WorkspacePolicyError("Path must be a non-empty POSIX repository-relative path")
        path = PurePosixPath(relative_path)
        if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
            raise WorkspacePolicyError("Absolute paths and traversal segments are not allowed")
        return path

    def _validate_path(self, relative_path: str) -> tuple[PurePosixPath, Path]:
        path = self._normalize(relative_path)
        if not path.parts or path.parts[0] not in self.policy.allowed_prefixes:
            raise WorkspacePolicyError("Path is outside the allowed workspace prefixes")
        name = path.name.lower()
        if name in BLOCKED_NAMES or name.startswith(".env.") or Path(name).suffix in BLOCKED_SUFFIXES:
            raise WorkspacePolicyError("Credential and secret-bearing file names are blocked")
        if Path(name).suffix not in self.policy.allowed_extensions:
            raise WorkspacePolicyError("File extension is not allowed by workspace policy")
        target = self.root.joinpath(*path.parts)
        if self.policy.reject_symlinks:
            cursor = self.root
            for part in path.parts:
                cursor = cursor / part
                if cursor.is_symlink():
                    raise WorkspacePolicyError("Symlink paths are not allowed")
        resolved = target.resolve(strict=False)
        if self.root not in resolved.parents:
            raise WorkspacePolicyError("Resolved path escapes the workspace root")
        return path, target

    def stage_file(self, relative_path: str, content: str) -> StagedFile:
        if self._closed:
            raise RuntimeError("Workspace session is closed")
        path, target = self._validate_path(relative_path)
        if not isinstance(content, str):
            raise TypeError("Workspace content must be text")
        payload = content.encode("utf-8")
        if len(payload) > self.policy.max_file_bytes:
            raise WorkspacePolicyError("File exceeds max_file_bytes")
        key = path.as_posix()
        current_total = sum(item.size_bytes for item in self._staged.values())
        prior = self._staged.get(key)
        proposed_total = current_total - (prior.size_bytes if prior else 0) + len(payload)
        if prior is None and len(self._staged) >= self.policy.max_files:
            raise WorkspacePolicyError("Workspace exceeds max_files")
        if proposed_total > self.policy.max_total_bytes:
            raise WorkspacePolicyError("Workspace exceeds max_total_bytes")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        record = StagedFile(key, len(payload), sha256(payload).hexdigest())
        self._staged[key] = record
        return record

    def validate(self) -> WorkspaceReport:
        violations: list[str] = []
        manifest: list[StagedFile] = []
        total_bytes = 0
        for relative, recorded in sorted(self._staged.items()):
            try:
                _, target = self._validate_path(relative)
            except WorkspacePolicyError as exc:
                violations.append(f"{relative}: {exc}")
                continue
            if not target.is_file():
                violations.append(f"{relative}: staged file is missing or not a regular file")
                continue
            payload = target.read_bytes()
            actual = StagedFile(relative, len(payload), sha256(payload).hexdigest())
            manifest.append(actual)
            total_bytes += actual.size_bytes
            if actual.sha256 != recorded.sha256:
                violations.append(f"{relative}: file changed after staging")
            if actual.size_bytes > self.policy.max_file_bytes:
                violations.append(f"{relative}: file exceeds max_file_bytes")
        if len(manifest) > self.policy.max_files:
            violations.append("Workspace exceeds max_files")
        if total_bytes > self.policy.max_total_bytes:
            violations.append("Workspace exceeds max_total_bytes")
        has_code = any(Path(item.path).suffix in CODE_SUFFIXES for item in manifest)
        has_tests = any(
            Path(item.path).parts[0] == "tests" or Path(item.path).name.startswith("test_")
            for item in manifest
        )
        if self.policy.require_tests_for_code_changes and has_code and not has_tests:
            violations.append("Code changes require at least one staged test file")
        return WorkspaceReport(
            valid=not violations,
            file_count=len(manifest),
            total_bytes=total_bytes,
            test_evidence_present=has_tests,
            violations=tuple(violations),
            manifest=tuple(manifest),
        )

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._temporary is not None:
            self._temporary.cleanup()

    def __enter__(self) -> "WorkspaceSession":
        if self._closed:
            raise RuntimeError("Workspace session is closed")
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()
