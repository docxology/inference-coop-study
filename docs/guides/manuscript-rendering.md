# Manuscript rendering — Inference Cooperative and OpenRouter study

The report's canonical sources in `docs/manuscript/*.md` carry `{{TOKEN}}`
placeholders filled at render time from `docs/study/data/`. The docxology
standard requires the files listed in `docs/manuscript/config.yaml` `files` to
be placeholder-free, so `config.yaml` lists the twelve hydrated copies under
`docs/manuscript/resolved/`.

## Step 1: hydrate the token sources (repository pipeline)

Requires a prepared docxology/template checkout at
`6f10881c97ffe8954b84c82951fb804b545b595d` (see
[../manuscript-build.md](../manuscript-build.md)):

```bash
TEMPLATE_REPO_ROOT=/path/to/template /path/to/template/.venv/bin/python scripts/report/hydrate.py
python3 scripts/report/sync_resolved.py
```

`hydrate.py` runs `bin/icoop manuscript --tokens` and the Template's
`write_resolved_manuscript_tree`, writing `output/manuscript/*.md` and
`output/data/manuscript_variables.json` (ignored). `sync_resolved.py` copies the
twelve hydrated sections to `docs/manuscript/resolved/` and rejects any
surviving `{{TOKEN}}`/`<<TOKEN>>`.

## Step 2: validate, render, and check offline (standard tooling)

```bash
python3 -m pip install pyyaml
python3 scripts/render_manuscript.py --root . --formats md,html
python3 scripts/render_manuscript.py --root . --check
```

Expected validation output includes `manuscript.files: 12 sections`,
`manuscript.files.exist: all present and non-empty`, and
`manuscript.placeholders: no unresolved placeholders`. Rendered outputs are
`output/manuscript/_combined_manuscript.md`,
`output/manuscript/manuscript.html`, and deterministically
`output/manuscript/render_manifest.json`; `--check` verifies source and output
SHA-256 digests. Output is ignored and never hand-edited.

## Step 3: PDF render and stamp

The full PDF build uses the pinned Template pipeline:

```bash
python3 scripts/report/build.py --template-root /path/to/template
```

It regenerates figures, hydration, registry, the PDF, render checks, and the
stamp. Adding or regenerating identical resolved sections without content
changes requires refreshing only the source digest in the stamp (see
[../manuscript/README.md](../manuscript/README.md) and
[../verification.md](../verification.md)); any real content change requires
the full rebuild.
