# Limits {#sec:limits}

- **No energy, emissions or attestation.** A price gap between a green route and
  OpenRouter is a gap in route price, not a measured cost of renewable power. Enclave
  routes are taken as their providers describe them; the study measured their price and
  speed, not their attestation.
- **Same name, same weights?** Each comparison names one open-weight model on both
  routes, but the study did not test that both routes served the same weights; hosted
  APIs do not always serve the weights a model name implies [@gao2025model].
- **Unseen endpoints in the archived run.** OpenRouter reports the provider that served
  each request, through the generation record's `provider_name` and `provider_responses`
  and the opt-in `openrouter_metadata` field, and its endpoint listing gives each
  endpoint's price and quantization [@openrouter-generation; @openrouter-router-metadata;
  @openrouter-routing]. The study harness did not save these fields, so the archived run
  cannot say which endpoint served any call, cannot separate a route's mean price into
  endpoint mix and marketplace markup, and cannot check that the endpoint's numeric
  precision matched the co-op's. OpenRouter's endpoints for these models differ in price
  and numeric precision; the co-op does not publish its upstreams' precision. A later
  run that records the generation id, generation record, router metadata and endpoint
  snapshot can make those checks (@sec:attribution).
- **Cached input.** The per-call session id did not stop every provider from serving
  cached input. Outside the multi-turn exploration task, which reads its own earlier
  turns from cache by design, {{CACHED_SINGLE}} of {{SINGLE_CALLS}} successful calls
  read cached input, most of them on {{CACHED_MOSTLY_ROUTES}} routes ([@tbl:cache]).
  Billed cost includes any cache discount. Both gpt-oss-120b routes cached heavily, and
  Gemma 4 31B's OpenRouter TEE route read cached input on
  {{CACHE_GEMMA_4_31B_OPENROUTER_TEE_CACHED}} of {{CACHE_GEMMA_4_31B_OPENROUTER_TEE_CALLS}}
  single-turn calls against {{CACHE_GEMMA_4_31B_OPENROUTER_CACHED}} of
  {{CACHE_GEMMA_4_31B_OPENROUTER_CALLS}} on its ordinary route, so that model's cost
  ratio inside OpenRouter ({{OR_TEE_STD_GEMMA_4_31B_COST}}) may partly reflect the
  discount. The paid-versus-list figures leave cached calls out.
- **Small samples.** Each cell has {{CELL_MIN}} to {{CELL_MAX}} successful calls, from
  one host over a few hours. Time ratios within {{NOISE_RATIO}} of parity are read as
  noise unless they repeat across tasks.
- **Uncertainty and multiplicity.** Each comparison is a descriptive ratio over medians
  from cells of that size; round ranges show stability across rounds and are not
  confidence intervals. A lead is a consistency rule, not a hypothesis test, and no
  multiplicity correction is applied across the {{COMPARISONS}} comparisons and their
  measures. Differences near parity, such as the {{NEAR_PARITY_MODEL}} green comparison
  ({{NEAR_PARITY_COST}}), should be read with the task sensitivity in @sec:cost.
- **Mechanical grading.** The graders check format and answers; they do not judge prose.
  The summary excerpt ends before the parser class it is asked about, so only its class
  list is graded, and a model that stops to ask for the rest of the module scores zero
  on that call.
- **The pilot's prompts** carried the harness's context, which the study turned off.
- **Held observations.** Observations that the co-op should see first are held for a
  private report to it and are not part of this report. One of them concerns
  {{COOP_PAID_HELD}}, which the paid-versus-list comparison ([@sec:paid]) leaves out.

{{TABLE_CACHE}}

: Routes whose single-turn calls read cached input, and how many. {#tbl:cache}
