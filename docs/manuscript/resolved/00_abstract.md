# Abstract {#sec:abstract .unnumbered}

The Inference Cooperative serves open-weight models to its members through upstream
providers it describes as running on renewable power or inside hardware enclaves
[@coop-models]. OpenRouter serves many of the same weights through a marketplace of
provider endpoints [@openrouter-routing]. This report measures what the same model
costs, how long it takes and how its answers score, on each.

On 2026-12-22, 1,931 calls ran one at a time through one agent harness, across
22 routes for 8 models and 7 kinds of ordinary agent work;
1,907 succeeded. Against OpenRouter's ordinary route for the same weights, the
co-op's green routes cost 1.12× to 3.09× as much per
call across 4 models, with model time from 0.88× to
2.40× and a mean score difference of -0.02. Its
enclave routes cost 1.63× to 3.40× as much across
4 models. For DeepSeek V4.1 Flash, the co-op's enclave route cost
1.36× as much as OpenRouter's enclave route and took
0.24× of its model time. These ranges leave out the
2 thin comparisons whose ratios rest on fewer than half the tasks
both routes completed: Kimi K3.1 Pro (co-op green against OpenRouter) and GLM 5.3 (co-op TEE against co-op green). Counting a lead only where one route was
better overall and in every round, over all 10 comparisons with a co-op
route (Kimi K3.1 Pro included), OpenRouter's route led on cost in
8 and the co-op's in none; OpenRouter's first token came
sooner in 4, and neither led on model time in 6 or
on mean score in 10.

Every co-op call that read no cached input was billed at its listed price. The co-op's meter matched
the recorded costs to within 2.2% in each segment of the run. On
OpenRouter, the median call on a route paid from 0.69× to 1.96× of
the model's headline price. Recording each OpenRouter call's serving provider showed
46 providers across 998 of 998
successful calls; the billed cost matched a listed endpoint price on
98.9% of non-cached turns, and against that serving endpoint's list
price the median call paid 1.000× (range
1.000×–1.001×). OpenRouter calls ran under account settings enforcing zero
data retention, so its route covers the ZDR-eligible marketplace; Qwen3.5 122B's
OpenRouter route was unavailable under those settings. The study measured price, time
and scores,
not energy, emissions or enclave attestation, so each gap it reports is a gap in route
price, not a measured cost of renewable power or of privacy.
