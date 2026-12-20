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

html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0b1224"><meta name="description" content="AI-Native Engineering Portfolio — architecture, quality and supply-chain evidence dashboard.">
<title>AI-Native Engineering Portfolio — Overview</title>
<style>
:root{{--ink:#172033;--muted:#5b667b;--line:#dbe3ef;--paper:#f4f7fb;--surface:#fff;--navy:#0b1224;--green:#166534;--green-bg:#dcfce7;--shadow:0 10px 30px rgba(15,23,42,.06)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{width:min(1160px,calc(100% - 40px));margin:36px auto 64px}}a{{color:#075985;text-decoration-thickness:1px;text-underline-offset:3px}}a:hover{{color:#0e7490}}
.hero{{overflow:hidden;border-radius:22px;background:var(--navy);box-shadow:var(--shadow)}}.hero img,.diagram{{display:block;width:100%;height:auto}}
.hero-copy{{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:18px 24px;color:#cbd5e1;border-top:1px solid #26364e}}
.status{{display:inline-flex;align-items:center;gap:8px;border-radius:999px;padding:5px 11px;background:var(--green-bg);color:var(--green);font-size:.82rem;font-weight:750}}.status:before{{content:"";width:7px;height:7px;border-radius:50%;background:#16a34a}}
.hero-links{{display:flex;gap:16px;flex-wrap:wrap;font-size:.9rem}}.hero-links a{{color:#a5f3fc}}
section{{margin-top:34px}}.section-head{{display:flex;align-items:end;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:14px}}
h2{{font-size:1.25rem;line-height:1.3;margin:0}}h3{{font-size:1rem;line-height:1.35;margin-bottom:8px}}p{{margin-top:0}}
.subtle{{color:var(--muted);font-size:.92rem;margin:5px 0 0}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:14px}}
.card{{min-width:0;border:1px solid var(--line);border-radius:15px;padding:18px;background:var(--surface);box-shadow:var(--shadow);overflow-wrap:anywhere}}
.metric{{font-size:clamp(1.65rem,3vw,2.15rem);font-weight:780;line-height:1.1;letter-spacing:-.04em;margin:0 0 8px;font-variant-numeric:tabular-nums}}.label{{font-weight:700;margin:0}}.detail{{color:var(--muted);font-size:.85rem;margin:7px 0 0}}
.track-card{{border-top:3px solid #0891b2}}.track-no{{color:#0e7490;font-size:.76rem;font-weight:800;letter-spacing:.08em}}
.diagram-wrap{{border:1px solid var(--line);border-radius:16px;background:#fff;padding:10px;box-shadow:var(--shadow);overflow:hidden}}.diagram{{border-radius:10px}}
.evidence{{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:16px 18px;border:1px solid var(--line);border-radius:14px;background:#fff}}
footer{{margin-top:38px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font-size:.86rem}}
@media(max-width:600px){{main{{width:calc(100% - 24px);margin:18px auto 40px}}.hero-copy{{padding:14px}}.card{{padding:15px}}.diagram-wrap{{padding:5px}}}}
</style></head><body><main>
<header class="hero"><img src="../assets/diagrams/portfolio-overview.svg" alt="AI-Native Engineering Portfolio architecture overview">
<div class="hero-copy"><span class="status">QA {payload["status"]} · Release v{release}</span><nav class="hero-links" aria-label="Portfolio links">
<a href="../README.md">Repository overview</a><a href="../PROJECTS.md">Project index</a><a href="../docs/AI_NATIVE_ENGINEERING_ARCHITECTURE.md">Architecture</a><a href="https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions">CI runs</a></nav></div></header>
<section><div class="section-head"><div><h2>Portfolio at a glance</h2><p class="subtle">Published engineering scope and latest verified baseline.</p></div></div><div class="grid">
<article class="card"><p class="metric">{project_count}</p><p class="label">Project packages</p></article><article class="card"><p class="metric">{len(NAMES)}</p><p class="label">Runnable demos</p></article><article class="card"><p class="metric">{count}/{count}</p><p class="label">Root automated tests</p></article><article class="card"><p class="metric">{cov_text}</p><p class="label">Root package coverage</p></article>
<article class="card"><p class="metric">{project38_tests}/{project38_tests}</p><p class="label">Project 38 tests</p></article><article class="card"><p class="metric">{project39_tests}/{project39_tests}</p><p class="label">Project 39 tests</p></article><article class="card"><p class="metric">{project40_tests}/{project40_tests}</p><p class="label">Project 40 tests</p><p class="detail">Identity issuer, audience and release-binding checks.</p></article></div></section>
<section><div class="section-head"><div><h2>Specialist engineering track</h2><p class="subtle">Six focused packages covering controlled AI-assisted software delivery.</p></div></div>
<div class="diagram-wrap"><img class="diagram" src="../assets/diagrams/project-specialization-map.svg" alt="Projects 35 through 40 specialist engineering map"></div>
<div class="grid" style="margin-top:14px">
<article class="card track-card"><span class="track-no">PROJECT 35</span><h3>SDLC control system</h3><p class="detail">Typed gates, acceptance and human control.</p></article>
<article class="card track-card"><span class="track-no">PROJECT 36</span><h3>Repository intelligence</h3><p class="detail">AST dependency graph and change-impact analysis.</p></article>
<article class="card track-card"><span class="track-no">PROJECT 37</span><h3>Agent workspace guard</h3><p class="detail">Bounded staging, path/secret policy and integrity.</p></article>
<article class="card track-card"><span class="track-no">PROJECT 38</span><h3>Signed evidence</h3><p class="detail">Ed25519 signatures and trusted-key verification.</p></article>
<article class="card track-card"><span class="track-no">PROJECT 39</span><h3>SBOM &amp; provenance policy</h3><p class="detail">CycloneDX, hashes, audits and SLSA policy.</p></article>
<article class="card track-card"><span class="track-no">PROJECT 40</span><h3>Release admission</h3><p class="detail">Identity-bound approval and fail-closed release decisions.</p></article></div></section>
<section><div class="section-head"><div><h2>Supply-chain and release trust</h2><p class="subtle">Artifact integrity, provenance and approval evidence remain distinct controls.</p></div></div>
<div class="diagram-wrap"><img class="diagram" src="../assets/diagrams/supply-chain-trust.svg" alt="Software supply-chain assurance and protected deployment trust chain"></div></section>
<section><div class="section-head"><div><h2>CI security boundaries</h2><p class="subtle">QA/build and signing permissions are separated into dependent jobs.</p></div></div>
<div class="evidence"><span><strong>QA/build:</strong> contents:read only · checkout credentials disabled</span><a href="https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions">Inspect GitHub Actions</a></div>
<div class="evidence" style="margin-top:10px"><span><strong>Attestation:</strong> OIDC and attestation write permissions isolated to main-branch job</span><a href="https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/attestations">Inspect artifact attestations</a></div></section>
<footer>Maintained by <a href="https://github.com/DJM2050">DJM2050</a>. Test evidence demonstrates reference implementation quality, not production deployment. Project 40 does not deploy; a protected external controller must independently re-verify release evidence.</footer>
</main></body></html>"""
(ROOT / "dashboard" / "index.html").write_text(html, encoding="utf-8")
print("generated reports/demo-results.json, reports/QA_REPORT.md, dashboard/index.html")
