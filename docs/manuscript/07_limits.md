# Limits {#sec:limits}

- **No energy, emissions or attestation.** A price gap between a green route and
  OpenRouter is a gap in route price, not a measured cost of renewable power. Enclave
  routes are taken as their providers describe them; the study measured their price and
  speed, not their attestation.
- **Same name, same weights?** Each comparison names one open-weight model on both
  routes, but the study did not test that both routes served the same weights; hosted
  APIs do not always serve the weights a model name implies [@gao2025model].
- **ZDR-restricted OpenRouter route.** OpenRouter calls in this run were made under
  account privacy settings that enforce zero data retention (ZDR), so OpenRouter's
  router selected only among ZDR-eligible endpoints. Its route here is therefore the
  ZDR-eligible marketplace, not every endpoint OpenRouter lists: price levels and
  provider shares can differ from an account without that setting. Of the
  {{OR_ZDR_LISTED_ENDPOINTS}} endpoints listed for these OpenRouter routes,
  {{OR_ZDR_ELIGIBLE_ENDPOINTS}} ({{OR_ZDR_ELIGIBLE_PCT}}) were ZDR-eligible.
  {{ZDR_ROUTE_MODEL}}'s only listed OpenRouter endpoint was excluded, so its OpenRouter
  route completed no calls and its comparison is omitted from the ranges, leads and
  baskets.
- **Endpoints, providers and precision.** OpenRouter's serving provider, router attempt
  and selected endpoint were recorded for every OpenRouter turn, and the endpoint
  listing snapshot gave prices and quantization (@sec:providers). A provider name is
  OpenRouter's label and can cover several service tiers or quantizations; the endpoint
  listed for a turn is the one whose list price matched its bill. The co-op does not
  publish its upstreams' precision, so the study cannot check that both routes served
  the same numeric precision, only report the quantization mix on OpenRouter
  (@sec:providers). A turn whose provider is missing from the snapshot
  ({{OR_PROV_UNLISTED}} turns) or whose billed cost matches no listed endpoint
  ({{OR_PROV_UNMATCHED}} turns) carries no endpoint quantization.
- **Provider capture.** OpenRouter requests went through a localhost metadata-only
  proxy that added `X-OpenRouter-Metadata: enabled`, streamed responses unchanged and
  logged only metadata; it introduced one local hop. omp's model and provider fallback
  chains were disabled, so no fallback event occurred ({{OR_PROV_FALLBACKS}});
  OpenRouter calls used a second OpenRouter API key after the first reached its monthly
  key limit. Co-op calls did not pass through the proxy.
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
- **Small samples.** Each cell that completed calls has {{CELL_MIN}} to {{CELL_MAX}}
  successful calls, from one host over a few hours. Time ratios within {{NOISE_RATIO}} of parity are read as
  noise unless they repeat across tasks.
- **Uncertainty and multiplicity.** Each comparison is a descriptive ratio over medians
  from cells of that size; the bootstrap interval resamples rounds under this schedule and
  ignores task-sampling and between-host variation, so it is not a full uncertainty
  interval. A lead is a consistency rule, not a hypothesis test, and no multiplicity
  correction is applied across the {{COMPARISONS}} comparisons and their measures. Differences near parity should be read with the task sensitivity noted in
  @sec:cost.
- **Mechanical grading.** The graders check format and answers; they do not judge prose.
  The summary excerpt ends before the parser class it is asked about, so only its class
  list is graded, and a model that stops to ask for the rest of the module scores zero
  on that call.
- **The pilot's prompts** carried the harness's context, which the study turned off.
- **Held observations.** Observations that the co-op should see first are held for a
  private report to it and are not part of this report. {{COOP_PAID_HELD_LIMIT}}

{{TABLE_CACHE}}

: Routes whose single-turn calls read cached input, and how many. {#tbl:cache}
