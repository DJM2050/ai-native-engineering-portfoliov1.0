from __future__ import annotations
import argparse, json, tempfile
from pathlib import Path
from .sbom import build_sbom, evaluate_policy, read_environment, read_lockfile, read_requirements, validate_sbom, sbom_digest, verify_artifacts
from .provenance import load_policy, verify_github_attestation

def demo() -> dict:
    with tempfile.TemporaryDirectory(prefix="sbom-demo-") as directory:
        req = Path(directory) / "requirements.txt"
        req.write_text("cryptography==50.0.0\npytest==9.2.0\n", encoding="utf-8")
        bom = build_sbom({"name": "synthetic-agent-service", "version": "0.1.0"}, read_requirements(req), timestamp="2026-12-19T00:00:00Z")
        return {"sbom": bom, "validation": validate_sbom(bom), "policy": evaluate_policy(bom), "sha256": sbom_digest(bom)}

def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Generate and validate CycloneDX dependency SBOMs")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("demo")
    generate = sub.add_parser("generate")
    generate.add_argument("--requirements", type=Path, required=True)
    generate.add_argument("--name", required=True)
    generate.add_argument("--version", required=True)
    generate.add_argument("--output", type=Path, required=True)
    environment = sub.add_parser("environment", help="Inventory installed Python distributions without asserting dependency edges")
    environment.add_argument("--name", default="python-runtime-environment")
    environment.add_argument("--version", default="0.0.0")
    environment.add_argument("--output", type=Path, required=True)
    lockfile = sub.add_parser("lockfile", help="Generate an SBOM from a strict pip-compile-style resolved lockfile")
    lockfile.add_argument("--lockfile", type=Path, required=True)
    lockfile.add_argument("--name", required=True)
    lockfile.add_argument("--version", required=True)
    lockfile.add_argument("--output", type=Path, required=True)
    verify = sub.add_parser("verify-artifacts", help="Verify downloaded package files against lockfile SHA-256 hashes")
    verify.add_argument("--lockfile", type=Path, required=True)
    verify.add_argument("--artifacts-dir", type=Path, required=True)
    verify.add_argument("--output", type=Path, required=True)
    provenance = sub.add_parser("verify-provenance", help="Apply repository and SLSA policy to verified GitHub CLI attestation JSON")
    provenance.add_argument("--attestation-json", type=Path, required=True)
    provenance.add_argument("--artifact", type=Path, required=True)
    provenance.add_argument("--policy", type=Path, required=True)
    provenance.add_argument("--source-commit", required=True)
    provenance.add_argument("--output", type=Path, required=True)
    check = sub.add_parser("check")
    check.add_argument("--sbom", type=Path, required=True)
    check.add_argument("--allow-unpinned", action="store_true")
    check.add_argument("--deny-package", action="append", default=[])
    args = parser.parse_args(argv)
    if args.command in (None, "demo"):
        print(json.dumps(demo(), indent=2))
        return
    if args.command == "generate":
        bom = build_sbom({"name": args.name, "version": args.version}, read_requirements(args.requirements))
    elif args.command == "environment":
        packages = read_environment()
        bom = build_sbom({"name": args.name, "version": args.version}, packages, root_dependencies=False, inventory_mode="installed-python-environment")
    elif args.command == "lockfile":
        packages = read_lockfile(args.lockfile)
        bom = build_sbom({"name": args.name, "version": args.version}, packages, root_dependencies=False, inventory_mode="resolved-lockfile")
    elif args.command == "verify-artifacts":
        result = verify_artifacts(args.lockfile, args.artifacts_dir)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({key: value for key, value in result.items() if key not in ("verified_artifacts", "unmatched_artifacts")}, indent=2))
        if not result["passed"]:
            raise SystemExit(1)
        return
    elif args.command == "verify-provenance":
        attestation_results = json.loads(args.attestation_json.read_text(encoding="utf-8"))
        result = verify_github_attestation(
            attestation_results,
            args.artifact,
            load_policy(args.policy),
            source_commit=args.source_commit,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({key: value for key, value in result.items() if key not in ("verified", "rejected")}, indent=2))
        if not result["passed"]:
            raise SystemExit(1)
        return
    elif args.command == "check":
        bom = json.loads(args.sbom.read_text(encoding="utf-8"))
        result = {"validation": validate_sbom(bom), "policy": evaluate_policy(bom, require_pinned=not args.allow_unpinned, denied_packages=tuple(args.deny_package))}
        print(json.dumps(result, indent=2))
        if not result["validation"]["valid"] or not result["policy"]["passed"]:
            raise SystemExit(1)
        return
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(bom, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"generated": True, "components": len(bom["components"]), "sha256": sbom_digest(bom), "inventory_mode": bom.get("metadata", {}).get("properties", [{"value": "declared-dependencies"}])[0]["value"]}))

if __name__ == "__main__":
    main()
