from __future__ import annotations
import hashlib, json, re, tomllib, uuid
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any

CYCLONEDX_VERSION = "1.5"
SERIAL_NAMESPACE = uuid.UUID("e2c3a14b-3e0b-4d93-a3b7-2a7b14a1e8e0")

class SBOMError(ValueError):
    pass

def _normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()

def parse_requirement(line: str) -> dict[str, Any] | None:
    raw = line.split("#", 1)[0].strip()
    if not raw or raw.startswith("#"):
        return None
    if raw.startswith(("-r ", "--requirement", "-e ", "--editable")):
        raise SBOMError(f"Nested includes and editable requirements need pre-resolution: {raw}")
    marker = None
    if ";" in raw:
        raw, marker = (part.strip() for part in raw.split(";", 1))
    match = re.match(r"^([A-Za-z0-9][A-Za-z0-9_.-]*)(?:\[[^\]]+\])?\s*(.*)$", raw)
    if not match:
        raise SBOMError(f"Unsupported requirement syntax: {line.strip()}")
    name, constraint = match.groups()
    name = _normalize_name(name)
    exact = re.search(r"(?:^|,)\s*==\s*([A-Za-z0-9][A-Za-z0-9.!+_-]*)", constraint)
    version = exact.group(1) if exact else None
    result = {"name": name, "version": version, "constraint": constraint.strip() or "unspecified"}
    if marker:
        result["marker"] = marker
    return result

