# Runbook

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_sbom demo
python -m ai_native_sbom generate --requirements examples/requirements.txt --name sample-app --version 1.0.0 --output dist/sbom.cdx.json
python -m ai_native_sbom check --sbom dist/sbom.cdx.json
```

Use a complete, resolved lockfile for release evidence. Review policy violations before release. Compute the SBOM digest and include it as a material in the Project 38 signed attestation. Do not treat this tool as a CVE scanner or license compliance engine.
