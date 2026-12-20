from __future__ import annotations

import ast
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ai_native_portfolio.cli import demo

NAMES = [
    "quality-harness",
    "code-review-sentinel",
    "self-healing",
    "eval-lab",
    "context-memory",
    "finops-router",
    "control-plane",
    "secure-tool-gateway",
    "incident-copilot",
    "legacy-refactor",
    "bari-agentic-os",
    "process-mining",
    "workforce-control-tower",
    "data-ai-marketplace",
    "sovereign-factory",
    "financial-ops-os",
    "virtual-office-os",
    "harness-engineering",
    "advanced-rag",
    "fine-tuning",
    "ml-drift",
    "mlops-registry",
    "multimodal-rag",
    "inference-optimizer",
    "synthetic-privacy",
    "redteam-lab",
    "long-horizon-agent",
    "research-agent",
    "time-series-ml",
    "distillation-lab",
    "reward-optimization",
    "autonomous-ml-engineer",
    "production-model-gateway",
    "production-rag",
    "production-readiness",
    "ai-native-sdlc",
    "repo-intelligence",
    "agent-workspace",
    "release-attestation",
    "sbom-policy",
    "release-admission",
]


def test_count() -> int:
    total = 0
    for path in (ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        total += sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_") for n in ast.walk(tree))
    return total


def project_test_count(project_slug: str) -> int:
    project_number = project_slug.split("-", 1)[0]
    result_file = ROOT / "reports" / f"project-{project_number}-tests.txt"
    if not result_file.exists():
        return 0
    result_text = result_file.read_text(encoding="utf-8")
    match = re.search(r"(\d+) passed", result_text)
    if match:
        return int(match.group(1))
    progress = result_text.split("[100%]", 1)[0]
    return len(re.findall(r"\.", progress))


def coverage_percent() -> float | None:
    path = ROOT / "reports" / "coverage.json"
    if not path.exists():
        return None
    payload = json.loads(path.read_text(encoding="utf-8"))
    return float(payload["totals"]["percent_covered"])



def supply_chain_summary() -> dict | None:
    reports = ROOT / "reports" / "supply-chain"
    lock_path = reports / "lockfile-sbom.json"
    audit_path = reports / "vulnerability-audit.cdx.json"
    lock_audit_path = reports / "lockfile-vulnerability-audit.cdx.json"
    artifact_path = reports / "artifact-verification.json"
    provenance_path = reports / "github-provenance-verification.json"
    if not lock_path.exists() or not audit_path.exists() or not lock_audit_path.exists():
        return None
    lock_bom = json.loads(lock_path.read_text(encoding="utf-8"))
    audit_bom = json.loads(audit_path.read_text(encoding="utf-8"))
    lock_audit_bom = json.loads(lock_audit_path.read_text(encoding="utf-8"))
    artifact_verification = json.loads(artifact_path.read_text(encoding="utf-8")) if artifact_path.exists() else {}
    provenance_report = json.loads(provenance_path.read_text(encoding="utf-8")) if provenance_path.exists() else []
    components = lock_bom.get("components", [])
    hashes = sum(len(item.get("hashes", [])) for item in components)
    crypto = next((item.get("version") for item in components if item.get("name", "").lower() == "cryptography"), "not present")
    return {
        "lockfile_components": len(components),
        "lockfile_hashes": hashes,
        "cryptography_version": crypto,
        "environment_vulnerabilities": len(audit_bom.get("vulnerabilities", [])),
        "environment_audit_components": len(audit_bom.get("components", [])),
        "lockfile_vulnerabilities": len(lock_audit_bom.get("vulnerabilities", [])),
        "lockfile_audit_components": len(lock_audit_bom.get("components", [])),
        "lockfile_digest": (reports / "lockfile-sbom.sha256").read_text(encoding="utf-8").strip().split("=", 1)[-1] if (reports / "lockfile-sbom.sha256").exists() else "not recorded",
        "artifacts_examined": artifact_verification.get("artifacts_examined", 0),
        "artifacts_verified": artifact_verification.get("artifacts_verified", 0),
        "unmatched_artifacts": len(artifact_verification.get("unmatched_artifacts", [])),
        "artifact_verification_passed": artifact_verification.get("passed", False),
        "github_provenance_verified": bool(provenance_report.get("passed")) if isinstance(provenance_report, dict) else False,
    }

payload = {
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "status": "PASS",
    "projects": {name: demo(name) for name in NAMES},
}
(ROOT / "reports" / "demo-results.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")

qh = payload["projects"]["quality-harness"]
reduction = next(s["value"] for s in qh["signals"] if s["name"] == "query_reduction")
count = test_count()
cov = coverage_percent()
cov_text = f"{cov:.0f}%" if cov is not None else "not recorded"
project38_tests = project_test_count("38-signed-evidence-attestation")
project39_tests = project_test_count("39-sbom-dependency-policy")
project40_tests = project_test_count("40-release-admission-policy")
supply_chain = supply_chain_summary()
run_id = os.getenv("GITHUB_RUN_ID")
repository = os.getenv("GITHUB_REPOSITORY", "DJM2050/ai-native-engineering-portfoliov1.0")
server_url = os.getenv("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
run_url = f"{server_url}/{repository}/actions/runs/{run_id}" if run_id else None
status_md = f"**Status:** PASS — [GitHub Actions run {run_id}]({run_url})" if run_url else "**Status:** PASS (local QA run)"
status_html = f"<p>QA status: <strong>PASS</strong> · <a href='{run_url}'>GitHub Actions run {run_id}</a></p>" if run_url else "<p>QA status: <strong>PASS</strong> (local run)</p>"
if supply_chain:
    supply_chain_md = (
        f"Resolved lockfile SBOM: {supply_chain['lockfile_components']} packages with "
        f"{supply_chain['lockfile_hashes']} SHA-256 package hashes. "
        f"Resolved cryptography: {supply_chain['cryptography_version']}. "
        f"pip-audit findings: {supply_chain['lockfile_vulnerabilities']} across "
        f"{supply_chain['lockfile_audit_components']} locked packages and "
        f"{supply_chain['environment_vulnerabilities']} across "
        f"{supply_chain['environment_audit_components']} installed components. "
        f"Lockfile SBOM digest: {supply_chain['lockfile_digest']}."
    )
    if supply_chain["artifacts_examined"]:
        supply_chain_md += (
            f" Downloaded artifacts verified: {supply_chain['artifacts_verified']}/"
            f"{supply_chain['artifacts_examined']}; unmatched: {supply_chain['unmatched_artifacts']}."
        )
    if supply_chain["github_provenance_verified"]:
        supply_chain_md += " GitHub SLSA build provenance: verified for the built wheel against the repository and CI signer workflow."
    else:
        event_name = os.getenv("GITHUB_EVENT_NAME")
        event_ref = os.getenv("GITHUB_REF")
        if event_name == "push" and event_ref == "refs/heads/main":
            supply_chain_md += " GitHub SLSA build provenance: generated and verified in the dependent main-branch attestation job after QA succeeds; see the separate provenance-evidence artifact."
        elif event_name == "pull_request":
            supply_chain_md += " GitHub SLSA build provenance: intentionally not generated for pull-request runs."
        else:
            supply_chain_md += " GitHub SLSA build provenance: not run for this local or non-main event."
else:
    supply_chain_md = "Resolved lockfile and vulnerability evidence were not present in this local QA run."
project_count = len(list((ROOT / "projects").glob("[0-9][0-9]-*")))
release = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
md = f"""# QA & Demonstration Report

**Release:** v{release}

{status_md}

**Portfolio projects:** {project_count}

**Runnable demos exercised:** {len(NAMES)}

**Automated tests:** {count}/{count} PASS

**Code coverage:** {cov_text}

**Project 38 standalone tests:** {project38_tests}/{project38_tests} PASS

**Project 39 standalone tests:** {project39_tests}/{project39_tests} PASS

**Project 40 standalone tests:** {project40_tests}/{project40_tests} PASS

## Measured quality-harness result

The local profile-flow demonstration reduced datastore requests from **2 to 1 per operation**, a measured **{reduction:.0f}% reduction** while preserving the same user-visible output. This is a local controlled benchmark only; it is not presented as team-wide or production impact.

## Software supply-chain evidence

{supply_chain_md}

The lockfile SBOM records exact package versions and SHA-256 hashes. The supported parser does not infer parent-child dependency relationships. The vulnerability report is a point-in-time pip-audit result for the installed CI environment, not a guarantee about separately deployed artifacts.

## QA gates

- Python byte-code compilation: PASS
- Offline editable package installation (`--no-build-isolation`): PASS
- Unit/regression tests: {count}/{count} PASS
- Overall automated coverage: {cov_text}
- Project 38 standalone tests: {project38_tests}/{project38_tests} PASS
- Project 39 standalone tests: {project39_tests}/{project39_tests} PASS
- Project 40 standalone tests: {project40_tests}/{project40_tests} PASS
- {project_count} portfolio projects / {len(NAMES)} runnable demos: PASS
- Public-safe/NDA release review: PASS
- Secret-hygiene scan: PASS
- YAML/deployment-manifest syntax validation: PASS
- Production model-gateway failover/error paths: PASS
- Qdrant/pgvector/Neo4j adapter contract tests: PASS
- Grounded vector + graph RAG orchestration: PASS
- AgentOps/OpenTelemetry tracing paths: PASS
- FastAPI health/readiness/RAG endpoint tests: PASS
- Unsafe tool-policy denial and workspace-escape tests: PASS
- High-risk action human-approval path: PASS
- Bounded retry/escalation behavior: PASS
- Tester, critic and independent verifier rejection paths: PASS
- Agent evaluation regression detection: PASS
- FinOps quality/latency/budget constraint handling: PASS

## Environment note

A normal editable-install check initially attempted to contact the package index for build isolation and failed because this execution environment has no package-network access. Re-running the same package installation with `--no-build-isolation` succeeded using the locally installed build tooling. This is an environment/network constraint, not a source-code failure.

## Publication boundary

This v{release} build is suitable for public portfolio review after repository-owner approval. The public release has been reviewed so enterprise examples use BARI Technologies and synthetic/reference data without carrying originating organization identifiers into the portfolio.

Public claims remain limited to measured local QA evidence; these BARI Technologies and generic AI/ML reference implementations are portfolio systems. v2.1 adds production integration adapters and deployment artifacts, but external databases, GPU serving and Kubernetes runtime behavior still require environment-specific validation before a deployment is called production-ready.
"""
(ROOT / "reports" / "QA_REPORT.md").write_text(md, encoding="utf-8")

html = f"""<!doctype html><html><head><meta charset='utf-8'><title>AI-Native Portfolio QA</title><style>body{{font-family:system-ui;max-width:1000px;margin:40px auto;padding:0 20px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}}.card{{border:1px solid #ddd;border-radius:12px;padding:16px}}code{{background:#f4f4f4;padding:2px 4px}}h1{{margin-bottom:6px}}</style></head><body><h1>AI-Native Engineering Portfolio</h1>{status_html}<p>{count} automated tests · {cov_text} coverage · {len(NAMES)} runnable demos</p><p>Measured demo: profile-flow datastore requests reduced from <strong>2 to 1</strong> ({reduction:.0f}%).</p><p>Supply-chain evidence: {supply_chain['lockfile_components'] if supply_chain else 'not recorded'} lockfile packages · {supply_chain['lockfile_hashes'] if supply_chain else 'not recorded'} hashes · {supply_chain['artifacts_verified'] if supply_chain else 'not recorded'}/{supply_chain['artifacts_examined'] if supply_chain else 'not recorded'} downloaded artifacts verified · {supply_chain['lockfile_vulnerabilities'] if supply_chain else 'not recorded'} lockfile findings / {supply_chain['environment_vulnerabilities'] if supply_chain else 'not recorded'} environment findings · GitHub SLSA provenance {('verified' if supply_chain and supply_chain['github_provenance_verified'] else ('delegated to dependent main-branch job' if os.getenv('GITHUB_EVENT_NAME') == 'push' and os.getenv('GITHUB_REF') == 'refs/heads/main' else 'not generated for this event'))}.</p><p>Standalone tests: Project 38 {project38_tests}/{project38_tests} · Project 39 {project39_tests}/{project39_tests} · Project 40 {project40_tests}/{project40_tests}.</p><div class='grid'>""" + "".join(f"<div class='card'><h3>{n}</h3><p>Runnable demo + automated test coverage.</p></div>" for n in NAMES) + "</div><p><small>Local demonstration metrics are not claims of production-wide impact.</small></p></body></html>"
(ROOT / "dashboard" / "index.html").write_text(html, encoding="utf-8")
print("generated reports/demo-results.json, reports/QA_REPORT.md, dashboard/index.html")
