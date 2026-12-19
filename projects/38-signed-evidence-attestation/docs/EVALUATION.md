# Evaluation

Required tests cover valid signatures, modified evidence, unknown signers, modified subject artifacts, failed evidence, missing evidence and malformed envelope fields.

Acceptance criteria:
- A trusted signature verifies.
- Any signed-payload mutation fails verification.
- An unknown key is never trusted because it is embedded in the envelope.
- The subject artifact digest is recomputed when a file is supplied.
- Failed tests or policy checks fail closed.
