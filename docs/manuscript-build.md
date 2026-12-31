# Checking and rebuilding the manuscript

The [manuscript directory](manuscript) holds the sections, preamble, render configuration, bibliography and figure alt text. [Reproducing the numbers](manuscript/08_reproduction.md) describes how the public archive relates to the original study.

Run the native gate and the release metadata check from the repository root.

```bash
bash scripts/gate.sh
python3 bin/icoop manuscript --check --release
```

The gate uses Python's standard library. It runs the tests, checks numeric-token use and version agreement, and checks the tracked PDF and stamp. The stamp records the PDF's SHA-256, the digest of the files selected by [the source inventory](../src/icoop/manuscript.py), and the Template commit reported by the build. The source inventory includes the manuscript tree, study data, report scripts, `VERSION`, the manuscript module and the study design module. The native gate compares the PDF and source digests.

To rebuild, use a prepared [Template checkout at 6f10881c97ff](https://github.com/docxology/template/tree/6f10881c97ffe8954b84c82951fb804b545b595d) with its Python environment and Matplotlib, plus Pandoc, LaTeX and Poppler on `PATH`. From this repository, set `template` to the absolute path of that checkout and create the project link once.

```bash
mkdir -p "$template/projects/working"
ln -s "$PWD" "$template/projects/working/$(basename "$PWD")"
python3 scripts/report/build.py --template-root "$template"
```

The build checks sources, generates eight body plots and the cover, hydrates tokens, synchronizes the [resolved mirror](guides/manuscript-rendering.md) with relative figure links, registers figures with alt text, and invokes the Template PDF stage. It copies the rendered PDF to the tracked [archive filename](../output/pdf/inference-coop-study.pdf), checks the result, and writes the [stamp](../output/pdf/inference-coop-study.json) after the checks pass. Figure and hydration output under `output/` is generated. The public archive can verify its public render inputs and run the included output checks. Checking against private answer sentences requires the original receipts.

## Repository names in the PDF

The [render check](../scripts/report/check_render.py) checks private repository names in extracted text and raw PDF bytes. A copy without a Sidecar has no repository name to guard. The public archive can name itself when its [manifest](../.docxology/manifest.toml) identifies only this archive and its [plain lock](../.docxology/.sidecar-lock.toml) is empty. An incomplete Sidecar or an unknown repository with a blank owner stops the check. Host paths, credentials, email addresses and model quotations retain their own checks.

## Template output validation

The archive build runs its report-specific PDF checks. Keep Template `6f10881c` for the archive rebuild. Its separate Stage 04 scanner reads the Unicode minus sign in score differences as punctuation and rejects those signed values. The command below reproduces that failure after the pinned build. For signed validation and supplemental reading copies, first follow the [newer Template procedure](#supplemental-pdf-and-html-copies) below, then return here. Retain every sign in the manuscript and ledger.

Run the following in the disposable study checkout. Stage 03 writes its combined PDF under `output/pdf/`. Stage 04 can validate a byte-identical copy at the root of `output/`, where the archive's local artifact inventory admits it. Copy the [study claim ledger](study/stage-04-claim-ledger.json) into the generated data directory for the same run.

```bash
set -e
project=$(basename "$PWD")
python3 scripts/prepare_stage04_evidence.py
cp "output/pdf/${project}_combined.pdf" "output/${project}_combined.pdf"
cmp "output/pdf/${project}_combined.pdf" "output/${project}_combined.pdf"
cp docs/study/stage-04-claim-ledger.json output/data/stage-04-claim-ledger.json
(
  cd "$template"
  .venv/bin/python scripts/pipeline/stage_04_validate.py --project "working/$project"
)
```

The ledger binds four local definition labels to their method definitions, the GLM model name to the archived route data, and the reciprocal exponent to the noise-band equation. Exact manuscript-line hashes identify the two model-name occurrences and the exponent. If those source lines change, check their meaning and refresh the corresponding occurrence hashes. On success, Stage 04 writes the validation and rendered provenance reports under `output/reports/`.

### Supplemental PDF and HTML copies

Template [5b3b6a1a](https://github.com/docxology/template/tree/5b3b6a1a2776081ba4a51c85a334b9bd4b985b96) checks signed values in the hydrated copies under `docs/manuscript/resolved/`. In a separate disposable checkout with its own project link, keep the tracked PDF and stamp in place. With `template` pointing to this newer checkout, run the following from the study root.

```bash
set -e
project=$(basename "$PWD")
export TEMPLATE_REPO_ROOT="$template"
"$template/.venv/bin/python" scripts/report/figures.py
"$template/.venv/bin/python" scripts/report/hydrate.py
"$template/.venv/bin/python" scripts/report/register.py
(
  cd "$template"
  ENABLE_PDF=true ENABLE_HTML=true ENABLE_SLIDES=false .venv/bin/python \
    scripts/pipeline/stage_03_render.py --project "working/$project" --skip-manuscript-hydration
)
```

Then run the Stage 04 block above, including ledger generation and both copy steps. The supplemental ledger in `output/data/resolved-claim-ledger.json` accompanies the original study ledger. It checks the archive stamp, recomputes tokens from the public data and verifies both the generated and tracked sections byte for byte, applying the same figure link rebasing as the mirror writer. Each numeric insertion is bound to its token, resolved file, trimmed line hash and count. The existing name and exponent bindings transfer only to unchanged lines. A stale section or token map requires investigation before validation. The new PDF and HTML are supplemental reading copies. The PDF-only release and its provenance remain at the original pin.
