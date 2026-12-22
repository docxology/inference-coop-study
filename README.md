# Inference Cooperative and OpenRouter

Price and Performance Analysis of the Same Open-Weight Models on Green, Enclave, and Marketplace Routes.

Daniel Ari Friedman, version 2026.12.14.

This archive holds a report and everything that rebuilds its PDF from the study's
aggregates. The report compares what the [Inference Cooperative](https://inference.coop/)
and [OpenRouter](https://openrouter.ai/) charged, and how long they took, for the same
open-weight models on green, enclave and marketplace routes.

- **The report:** [output/pdf/inference-coop-study.pdf](output/pdf/inference-coop-study.pdf)
- **DOI:** [10.5281/zenodo.25219740](https://doi.org/10.5281/zenodo.25219740)
- **Source:** <https://github.com/docxology/inference-coop-study>
- **How to cite:** [CITATION.cff](CITATION.cff)
- **Documentation:** [Study data, local commands and manuscript build](docs/README.md)

## What it finds

The report's abstract, with its numbers drawn from the aggregates in `docs/study/data/`:

> The Inference Cooperative serves open-weight models to its members through upstream providers it describes as running on renewable power or inside hardware enclaves. OpenRouter serves many of the same weights through a marketplace of provider endpoints. This report measures what the same model costs, how long it takes and how its answers score, on each.

> On 2026-12-14, 2,002 calls ran one at a time through one agent harness, across 22 routes for 8 models and 7 kinds of ordinary agent work; 1,999 succeeded. Against OpenRouter's ordinary route for the same weights, the co-op's green routes cost 1.06× to 3.02× as much per call across 5 models, with model time from 0.85× to 1.88× and a mean score difference of +0.00. Its enclave routes cost 1.59× to 3.81× as much across 4 models. For DeepSeek V4.1 Flash, the co-op's enclave route cost 1.53× as much as OpenRouter's enclave route and took 0.29× of its model time. These ranges leave out the 1 comparison (Kimi K3.1 Pro) whose ratios rest on a single task. Counting a lead only where one route was better overall and in every round, over all 11 comparisons with a co-op route (Kimi K3.1 Pro included), OpenRouter's route led on cost in 10 and the co-op's in none; OpenRouter's first token came sooner in 7, and neither led on model time in 8 or on mean score in 10.

> Leaving out one call held for a private report to the co-op, every co-op call that read no cached input was billed at its listed price, and the co-op's meter matched the recorded costs to within 0.9% in each segment of the run. On OpenRouter, the median call on a route paid from 0.13× to 2.41× of the model's headline price. The study measured price, time and scores, not energy, emissions or enclave attestation, so each gap it reports is a gap in route price, not a measured cost of renewable power or of privacy.

## What is here

| Path | What it holds |
|---|---|
| `docs/manuscript/` | The report's sections, references, figure alt text and render configuration |
| `docs/study/data/` | The aggregates every number, table and figure is drawn from |
| `src/icoop/` | The study's design and the code that turns the aggregates into the text's numbers and tables, plus the offline attribution reader for OpenRouter generation records |
| `scripts/report/` | The build: figures, token hydration, the render and its check |
| `tests/` | Tests of that code: tokens, the typed-number scan, cross-references, the leak check |
| `output/pdf/` | The rendered PDF and the stamp that binds it to its sources |
| `CHANGELOG.md` | What each version changed |

## What is not here

The harness that made the calls is not part of this archive, nor are the run's receipts.
The receipts hold the models' answers, and the report quotes none of them. The archived
harness did not save OpenRouter's serving-provider metadata, so the archived calls cannot
be attributed to endpoints; `bin/icoop attribution` reads exported generation records and
an endpoint snapshot for a later run ([the command reference](docs/api/README.md#attribution-command)).

## Check and rebuild

The check needs Python 3 and its standard library only; this archive's tests passed under
Python 3.14.10 when it was written:

```bash
bash scripts/gate.sh
```

It runs the tests, then confirms that no digit is typed into the text, that every token
is known, that the versions agree, and that the PDF's stamp matches its sources.

Rebuilding the PDF needs a checkout of the
[docxology research template](https://github.com/docxology/template) at commit
[`6f10881c97ff`](https://github.com/docxology/template/tree/6f10881c97ffe8954b84c82951fb804b545b595d), the one this PDF was rendered with (its stamp,
`output/pdf/inference-coop-study.json`, records it), with that checkout's Python environment, and poppler.
The template renders a project through a link in its `projects/working/` folder named after
this folder:

```bash
ln -s "$PWD" TEMPLATE/projects/working/"$(basename "$PWD")"
python3 scripts/report/build.py --template-root TEMPLATE
```

## License

The code (`bin/`, `src/`, `scripts/`, `tests/`) is released under the MIT License; see [LICENSE](LICENSE). The report's text, figures and data are released under CC-BY-4.0; see [LICENSE-CC-BY-4.0.md](LICENSE-CC-BY-4.0.md).
