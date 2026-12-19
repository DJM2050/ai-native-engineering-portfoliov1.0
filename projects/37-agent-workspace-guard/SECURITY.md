# Security Policy

This component stages text files into a dedicated workspace and does not execute them. It is not an OS sandbox and must not be treated as one. Never stage production secrets or confidential source without an approved handling policy. Production execution must occur in a separately hardened environment with OS/container isolation, scoped identity, secrets isolation, resource quotas and independent monitoring.
