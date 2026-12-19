# Contributing

1. Keep staging isolated from the base repository.
2. Add tests for every path, secret, symlink and budget policy.
3. Preserve fail-closed behavior.
4. Do not add shell execution, code execution, Git mutation, merge or deployment to this core.
5. Run `make qa` and update the threat model when trust boundaries change.
