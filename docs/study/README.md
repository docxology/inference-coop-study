# Study data and evidence

The archived aggregates describe the December 22, 2026 study: a re-run of the December
14 design with OpenRouter serving-provider attribution, made under account privacy
settings that enforce zero data retention (ZDR). The [method](../manuscript/03_method.md)
defines the routes, comparisons, timing and scoring measures. The
[limitations](../manuscript/07_limits.md) explain what those measures support.

| Input | Contents |
| --- | --- |
| [facts.json](data/facts.json) | Study design, run totals, model and route groupings, recorded cost and timing aggregates, comparison summaries with bootstrap intervals, serving-provider and endpoint-price summaries, and sourced price notes. |
| [comparisons.csv](data/comparisons.csv) | Per-task paired comparisons with group, model, route A and B, cost and timing ratios, throughput ratio and both scores. The code defines the direction as B divided by A. |
| [pilot.json](data/pilot.json) | Separate pilot summary, including run and cache observations, recorded allowance changes, and ratios. |

The [Stage 04 claim ledger](stage-04-claim-ledger.json) records source locations for local definitions, model-name tokens and mathematical notation used by Template validation.

The archive supports reproducing the report's tables, figures and prose from these inputs. Repeating the original collection procedure requires its harness, and reconstructing receipt-level billing requires the raw provider receipts. Verifying historical list prices requires dated copies of provider pricing pages. Verifying present prices or routing behavior requires current provider evidence. The study measured billed cost, elapsed time and scores. The green and enclave designations come from the route descriptions. The archive supplies no independent measurement of energy, emissions or enclave attestation.

## Serving-provider attribution

OpenRouter exposes the provider that served a request through the response `provider` field where present, the `X-Generation-Id` header and the generation record's `provider_name` and `provider_responses`, and through the opt-in `openrouter_metadata` object; its endpoint listing gives each endpoint's price, quantization and service tier. In the December 22 study, the harness recorded the generation id of every OpenRouter assistant turn, a localhost metadata-only proxy added the opt-in header and logged the selected provider, candidate endpoints and usage cost, and endpoint listings were snapshotted before and after the run. The `providers` block of `facts.json` summarizes that capture: 998 successful OpenRouter calls across 12 routes, all attributed to one of 46 serving providers over 1,577 assistant turns, with 909 of 919 non-cached turns matching a listed endpoint price for their tokens (98.9%) and no fallback events. OpenRouter calls ran under ZDR-enforcing account settings, so its router considered only ZDR-eligible endpoints; 267 of the 307 endpoints listed for these routes (87.0%) were eligible, and Qwen3.5 122B's only listed endpoint was excluded, leaving that comparison without ratios.

The December 14 study predates this capture and had no serving-provider attribution at the call level. The archive includes an offline [attribution command](../api/README.md#attribution-command) that reads exported generation records and endpoint snapshots, applies the same normalization to provider shares, fallback attempts, quantization mix and paid-versus-endpoint-list ratios, and can summarize a later run. For a recent run, the account's generation logs and activity endpoint can also group completed usage by provider and endpoint; those require the account's own credentials and are outside the archive. Endpoint listings and prices are historical observations: the archived `prices.read` date binds them, and current API listings can differ.

## Citation notes

The `docxology-template` entry lists the title “Research Project Template.”
The DOI record gives the title *A template/ approach to Reproducible
Generative Research: Architecture and Ergonomics from Configuration through
Publication*. [DOI record](https://doi.org/10.5281/zenodo.19139090)

The `gao2025model` entry cites the ICLR 2025 paper by Irena Gao, Percy Liang,
and Carlos Guestrin. Its DOI, `10.48550/arXiv.2410.20247`, identifies the arXiv
preprint. [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d73234a13815fc1f9779dd17d89be9b4-Abstract-Conference.html) · [arXiv record](https://arxiv.org/abs/2410.20247)
