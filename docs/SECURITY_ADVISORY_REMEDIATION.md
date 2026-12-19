# Security Advisory Remediation — Python Cryptography

## Finding

The first installed-environment vulnerability audit (GitHub Actions run [50529060197](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50529060197)) reported four advisories against `cryptography 46.0.7`:

| Advisory | Affected component | Fixed version |
|---|---|---:|
| [GHSA-537c-gmf6-5ccf](https://github.com/pyca/cryptography/security/advisories/GHSA-537c-gmf6-5ccf) | cryptography | 48.0.1 |
| [PYSEC-2026-3552](https://osv.dev/vulnerability/PYSEC-2026-3552) | cryptography | 50.0.0 |
| [PYSEC-2026-3553](https://osv.dev/vulnerability/PYSEC-2026-3553) | cryptography | 49.0.0 |
| [PYSEC-2026-3554](https://osv.dev/vulnerability/PYSEC-2026-3554) | cryptography | 49.0.0 |

The highest remediation floor across the four advisories is 50.0.0. The project therefore does not stop at the earlier 48.0.1 or 49.0.0 fixes.

## Remediation

- Root development dependencies now require `cryptography>=50,<51`.
- Project 38 signed-evidence dependencies now require `cryptography>=50,<51`.
- Project 39's synthetic SBOM example and CLI fixture now use `cryptography==50.0.0`.
- The root CI pipeline runs `pip-audit` against the installed Python environment and treats audit findings as a blocking CI failure.
- The CycloneDX vulnerability report and installed-environment SBOM are retained in the `qa-evidence` artifact.

## Verification evidence

Both blocking pip-audit scans passed in [root CI run 50530574323](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50530574323):
- Resolved lockfile audit: **0 findings across 44 locked packages**.
- Installed-environment audit: **0 findings across 71 installed components**.
- Resolved dependency version: `cryptography 50.0.2`.
- Lockfile SBOM: 45 packages and 1,101 SHA-256 package hashes.
- Installed-environment SBOM: 73 components.

Project 38 standalone CI passed after its dependency floor was raised: [run 50529306627](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50529306627). Project 39 standalone CI passed after lockfile parser and CLI tests were added (19/19): [run 50529667335](https://github.com/DJM2050/ai-native-engineering-portfoliov1.0/actions/runs/50529667335).

## Scope and limitations

Zero-finding pip-audit reports are point-in-time results for the resolved lockfile and installed CI environment, based on advisory data available at scan time. They do not prove that every artifact, optional extra, deployment image, or future dependency resolution is vulnerability-free. Production release controls should additionally scan the exact built artifact/image, preserve immutable dependency resolution and hashes, and enforce an approved exception process.
A zero-finding pip-audit report is a point-in-time result for the installed CI environment and the advisory data available to the scanner at execution time. It is not proof that every artifact, optional extra, deployment image, or future dependency resolution is vulnerability-free. Production release controls should additionally scan the exact built artifact/image, preserve immutable dependency resolution and hashes, and enforce an approved exception process.
