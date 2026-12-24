# Introduction {#sec:introduction}

A member of the Inference Cooperative receives the same monthly usage allowance,
{{ALLOWANCE}}, whatever they contribute, shared between the co-op's chat and its API
[@coop-pricing]. The co-op routes each open-weight model to an upstream provider. Its
green routes run on GreenPT [@greenpt] and Regolo [@regolo], which the co-op describes
as EU-hosted on renewable power; its private routes run on Tinfoil [@tinfoil], in
hardware enclaves (trusted execution environments, TEEs) whose integrity can be checked
by remote attestation [@coop-models].

OpenRouter lists the same open-weight models from many providers. For each request it
picks a provider by comparing what a good response would cost at each one, not by list
price alone [@openrouter-routing], so the price a call pays can differ from the price on
the model's page. Some models also have a `:tee` variant served from an enclave.
OpenRouter passes the providers' prices through and, on its pay-as-you-go plan, charges
{{OR_CARD_FEE}} (at least {{OR_CARD_FEE_MIN}}) on card purchases of credit
[@openrouter-faq].

Earlier measurements frame the question without answering it. A study of hosted
open-weight APIs found that providers serving the same model differ in latency,
throughput, context length and error behavior more than in listed price [@li2026sameservice], and the
same model name does not always mean the same served weights [@gao2025model]; one
response proposes trusted execution environments as a way to check what an API serves
[@cai2025auditing]. Benchmarks of GPU enclaves [@zhu2024confidential] and of inference
energy [@samsi2023words; @luccioni2024power] measure what hardware does, not what a
route charges. None of these measured a cooperative's routes.

The question here is practical: for the same weights, on the same tasks, what does each
route charge per call, how long does it take, and does the answer change? The study
holds the harness, the tasks and the order of calls fixed and varies only the route
(@sec:method). It reports price, time and scores, and which route leads on each
(@sec:results), a smaller pilot run on {{PILOT_DATE}} (@sec:pilot), what the numbers do and do not support (@sec:discussion), and its
limits (@sec:limits). It does not measure energy, emissions or attestation.
