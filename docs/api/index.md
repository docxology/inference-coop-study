# API index — Inference Cooperative and OpenRouter study

Version `2026.12.22`. Curated index of the public command and code surface;
the detailed reference is [README.md](README.md). The archive is Python
standard-library only.

## CLI: `bin/icoop`

| Command | Signature | What it does |
| --- | --- | --- |
| `manuscript --tokens` | `python3 bin/icoop manuscript --tokens [--root PATH]` | Reads archived aggregates and emits the manuscript token map as a JSON object of string values on stdout (`src/icoop/manuscript.py`). |
| `manuscript --check-sources` | `python3 bin/icoop manuscript --check-sources [--root PATH]` | Checks typed numbers, recognized tokens, and version consistency (`VERSION`, `docs/manuscript/config.yaml`, `CITATION.cff`) without requiring a PDF or stamp. |
| `manuscript --check` | `python3 bin/icoop manuscript --check [--root PATH]` | Adds PDF and source digest verification against the tracked stamp `output/pdf/inference-coop-study.json`. |
| `manuscript --check --release` | same + `--release` | Adds release metadata checks (requires `--check`). |
| `manuscript --stamp TEMPLATE_COMMIT` | `python3 bin/icoop manuscript --stamp <commit> [--root PATH]` | Records the existing PDF digest, current source digest, and caller-supplied Template commit; use only after a successful render contract check. |
| `attribution` | `python3 bin/icoop attribution --calls PATH [--endpoints PATH] [--out PATH]` | Normalizes exported OpenRouter generation records and endpoint listings and summarizes serving-provider shares, fallback attempts, and paid-versus-endpoint-list ratios offline. |

## Internal Python modules (`src/icoop/`)

| Symbol | Location | Public surface |
| --- | --- | --- |
| `icoop.__version__` | `src/icoop/__init__.py` | `"2026.12.22"` package version. |
| `manuscript.main(argv)` | `src/icoop/manuscript.py:1213` | CLI dispatcher for `manuscript` modes; reads aggregates, resolves tokens, scans text for typed digits and answer sentences, validates config/version, maintains the PDF stamp (`stamp`, `check_stamp`, `sources_digest`, `source_files`). |
| `design` | `src/icoop/design.py` | Route, comparison, and task records (group constants used by the token formatter). |
| `redact` | `src/icoop/redact.py` | Output screening helpers for credential classes. |
| `attribution.main(argv)` | `src/icoop/attribution.py` | Normalizes OpenRouter generation records, endpoint listings, and router metadata; summarizes provider shares and pricing ratios. |

## Report pipeline (`scripts/report/`)

| Script | Role |
| --- | --- |
| `build.py` | Build entry point: selects a prepared Template checkout (`--template-root` or `TEMPLATE_ROOT`) and runs producer → hydration → resolved mirror → registry → Template PDF → render checks → stamp. |
| `figures.py` | Draws the cover and eight body plots under `output/figures/` from `docs/study/data/`. |
| `hydrate.py` | Runs `bin/icoop manuscript --tokens` and writes resolved sections plus `output/data/manuscript_variables.json` under `output/` via the Template's `write_resolved_manuscript_tree`. |
| `sync_resolved.py` | Checks the hydrated sections in `output/manuscript/` for unresolved template tokens and rebases local figure links. It writes the files listed in `config.yaml` to `docs/manuscript/resolved/` only after every section passes. |
| `register.py` | Checks both section trees against the generated figures and registers their captions and alt text for Template. |
| `check_render.py` | Uses Poppler and render logs to verify title, numbering, references, figures, and disclosure screening. |

## Study data

Aggregates read by the token formatter live in `docs/study/data/` (see
[../study/README.md](../study/README.md)). Public commands never call
OpenRouter, read credentials, or publish receipt-level answers/billing.

## Standard tooling added for compliance

| Command / script | Role |
| --- | --- |
| `scripts/render_manuscript.py` | Offline validate/render/check of the resolved manuscript sections listed in `config.yaml` with deterministic SHA-256 manifest under `output/manuscript/`. |
| `scripts/check_versioning.py` | Checks version `2026.12.22` across `pyproject.toml`, `src/icoop/__init__.py`, `CITATION.cff`, and `CHANGELOG.md`. |
| `tests/test_repository_standard.py` | Repository-standard contract tests (unittest). |
