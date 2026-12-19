# Threat Model

## Assets
Change request metadata, candidate artifact, test/review/verification evidence, approval record and artifact fingerprint.

## Threats
- an agent fabricates or bypasses approval;
- planner or implementation adapter expands scope;
- tests are treated as equivalent to independent review;
- acceptance verifier is coupled to the implementation;
- high-risk work is promoted without approval;
- artifact content changes after verification;
- misleading evidence implies an actual merge or deployment.

## Controls
- typed, separate adapter contracts;
- ordered gates with fail-closed transitions;
- high/critical approval invariant;
- SHA-256 fingerprint for the candidate content;
- explicit status distinction between blocked, awaiting approval and release authorized;
- no repository mutation or deployment functionality in the core.

## Residual risks
The core cannot establish the identity or independence of injected adapters, the authenticity of external evidence references, or the identity of a human approver. Production integration must authenticate approvers and sign/store evidence independently.
