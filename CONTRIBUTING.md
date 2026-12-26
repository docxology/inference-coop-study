# Contributing to Inference Cooperative and OpenRouter study

1. Read [AGENTS.md](AGENTS.md), [docs/README.md](docs/README.md), and
   [docs/repository-standard.md](docs/repository-standard.md).
2. Create a focused branch from `main` and work in an isolated worktree.
3. The repository runs on Python 3 with its standard library only. Run the
   gate before submitting a change:

   ```bash
   bash scripts/gate.sh
   python3 bin/icoop manuscript --check --release
   ```

4. If you edit report content, tokens, or study data, followed the pinned
   Template rebuild in [docs/manuscript-build.md](docs/manuscript-build.md) to
   refresh the PDF and stamp. Never hand-edit `docs/manuscript/resolved/*.md`,
   `CHANGELOG.md` version history, or the tracked PDF/stamp. The token-bearing
   `docs/manuscript/*.md` sources remain canonical; regenerate the resolved
   mirror with `scripts/report/hydrate.py` then
   `scripts/report/sync_resolved.py` (see
   [docs/guides/manuscript-rendering.md](docs/guides/manuscript-rendering.md)).
5. Standard compliance tooling needs `pyyaml`:

   ```bash
   python3 -m pip install pyyaml
   python3 scripts/render_manuscript.py --root . --formats md,html
   python3 scripts/render_manuscript.py --root . --check
   python3 scripts/check_versioning.py
   ```

   See [docs/verification.md](docs/verification.md) for expected results,
   including the compliance audit command.
6. Keep the CalVer version `2026.12.22` consistent across `VERSION`,
   `pyproject.toml`, `src/icoop/__init__.py`, `CITATION.cff`,
   `CHANGELOG.md`, `codemeta.json`, and `docs/manuscript/config.yaml` when
   releasing.
7. Open a pull request with problem, change, and validation evidence. Required
   CI checks must pass; never bypass failing gates.

## Review expectations

- Preserve the date, denominator, comparison direction, and exclusions of the
  archived study observations; no typed digits in manuscript text.
- Keep raw request receipts, model answers, credentials, and private run
  artifacts out of public changes.
- Code is MIT (`LICENSE`); report text, figures, and data are CC-BY-4.0
  (`LICENSE-CC-BY-4.0.md`). Cite via [CITATION.cff](CITATION.cff); do not
  invent or alter DOIs.
