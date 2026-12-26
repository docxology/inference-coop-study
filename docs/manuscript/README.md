# Manuscript — Inference Cooperative and OpenRouter study

The report's canonical sources live in this directory:

- `00_abstract.md`, `01_introduction.md`, `02_routes.md`, `03_method.md`,
  `04_results.md`, `05_pilot.md`, `06_discussion.md`, `07_limits.md`,
  `08_reproduction.md`, `99_references.md`, `S01_route_ids.md`,
  `S02_task_cost.md` — **token-bearing sources**. Every number is a `{{TOKEN}}`
  filled at render time from `docs/study/data/`; no digit may be typed into the
  text (enforced by `bin/icoop manuscript --check`).
- `config.yaml` — metadata (`paper.version: "2026.12.22"`), DOI, rendering
  settings, and the ordered `files` list consumed by the standard checker.
- `references.bib` — bibliography; `figure_alt.json` — figure alt-text registry.
- `preamble.md` — LaTeX preamble.
- `figures/README.md` — notes on figure assets.
- `resolved/` — **generated, placeholder-free hydrated copies** of the twelve
  sections, listed in `config.yaml` `files`. Never hand-edit these; regenerate
  them.

## Why resolved sections exist

The docxology public-repository standard requires every file listed in
`docs/manuscript/config.yaml` `files` to exist, be non-empty, stay inside
`docs/manuscript/`, and contain no `{{token}}` or `<<TOKEN>>` placeholders. The
canonical report keeps placeholders by design (no typed digits), so the
hydrated render tree is mirrored into `docs/manuscript/resolved/` after
hydration. The token sources stay authoritative and unchanged.

## Regenerate the resolved sections

Hydration uses the repository's own token map and the pinned Template's
`write_resolved_manuscript_tree` (requires a prepared checkout of
`docxology/template` at `6f10881c97ffe8954b84c82951fb804b545b595d`):

```bash
TEMPLATE_REPO_ROOT=/path/to/template /path/to/template/.venv/bin/python scripts/report/hydrate.py
python3 scripts/report/sync_resolved.py
```

`hydrate.py` writes `output/manuscript/*.md` and
`output/data/manuscript_variables.json` (ignored). `sync_resolved.py` copies the
twelve hydrated sections into `docs/manuscript/resolved/` and fails if any
placeholder survives.

Because `docs/manuscript/**` is inside the PDF source digest, adding the
resolved copies changes the digest without changing content. If and only if
the manuscript content and inputs are unchanged and hydration reproduced the
existing render inputs byte-for-byte, refresh the stamp with the existing
template commit:

```bash
python3 bin/icoop manuscript --stamp 6f10881c97ffe8954b84c82951fb804b545b595d
python3 bin/icoop manuscript --check --release
```

Any actual change to manuscript content, tokens, figures, or study data
requires the full pinned Template rebuild in
[../manuscript-build.md](../manuscript-build.md) to refresh the PDF and stamp.

## Offline standard render (validate/render/check)

```bash
python3 -m pip install pyyaml
python3 scripts/render_manuscript.py --root . --formats md,html
python3 scripts/render_manuscript.py --root . --check
```

This validates the 12 resolved files listed in `config.yaml` and writes
Markdown + HTML plus a deterministic `render_manifest.json` to
`output/manuscript/`. That path is also where `scripts/report/hydrate.py`
writes the hydrated tree in a full build; both are ignored and regenerable.
