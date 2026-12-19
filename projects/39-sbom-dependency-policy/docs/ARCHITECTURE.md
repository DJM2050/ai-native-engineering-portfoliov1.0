# Architecture

```mermaid
flowchart LR
 D[Declared pyproject / requirements] --> P[Dependency parser]
 L[Resolved pip-compile lockfile] --> P
 L --> H[Exact versions + SHA-256 hashes]
 E[Installed Python environment] --> I[Environment inventory]
 P --> B[CycloneDX 1.5 SBOM]
 H --> B
 I --> EB[Environment SBOM]
 B --> V[SBOM validation + dependency policy]
 EB --> V
 B --> D1[Canonical SHA-256 digest]
 V --> D1
 L --> A1[pip-audit lockfile scan]
 E --> A2[pip-audit environment scan]
 A1 --> G[Blocking CI security gates]
 A2 --> G
 D1 --> A[Project 38 signed materials]
```

## Data and trust boundaries

- Declared-dependency mode records the supplied constraints; it does not resolve packages.
- Lockfile mode accepts strict pip-compile-style exact pins, optional SHA-256 hashes and environment markers. Hashes are recorded in the SBOM; this generator does not download packages or independently verify those hashes against artifact bytes.
- Installed-environment mode inventories distributions visible to the current Python interpreter. It does not prove project dependency ancestry or deployed-artifact contents.
- The parser does not invent parent-child dependency edges from comments or package order. CycloneDX relationship edges are explicitly marked as not asserted for lockfile and environment inventories.
- Root CI scans both the resolved lockfile and installed environment with pip-audit against the PyPI Advisory Database. Results are point-in-time and do not establish future or deployed-artifact safety.
- Package license metadata is preserved only when published by the distribution; it is not a license-compliance determination.
