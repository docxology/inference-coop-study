# Study data and evidence

The archived aggregates describe the December 14, 2026 study. The [method](../manuscript/03_method.md) defines the routes, comparisons, timing and scoring measures. The [limitations](../manuscript/07_limits.md) explain what those measures support.

| Input | Contents |
| --- | --- |
| [facts.json](data/facts.json) | Study design, run totals, model and route groupings, recorded cost and timing aggregates, comparison summaries, and sourced price notes. |
| [comparisons.csv](data/comparisons.csv) | Per-task paired comparisons with group, model, route A and B, cost and timing ratios, throughput ratio and both scores. The code defines the direction as B divided by A. |
| [pilot.json](data/pilot.json) | Separate pilot summary, including run and cache observations, recorded allowance changes, and ratios. |

The [Stage 04 claim ledger](stage-04-claim-ledger.json) records source locations for local definitions, model-name tokens and mathematical notation used by Template validation.

The archive supports reproducing the report's tables, figures and prose from these inputs. Repeating the original collection procedure requires its harness, and reconstructing receipt-level billing requires the raw provider receipts. Verifying historical list prices requires dated copies of provider pricing pages. Verifying present prices or routing behavior requires current provider evidence. The study measured billed cost, elapsed time and scores. The green and enclave designations come from the route descriptions. The archive supplies no independent measurement of energy, emissions or enclave attestation.

## Citation notes

The `docxology-template` entry lists the title “Research Project Template.”
The DOI record gives the title *A template/ approach to Reproducible
Generative Research: Architecture and Ergonomics from Configuration through
Publication*. [DOI record](https://doi.org/10.5281/zenodo.19139090)

The `gao2025model` entry cites the ICLR 2025 paper by Irena Gao, Percy Liang,
and Carlos Guestrin. Its DOI, `10.48550/arXiv.2410.20247`, identifies the arXiv
preprint. [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d73234a13815fc1f9779dd17d89be9b4-Abstract-Conference.html) · [arXiv record](https://arxiv.org/abs/2410.20247)
