# Discussion {#sec:discussion}

**Price.** For the same weights and the same tasks, the co-op route cost more per call in
{{COOP_DEARER}} of {{COOP_VS_OR}} comparisons with OpenRouter, and in
{{COOP_DEARER_EVERY_ROUND}} of them it cost more in every round. The co-op's list prices
sit above OpenRouter's headline prices for most of these models ([@tbl:prices]), and the
co-op bills its list price, while OpenRouter's calls paid anywhere from well below to
well above their headline ([@fig:paid-vs-list]). The co-op runs each model on one named
upstream; OpenRouter lists several endpoints at different prices for most of these
models and picks among them per request [@openrouter-routing]. Measurements of hosted
open-weight APIs elsewhere find that providers serving the same model differ more in
speed than in listed price [@li2026sameservice]. Upstream prices, scale, margin and
currency could each contribute to the gap; this study does not separate them.
OpenRouter's generation record names the provider that served each call and its endpoint
listing carries each endpoint's price and quantization [@openrouter-generation;
@openrouter-router-metadata]. In this run, the recorded provider and endpoint snapshot
matched the billed cost to a listed endpoint price on {{OR_PROV_MATCHED}} of
{{OR_PROV_NONCACHED}} non-cached turns (@sec:providers). The co-op runs each model on
one named upstream and bills its list price; OpenRouter chooses among endpoints whose
listed prices for the same tokens span {{OR_PROV_ENDPOINT_MULT_MIN}} to
{{OR_PROV_ENDPOINT_MULT_MAX}} of the headline (median {{OR_PROV_ENDPOINT_MULT_MEDIAN}}).
The route-level gap therefore compares one priced route with a marketplace that picks
an endpoint per call; the spread of paid-versus-headline multiples is endpoint
selection, not a hidden marketplace fee. Endpoint quantization also differs
(@sec:providers); the co-op does not publish its upstreams' precision, so this study
cannot adjust for precision.

**Time.** On the green routes, model time ranged from {{GREEN_OR_TIME_MIN}} to
{{GREEN_OR_TIME_MAX}} of OpenRouter's, and the first token came later. The higher price
per call came with no consistent gain or loss in model time: in {{LEAD_TIME_NEITHER}} of
the {{COOP_VS_OR}} comparisons with OpenRouter neither service led on it, while
OpenRouter's first token came sooner in {{LEAD_TTFT_OR}} ([@tbl:leads]).

**Scores.** The graders rarely separated the routes. Of the {{COOP_VS_OR}} comparisons
with OpenRouter, OpenRouter's route led on mean score in {{LEAD_SCORE_OR}}, the co-op's
in {{LEAD_SCORE_COOP}}, and neither in {{LEAD_SCORE_NEITHER}}. {{LEAD_SCORE_SENTENCE}}
The largest mean-score gap, {{LARGEST_SCORE_GAP_MODEL}} ({{LARGEST_SCORE_GAP_DIFF}}),
belongs to a thin comparison (@sec:thin) whose score covers every task both routes
completed.

**Enclaves.** Choosing the co-op's Tinfoil route over its green route cost
{{COOP_TEE_GREEN_COST_MIN}} to {{COOP_TEE_GREEN_COST_MAX}} as much, with model time from
{{COOP_TEE_GREEN_TIME_MIN}} to {{COOP_TEE_GREEN_TIME_MAX}}. On OpenRouter, the `:tee`
routes took {{OR_TEE_STD_TIME_MIN}} to {{OR_TEE_STD_TIME_MAX}} of the ordinary route's
model time. For the one model with an enclave route on both providers, DeepSeek V4.1 Flash,
 the co-op's was faster ({{TEE_ORTEE_TIME_MIN}} of the model time) and dearer
({{TEE_ORTEE_COST_MIN}} of the cost). Each of these compares whole routes, upstream
included, and none checks an attestation. A benchmark of GPU enclave mode on one
vendor's hardware puts most of its inference overhead in transfers between host and GPU
[@zhu2024confidential]; because each enclave route here also changes the upstream, this
study cannot separate the enclave's share of a time or price gap.

**The allowance.** A member's monthly allowance is the same whatever they contribute
[@coop-pricing], so inside it the useful measure is how much work it buys. For
{{BASKET_COOP_FEWER}} of {{BASKET_PAIRS}} pairs of a co-op route and an OpenRouter route,
the allowance buys fewer baskets than the same dollars buy as OpenRouter credit
([@tbl:baskets]). What a member pays to belong, and what they would otherwise spend, are
outside this study.

**Green power and privacy.** The study measured what each route charged and how long it
took. It did not measure energy, emissions or the protection an enclave gives. A member
who chooses a green or enclave route for those reasons pays the route prices reported
here; this report cannot say how much of that price the renewable power or the enclave
accounts for. Published measurements show the energy of inference varying with the
model, the task and the hardware [@samsi2023words; @luccioni2024power], and an API
reports none of it.
