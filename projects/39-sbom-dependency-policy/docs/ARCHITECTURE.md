# Architecture

```mermaid
flowchart LR
 I[pyproject or requirements input] --> P[Dependency parser]
 P --> N[Normalize names and constraints]
 N --> B[CycloneDX 1.5 SBOM]
 B --> V[SBOM structure validation]
 B --> G[Pinning and deny-list policy]
 V --> D[SBOM SHA-256 digest]
 G --> R[Policy result]
 D --> A[Project 38 attestation material]
 R --> A
```

The generator inventories declared dependencies only. A fully resolved lockfile is required for a complete environment inventory. Vulnerability intelligence, license facts, package download hashes and transitive resolution are intentionally outside this prototype.
