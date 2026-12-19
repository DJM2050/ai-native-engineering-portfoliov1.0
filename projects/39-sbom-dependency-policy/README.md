# Project 39 — SBOM Generator & Dependency Policy Gate

Generates a deterministic CycloneDX 1.5 software bill of materials from Python project metadata or a requirements file, then evaluates dependency pinning and package-deny policies. It records declared dependencies; it does not resolve transitive packages or query vulnerability databases.

```bash
pip install -e ".[test]"
make qa
python -m ai_native_sbom
```

The prototype supports PEP 621 dependencies, optional dependency groups and requirements-style inputs. Unpinned requirements are surfaced explicitly. License and vulnerability status are not inferred when source metadata is absent.

Maturity: tested reference prototype. Production use requires a complete resolved lockfile, authoritative package metadata, vulnerability intelligence and CI provenance.
