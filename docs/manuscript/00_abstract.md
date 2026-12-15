# Abstract {#sec:abstract .unnumbered}

The Inference Cooperative serves open-weight models to its members through upstream
providers it describes as running on renewable power or inside hardware enclaves
[@coop-models]. OpenRouter serves many of the same weights through a marketplace of
provider endpoints [@openrouter-routing]. This report measures what the same model
costs, how long it takes and how its answers score, on each.

On {{RUN_DATE}}, {{CALLS}} calls ran one at a time through one agent harness, across
{{ROUTES}} routes for {{SETS}} models and {{TASKS}} kinds of ordinary agent work;
{{CALLS_OK}} succeeded. Against OpenRouter's ordinary route for the same weights, the
co-op's green routes cost {{GREEN_OR_COST_MIN}} to {{GREEN_OR_COST_MAX}} as much per
call across {{GREEN_OR_N}} models, with model time from {{GREEN_OR_TIME_MIN}} to
{{GREEN_OR_TIME_MAX}} and a mean score difference of {{GREEN_OR_SCORE_DIFF}}. Its
enclave routes cost {{TEE_OR_COST_MIN}} to {{TEE_OR_COST_MAX}} as much across
{{TEE_OR_N}} models. For DeepSeek V4.1 Flash, the co-op's enclave route cost
{{TEE_ORTEE_COST_MIN}} as much as OpenRouter's enclave route and took
{{TEE_ORTEE_TIME_MIN}} of its model time. These ranges leave out the
{{THIN_COMPARISONS}} comparison ({{THIN_MODEL}}) whose ratios rest on a single task.
Counting a lead only where one route was better overall and in every round, over all
{{COOP_VS_OR}} comparisons with a co-op route ({{THIN_MODEL}} included), OpenRouter's route
led on cost in {{LEAD_COST_OR}} and the co-op's in {{LEAD_COST_COOP}}; OpenRouter's first token came sooner in
{{LEAD_TTFT_OR}}, and neither led on model time in {{LEAD_TIME_NEITHER}} or on mean score
in {{LEAD_SCORE_NEITHER}}.

Leaving out {{COOP_PAID_HELD}} held for a private report to the co-op, every co-op call
that read no cached input was billed at its listed price, and the co-op's meter matched
the recorded costs to within {{METER_DEVIATION_PCT}} in each segment of the run. On
OpenRouter, the median call on a route paid from {{OR_PAID_MIN}} to {{OR_PAID_MAX}} of
the model's headline price. The study measured price, time and scores,
not energy, emissions or enclave attestation, so each gap it reports is a gap in route
price, not a measured cost of renewable power or of privacy.
