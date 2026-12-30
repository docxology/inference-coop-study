# Verification — Inference Cooperative and OpenRouter study

Run these commands from the repository root on the exact commit under review.
The repository needs only Python 3 and its standard library for its own tests
and gate; the optional standard renderer/audit scripts need `pyyaml`.

## 1. Repository gate (tests, token scan, version check, PDF stamp)

```bash
bash scripts/gate.sh
python3 bin/icoop manuscript --check --release
```

`scripts/gate.sh` runs:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -t .
python3 bin/icoop manuscript --check
```

Proves: the unittest suite under `tests/` passes (`test_attribution.py`,
`test_manuscript.py`, `test_repository_standard.py`, and `test_stage04_evidence.py`); every
manuscript token is known and no digit is typed into the manuscript text;
`VERSION`, `docs/manuscript/config.yaml`, and `CITATION.cff` agree on
`2026.12.22`; and the tracked PDF
(`output/pdf/inference-coop-study.pdf`) matches the source digest and template
commit recorded in `output/pdf/inference-coop-study.json`. The `--release`
flag adds release metadata checks. At the time of adoption the suite reports
74 tests OK (70 existing + 4 repository-standard contract tests).

## 2. Resolved manuscript sections (placeholder-free copies)

`docs/manuscript/config.yaml` lists the twelve hydrated sections under
`docs/manuscript/resolved/`. The token-bearing sources remain directly under
`docs/manuscript/*.md`. To regenerate the resolved copies from the study
aggregates (requires a prepared docxology/template checkout for the hydration
helper, see [manuscript/README.md](manuscript/README.md)):

```bash
TEMPLATE_REPO_ROOT=/path/to/template /path/to/template/.venv/bin/python scripts/report/hydrate.py
python3 scripts/report/sync_resolved.py
```

`sync_resolved.py` copies the hydrated sections from `output/manuscript/` to
`docs/manuscript/resolved/` and fails if any `{{TOKEN}}`/`<<TOKEN>>` remains.
The resolved copy uses one additional parent directory for local figure
links. Check that each path targets the same figure as the corresponding
source. Changes to the report scripts and mirror require the pinned build
before running the archive gate.

## 3. Standard manuscript validate, render, and check (offline)

```bash
python3 -m pip install pyyaml
python3 scripts/render_manuscript.py --root . --formats md,html
python3 scripts/render_manuscript.py --root . --check
```

Validates the 12 resolved files listed in `config.yaml` (exist, non-empty, no
placeholders) and renders Markdown + HTML to the fixed `output/manuscript/`
path (already ignored by `.gitignore`) with a deterministic
`render_manifest.json`; `--check` verifies source and output SHA-256 digests.
Note: `output/manuscript/` is also the hydrator's output directory; in a clean
checkout only the render artifacts are present.

## 4. Version consistency

```bash
python3 scripts/check_versioning.py
```

Expected: `PASS pyproject version: 2026.12.22`,
`PASS src/icoop/__init__.py __version__: 2026.12.22`,
`PASS CITATION.cff version: 2026.12.22`, `PASS CHANGELOG newest: 2026.12.22`.

## 5. Repository compliance audit

```bash
python3 -m pip install pyyaml
git clone --quiet https://github.com/docxology/template_docxology_public.git /tmp/template_docxology_public
python3 /tmp/template_docxology_public/scripts/check_compliance.py --root .
```

Expected: all required checks pass.

## CI

`.github/workflows/ci.yml` uses SHA-pinned `actions/checkout` (v7.0.1) and
`actions/setup-python` (v7.1.0) and runs the unittest suite, the report/release
gate, standard manuscript render/check, version consistency, and the template
compliance audit.

## Stamp note

The PDF source digest covers `docs/manuscript/**` and the report scripts.
Use the [pinned Template build](manuscript-build.md) when these inputs
change. Registration verifies each local figure URL from both section
directories. The build checks the rendered PDF before writing the stamp.
