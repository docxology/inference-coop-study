# Archive interfaces

> This page is the detailed command and code reference. See [index.md](index.md)
> for the compact API index, including the standard compliance tooling.

The public archive exposes local report and attribution commands. It contains no HTTP service, provider client, or copy of the OMP harness that collected the observations.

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

## Attribution command

Use `python3 bin/icoop attribution --calls PATH [--endpoints PATH] [--out PATH]` to summarize exported OpenRouter serving-provider records offline. `--calls` accepts JSONL or a JSON array (or a `{"calls": [...]}` object). Each record may hold a generation record under `generation` or `generation_record`, a `GET /api/v1/generation` response under `data`, or top-level response fields, optionally under `response`. The normalizer reads `provider_name`, `provider_responses`, `total_cost`, cache discount, token counts, model, service tier, endpoint id or tag, `openrouter_metadata` (the selected provider and candidate endpoints), and `headers["X-Generation-Id"]`.

`--endpoints` accepts an endpoint listing response from `GET /api/v1/models/{author}/{slug}/endpoints`, a list of such responses, or a `{model: payload}` map. The summary reports attributed and unattributed calls, provider call and cost shares, fallback calls and attempts, quantization counts, per-model provider counts, and the distribution of paid divided by the serving endpoint's list price (using cache-read pricing when both are recorded). It does not call OpenRouter or read credentials.

Matching compares nonblank endpoint fields across the wrapper, generation
record (including nested data), and response. IDs (`endpoint_id`) must
agree exactly. Tags (`endpoint_tag` or its alias `endpoint`) must agree
ignoring case. Conflicting fields leave pricing unresolved even if the
catalog omits those identifiers.

The served model and provider determine the candidate listing. A recorded
ID must match exactly when any candidate supplies an ID. A recorded tag
must match ignoring case when any remaining candidate supplies a tag.
An omitted field permits matching on the remaining evidence. The requested
route can supply a price only if the served model has no listing for that
provider. Distinct prices or an explicit mismatch leave pricing unresolved.
Such calls retain their provider and paid cost but contribute no paid-to-list
ratio. See `unresolved_endpoint_pricing_calls` for the count.

The December 22 study used this collection pattern: the harness saved each OpenRouter turn's generation id, a localhost metadata-only proxy added `X-OpenRouter-Metadata: enabled` and recorded the selected provider, candidate endpoints and response usage cost, and endpoint listings were snapshotted at the start and end of the run. The report's `providers` aggregates remain the historical observations from that collection. The matcher described above applies to subsequent offline analyses. To collect inputs for a later run, save the response header `X-Generation-Id` (or the generation record fetched from the generation API with the run's key), the opt-in `openrouter_metadata` field where present, and an endpoint listing snapshot dated at the start and end of the run. Cache hits strip `openrouter_metadata`, so the generation record is the durable source. Synthetic fixtures of all three payload shapes live in [the attribution tests](../../tests/test_attribution.py); no receipt-level billing belongs in the public archive.

## Report pipeline

- [Build entry point](../../scripts/report/build.py) selects the prepared Template checkout from `--template-root` or `TEMPLATE_ROOT`. It generates figures, hydrates and synchronizes the sections, registers figures, renders the Template PDF and runs the render checker in order.
- [Figures](../../scripts/report/figures.py) produces the cover and eight body plots under `output/figures/` from the archived study data.
- [Hydration](../../scripts/report/hydrate.py) obtains the CLI token map and writes resolved sections and token data under `output/`.
- [Resolved mirror](../../scripts/report/sync_resolved.py) validates the hydrated sections and adjusts local image destinations for the tracked copy.
- [Figure registry](../../scripts/report/register.py) checks the hydrated and resolved links against the generated files and records the [alt text](../manuscript/figure_alt.json) for Template.
- [Render checks](../../scripts/report/check_render.py) use Poppler and render logs to verify the report's title, numbering, references and figures and scan for accidental disclosures. Private answer-sentence comparison is conditional on original receipts supplied outside the public archive.

## Internal Python modules

[Manuscript](../../src/icoop/manuscript.py) reads aggregates, resolves tokens, checks content and maintains the PDF stamp. [Design](../../src/icoop/design.py) defines route, comparison and task records. [Redaction](../../src/icoop/redact.py) provides output screening helpers. [Attribution](../../src/icoop/attribution.py) normalizes exported OpenRouter generation records, endpoint listings and router metadata and summarizes serving-provider shares, fallback attempts and paid-versus-endpoint-list ratios. The archive uses these modules internally as part of the report build or attribution command.