def read_requirements(path: str | Path) -> list[dict[str, Any]]:
    items = [parse_requirement(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    return [item for item in items if item is not None]


def read_lockfile(path: str | Path) -> list[dict[str, Any]]:
    """Read a strict pip-compile-style lock: exact pins plus optional SHA-256 hashes.

    Package ancestry is not encoded by this parser; callers must not infer dependency edges.
    """
    packages: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    def finish() -> None:
        nonlocal current
        if current is not None:
            current["hashes"] = sorted(set(current.get("hashes", [])))
            packages.append(current)
            current = None

    for number, raw_line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        continued = line.endswith("\\")
        if continued:
            line = line[:-1].strip()
        if not line:
            continue
        tokens = line.split()
        requirement_token = None
        hash_tokens: list[str] = []
        if tokens[0].startswith("--hash="):
            hash_tokens = tokens
        else:
            hash_tokens = [token for token in tokens if token.startswith("--hash=")]
            requirement_parts = [token for token in tokens if not token.startswith("--hash=")]
            requirement_token = " ".join(requirement_parts)
        if requirement_token is not None:
            finish()
            if requirement_token.startswith("-"):
                raise SBOMError(f"Unsupported lockfile directive on line {number}: {requirement_token}")
            parsed = parse_requirement(requirement_token)
            if parsed is None or not parsed.get("version") or not parsed.get("constraint", "").startswith("=="):
                raise SBOMError(f"Lockfile package must be exactly pinned on line {number}: {requirement_token}")
            if parsed["constraint"] != f"=={parsed['version']}":
                raise SBOMError(f"Lockfile package has unsupported version constraint on line {number}: {requirement_token}")
            current = {**parsed, "source": "resolved-lockfile", "hashes": []}
        if hash_tokens:
            if current is None:
                raise SBOMError(f"Hash without a preceding package on line {number}")
            for token in hash_tokens:
                if not token.startswith("--hash=sha256:"):
                    raise SBOMError(f"Only SHA-256 lockfile hashes are supported on line {number}: {token}")
                digest = token.split(":", 1)[1].lower()
                if not re.fullmatch(r"[0-9a-f]{64}", digest):
                    raise SBOMError(f"Invalid SHA-256 hash on line {number}")
                current["hashes"].append(digest)
        if not continued and requirement_token is None and not hash_tokens:
            raise SBOMError(f"Unsupported lockfile syntax on line {number}: {raw_line}")
    finish()
    if not packages:
        raise SBOMError("Lockfile contains no resolved packages")
    return packages

def read_pyproject(path: str | Path) -> tuple[dict[str, str], list[dict[str, Any]]]:
    payload = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    project = payload.get("project", {})
    root = {"name": project.get("name", Path(path).parent.name), "version": project.get("version", "0.0.0")}
    requirements = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        requirements.extend(group)
    components = [parse_requirement(item) for item in requirements]
    return root, [item for item in components if item is not None]

def read_environment() -> list[dict[str, Any]]:
    """Inventory installed Python distributions; dependency edges are intentionally unknown."""
    inventory = []
    for dist in metadata.distributions():
        name = dist.metadata.get("Name")
        version = dist.version
        if not name or not version:
            continue
        item: dict[str, Any] = {
            "name": _normalize_name(name),
            "version": version,
            "constraint": f"installed=={version}",
            "source": "installed-python-environment",
        }
        license_value = dist.metadata.get("License-Expression") or dist.metadata.get("License")
        if license_value:
            item["declared_license_metadata"] = license_value.strip()
        inventory.append(item)
    inventory.sort(key=lambda item: (item["name"], item["version"]))
    seen: dict[str, str] = {}
    for item in inventory:
        prior = seen.get(item["name"])
        if prior is not None and prior != item["version"]:
            raise SBOMError(f"Multiple installed versions found for {item['name']}: {prior}, {item['version']}")
        seen[item["name"]] = item["version"]
    return inventory

def _purl(name: str, version: str | None) -> str:
    return f"pkg:pypi/{name}" + (f"@{version}" if version else "")

def build_sbom(root: dict[str, str], dependencies: list[dict[str, Any]], *, timestamp: str | None = None, root_dependencies: bool = True, inventory_mode: str | None = None) -> dict[str, Any]:
    normalized = sorted(dependencies, key=lambda item: (item["name"], item.get("version") or "", item.get("constraint", "")))
    by_name: dict[str, dict[str, Any]] = {}
    for item in normalized:
        prior = by_name.get(item["name"])
        if prior is not None and (prior.get("version") != item.get("version") or prior.get("constraint") != item.get("constraint")):
            raise SBOMError(f"Conflicting dependency declarations for {item['name']}")
        if prior is not None:
            merged = dict(prior)
            merged["hashes"] = sorted(set(prior.get("hashes", [])) | set(item.get("hashes", [])))
            by_name[item["name"]] = merged
        else:
            by_name[item["name"]] = item
    components = []
    refs = []
    for name, item in sorted(by_name.items()):
        version = item.get("version")
        ref = _purl(name, version)
        properties = [{"name": "dependency:constraint", "value": item.get("constraint", "unspecified")}]
        if item.get("source"):
            properties.append({"name": "inventory:source", "value": item["source"]})
        if item.get("declared_license_metadata"):
            properties.append({"name": "license:declared-metadata", "value": item["declared_license_metadata"]})
        if item.get("marker"):
            properties.append({"name": "dependency:environment-marker", "value": item["marker"]})
        component = {"type": "library", "name": name, "bom-ref": ref, "purl": ref, "properties": properties}
        if version:
            component["version"] = version
        if item.get("hashes"):
            component["hashes"] = [{"alg": "SHA-256", "content": digest} for digest in sorted(set(item["hashes"]))]
        components.append(component)
        refs.append(ref)
    root_name = _normalize_name(root["name"])
    root_ref = _purl(root_name, root.get("version"))
    identity = json.dumps({"root": root_ref, "components": refs}, sort_keys=True, separators=(",", ":"))
    serial = "urn:uuid:" + str(uuid.uuid5(SERIAL_NAMESPACE, identity))
    generated_at = timestamp or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    metadata_block: dict[str, Any] = {"timestamp": generated_at, "component": {"type": "application", "name": root["name"], "version": root.get("version", "0.0.0"), "bom-ref": root_ref, "purl": root_ref}}
    if inventory_mode:
        metadata_block["properties"] = [{"name": "inventory:mode", "value": inventory_mode}, {"name": "inventory:dependency-relationships", "value": "not-asserted"}]
    dependency_graph = ([{"ref": root_ref, "dependsOn": refs}] if root_dependencies else [{"ref": root_ref, "dependsOn": []}])
    dependency_graph.extend({"ref": ref, "dependsOn": []} for ref in refs)
    return {"bomFormat": "CycloneDX", "specVersion": CYCLONEDX_VERSION, "serialNumber": serial, "version": 1, "metadata": metadata_block, "components": components, "dependencies": dependency_graph}

def evaluate_policy(sbom: dict[str, Any], *, require_pinned: bool = True, denied_packages: tuple[str, ...] = ()) -> dict[str, Any]:
    violations = []
    denied = {_normalize_name(name) for name in denied_packages}
    components = sbom.get("components", [])
    for item in components:
        name = item.get("name", "")
        if name in denied:
            violations.append(f"denied package: {name}")
        if require_pinned and not item.get("version"):
            violations.append(f"dependency is not exactly pinned: {name}")
    return {"passed": not violations, "component_count": len(components), "violations": violations,
            "checks": {"pinned_versions_required": require_pinned, "denied_packages": sorted(denied)}}

def validate_sbom(sbom: dict[str, Any]) -> dict[str, Any]:
    errors = []
    if sbom.get("bomFormat") != "CycloneDX": errors.append("bomFormat must be CycloneDX")
    if sbom.get("specVersion") != CYCLONEDX_VERSION: errors.append("specVersion must be 1.5")
    if not sbom.get("serialNumber", "").startswith("urn:uuid:"): errors.append("serialNumber must be a UUID URN")
    if not isinstance(sbom.get("components"), list): errors.append("components must be a list")
    refs = {item.get("bom-ref") for item in sbom.get("components", [])}
    root_ref = sbom.get("metadata", {}).get("component", {}).get("bom-ref")
    for component in sbom.get("components", []):
        for digest in component.get("hashes", []):
            if digest.get("alg") != "SHA-256" or not re.fullmatch(r"[0-9a-f]{64}", digest.get("content", "")):
                errors.append(f"component has an invalid SHA-256 hash: {component.get('name', 'unknown')}")
    for edge in sbom.get("dependencies", []):
        if edge.get("ref") not in refs and edge.get("ref") != root_ref:
            errors.append("dependency graph references an unknown component")
        if any(ref not in refs for ref in edge.get("dependsOn", [])):
            errors.append("dependency edge references an unknown component")
    return {"valid": not errors, "errors": errors}

def sbom_digest(sbom: dict[str, Any]) -> str:
    canonical = json.dumps(sbom, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
