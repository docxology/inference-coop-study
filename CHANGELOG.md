# Changelog

The report's versions, newest first. A version is the date it was released, as
`YYYY.MM.DD`; `VERSION`, `docs/manuscript/config.yaml` and the archive's `CITATION.cff`
carry the same one. The public archive carries this file as `CHANGELOG.md`.

## Unreleased

- Exclude calls with conflicting endpoint identifiers from paid-to-list
  ratios while retaining their provider and paid cost (#16).
- Correct the documentation index and rebase generated figure links for
  the resolved manuscript and combined Markdown (#15).
- Verify resolved numeric claims against the public token values and exact
  mirror lines during Template output validation.

- Adopted the docxology public-repository standard: `pyproject.toml`,
  `compliance_profile.yaml`, `codemeta.json`, `CONTRIBUTING.md`, `run.sh`,
  documentation tree (`docs/documentation-index.md`,
  `docs/repository-standard.md`, `docs/verification.md`, `docs/guides/`,
  `docs/api/index.md`, `docs/releases/`), SHA-pinned CI workflow, and
  repository-standard contract tests.
- `docs/manuscript/config.yaml` now lists the twelve placeholder-free hydrated
  sections under `docs/manuscript/resolved/`, synced from the token-bearing
  sources with `scripts/report/sync_resolved.py`. Token sources are preserved;
  the tracked PDF and its refreshed stamp are unchanged in content.

## 2026.12.22

A re-run with OpenRouter serving-provider attribution. The study keeps the same tasks,
models, routes, harness flags, rounds and caps, and adds per-turn OpenRouter provider
identity, router metadata and endpoint-price matching through a metadata-only localhost
proxy and endpoint snapshots. OpenRouter calls ran under account privacy settings that
enforce zero data retention (ZDR), so its route is the ZDR-eligible marketplace;
Qwen3.5 122B's only listed OpenRouter endpoint was excluded and that comparison has no
ratios. The report adds three figures and two tables on serving-provider mix, endpoint
prices, what calls paid against the serving endpoint's list price, and bootstrap
intervals over rounds, plus updated methods, limits and discussion. The earlier
2026.12.14 release remains archived at its own version DOI
(10.5281/zenodo.25219740); this version's DOI is 10.5281/zenodo.25554775, under the
concept DOI 10.5281/zenodo.25219739.

## 2026.12.14

The first release: the report on the study run of 2026-12-14 and its pilot of
2026-12-13, with the aggregates every number in it is drawn from, the code that turns
them into its text, tables and figures, the tests of that code, and the build that
renders the PDF through the docxology research template. Its DOI was reserved for this
version.
