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

The build checks sources, generates eight body plots and the cover, hydrates tokens, registers figures with alt text, and invokes the Template PDF stage. It copies the rendered PDF to the tracked [archive filename](../output/pdf/inference-coop-study.pdf), checks the result, and writes the [stamp](../output/pdf/inference-coop-study.json) after the checks pass. Figure and hydration output under `output/` is generated. The public archive can verify its public render inputs and run the included output checks. Checking against private answer sentences requires the original receipts.

## Template output validation

The archive build runs its report-specific PDF checks. To also run the pinned Template's Stage 04 validation, rebuild in a disposable checkout using the steps above. Stage 03 writes its combined PDF under `output/pdf/`. Stage 04 can validate a byte-identical copy at the root of `output/`, where the archive's local artifact inventory admits it. Copy the [study claim ledger](study/stage-04-claim-ledger.json) into the generated data directory for the same run.

```bash
project=$(basename "$PWD")
cp "output/pdf/${project}_combined.pdf" "output/${project}_combined.pdf"
cmp "output/pdf/${project}_combined.pdf" "output/${project}_combined.pdf"
cp docs/study/stage-04-claim-ledger.json output/data/stage-04-claim-ledger.json
(
  cd "$template"
  .venv/bin/python scripts/pipeline/stage_04_validate.py --project "working/$project"
)
```

The ledger binds four local definition labels to their method definitions, the GLM model name to the archived route data, and the reciprocal exponent to the noise-band equation. Exact manuscript-line hashes identify the two model-name occurrences and the exponent. If those source lines change, check their meaning and refresh the corresponding occurrence hashes. Stage 04 writes the validation and rendered provenance reports under `output/reports/`.
