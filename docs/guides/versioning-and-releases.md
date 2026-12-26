# Versioning and releases — Inference Cooperative and OpenRouter study

The report uses calendar versioning (`YYYY.MM.DD`). Current version:
`2026.12.22`.

## Where the version appears

| File | Field |
| --- | --- |
| `VERSION` | `2026.12.22` |
| `pyproject.toml` | `[project].version = "2026.12.22"` |
| `src/icoop/__init__.py` | `__version__ = "2026.12.22"` |
| `CITATION.cff` | `version: "2026.12.22"` (and `preferred-citation.version`) |
| `CHANGELOG.md` | newest released heading `## 2026.12.22`; keeps `## Unreleased` |
| `codemeta.json` | `"version": "2026.12.22"` |
| `docs/manuscript/config.yaml` | `paper.version` and `publication.intended_version`: `"2026.12.22"` |

Check with:

```bash
python3 scripts/check_versioning.py
python3 bin/icoop manuscript --check --release
```

## DOI and citation

`CITATION.cff` records the report/data license `CC-BY-4.0`, the public DOI
`10.5281/zenodo.25554775` (version DOI; concept DOI `10.5281/zenodo.25219739`),
and `repository-code: https://github.com/docxology/inference-coop-study`. Never
invent DOIs or move/delete minted versions; the 2026.12.14 release DOI
`10.5281/zenodo.25219740` remains archived in `CHANGELOG.md`.

## Licenses

Code (`bin/`, `src/`, `scripts/`, `tests/`) is MIT (`LICENSE`). The report's
text, figures, and data are CC-BY-4.0 (`LICENSE-CC-BY-4.0.md`); `pyproject.toml`
and `codemeta.json` carry the code MIT license, while `CITATION.cff` carries
the report/data CC-BY-4.0 license.

## Release checklist

1. Run `bash scripts/gate.sh` and `python3 bin/icoop manuscript --check --release`.
2. If manuscript content or study data changed, rebuild the PDF and stamp via
   the pinned Template pipeline; update `VERSION`, `CHANGELOG.md`,
   `CITATION.cff`, `codemeta.json`, `pyproject.toml`, `src/icoop/__init__.py`,
   and `docs/manuscript/config.yaml` together.
3. Add release notes under `docs/releases/` and publish only with maintainer
   authorization; never move or delete tags/DOIs.
