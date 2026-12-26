# Testing — Inference Cooperative and OpenRouter study

Tests live under `tests/` and run on the Python standard library (no third-party
test dependency required):

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -t .
```

- `tests/test_manuscript.py` — token map, typed-number scan, cross-references,
  version agreement, config and release metadata, stamp and PDF checks.
- `tests/test_attribution.py` — serving-provider attribution normalization with
  crafted fixtures (no network, no credentials).
- `tests/test_repository_standard.py` — repository-standard contract tests:
  required docs, CalVer `2026.12.22` agreement across `VERSION`,
  `pyproject.toml`, `src/icoop/__init__.py`, `CITATION.cff`, `CHANGELOG.md`,
  `codemeta.json`, and `docs/manuscript/config.yaml`; `files` list matches the
  twelve resolved sections, which are non-empty and placeholder-free while the
  token-bearing sources are preserved; MIT/CC-BY-4.0 license files and CITATION
  metadata.

The archive gate adds source/PDF checks:

```bash
bash scripts/gate.sh
python3 bin/icoop manuscript --check --release
```

CI: `.github/workflows/ci.yml` (SHA-pinned `actions/checkout` v7.0.1 and
`actions/setup-python` v7.1.0) runs the unittest suite, the release gate,
standard manuscript render/check, version consistency, and the compliance
audit. See [../verification.md](../verification.md).
