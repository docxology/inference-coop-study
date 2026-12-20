# Archive interfaces

The public archive exposes a local report command. It contains no HTTP service, provider client, or copy of the OMP harness that collected the observations.

## CLI

Use `python3 bin/icoop manuscript MODE`. Choose one mode. The optional `--root PATH` selects the archive to read, defaulting to the checkout containing the script.

| Mode | Input and result |
| --- | --- |
| `--tokens` | Reads the archive's aggregate inputs and emits the manuscript token map as a JSON object of string values on stdout. |
| `--check-sources` | Checks typed numbers, recognized tokens and version consistency without requiring a PDF or stamp. |
| `--check` | Adds PDF and source digest verification against the tracked stamp. |
| `--stamp TEMPLATE_COMMIT` | Records the existing PDF digest, current source digest and caller-supplied Template commit. It writes the stamp and prints the JSON record. Use it after a successful render contract check. |
| `--check --release` | Adds release metadata checks to `--check`. The release flag requires `--check`. |

Successful commands exit with status 0. Report check failures print diagnostics and exit with status 1. Invalid command arguments are handled by Python's argument parser.

## Report pipeline

- [Build entry point](../../scripts/report/build.py) selects the prepared Template checkout from `--template-root` or `TEMPLATE_ROOT`. It invokes the producer, hydration, registry, Template PDF and render checker in order.
- [Figures](../../scripts/report/figures.py) produces the cover and five body plots under `output/figures/` from the archived study data.
- [Hydration](../../scripts/report/hydrate.py) obtains the CLI token map and writes resolved sections and token data under `output/`.
- [Figure registry](../../scripts/report/register.py) reads the [alt text](../manuscript/figure_alt.json) and records the generated assets for Template.
- [Render checks](../../scripts/report/check_render.py) use Poppler and render logs to verify the report's title, numbering, references and figures and scan for accidental disclosures. Private answer-sentence comparison is conditional on original receipts supplied outside the public archive.

## Internal Python modules

[Manuscript](../../src/icoop/manuscript.py) reads aggregates, resolves tokens, checks content and maintains the PDF stamp. [Design](../../src/icoop/design.py) defines route, comparison and task records. [Redaction](../../src/icoop/redact.py) provides output screening helpers. The archive uses these modules internally as part of the report build.
