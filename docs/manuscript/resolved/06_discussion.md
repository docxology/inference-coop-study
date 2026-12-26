# Discussion {#sec:discussion}

**Price.** For the same weights and the same tasks, the co-op route cost more per call in
10 of 10 comparisons with OpenRouter, and in
8 of them it cost more in every round. The co-op's list prices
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
matched the billed cost to a listed endpoint price on 909 of
919 non-cached turns (@sec:providers). The co-op runs each model on
one named upstream and bills its list price; OpenRouter chooses among endpoints whose
listed prices for the same tokens span 0.21× to
18.10× of the headline (median 1.00×).
The route-level gap therefore compares one priced route with a marketplace that picks
an endpoint per call; the spread of paid-versus-headline multiples is endpoint
selection, not a hidden marketplace fee. Endpoint quantization also differs
(@sec:providers); the co-op does not publish its upstreams' precision, so this study
cannot adjust for precision.

**Time.** On the green routes, model time ranged from 0.88× to
2.40× of OpenRouter's, and the first token came later. The higher price
per call came with no consistent gain or loss in model time: in 6 of
the 10 comparisons with OpenRouter neither service led on it, while
OpenRouter's first token came sooner in 4 ([@tbl:leads]).

**Scores.** The graders rarely separated the routes. Of the 10 comparisons
with OpenRouter, OpenRouter's route led on mean score in none, the co-op's
in none, and neither in 10. On these tasks and graders, the co-op's higher price bought no higher score.
The largest mean-score gap, Kimi K3.1 Pro (−0.26),
belongs to a thin comparison (@sec:thin) whose score covers every task both routes
completed.

**Enclaves.** Choosing the co-op's Tinfoil route over its green route cost
1.10× to 1.10× as much, with model time from
1.02× to 1.02×. On OpenRouter, the `:tee`
routes took 2.06× to 3.51× of the ordinary route's
model time. For the one model with an enclave route on both providers, DeepSeek V4.1 Flash,
 the co-op's was faster (0.24× of the model time) and dearer
(1.36× of the cost). Each of these compares whole routes, upstream
included, and none checks an attestation. A benchmark of GPU enclave mode on one
vendor's hardware puts most of its inference overhead in transfers between host and GPU
[@zhu2024confidential]; because each enclave route here also changes the upstream, this
study cannot separate the enclave's share of a time or price gap.

**The allowance.** A member's monthly allowance is the same whatever they contribute
[@coop-pricing], so inside it the useful measure is how much work it buys. For
9 of 10 pairs of a co-op route and an OpenRouter route,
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
