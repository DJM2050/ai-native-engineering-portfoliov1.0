# Runbook

```bash
python -m pip install -e ".[test]"
make qa
python -m ai_native_portfolio
```

The demo creates a temporary synthetic repository, changes a service module and prints the transitive impact report. It does not scan the current working directory or access network resources.

For a local repository scan, instantiate `RepositoryAnalyzer(path).scan()` and pass repository-relative changed file paths to `analyze_changes`. Review the source handling policy before scanning confidential repositories.
