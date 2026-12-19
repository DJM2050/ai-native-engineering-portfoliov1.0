# Evaluation

Tests cover package normalization, exact and floating constraints, nested requirement rejection, deterministic serial numbers/digests, duplicate collapse, unpinned and denied package policy, invalid dependency references and requirements-file parsing.

Acceptance: valid CycloneDX 1.5 structure; stable digest for identical inputs; unknown dependency references rejected; policy failures are explicit and fail closed.
