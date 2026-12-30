# Routes and prices {#sec:routes}

The study ran 8 open-weight models on 22 routes: 10 on the
co-op and 12 on OpenRouter ([@tbl:routes]). A co-op green route is the
model on GreenPT or Regolo; a co-op TEE route is the model on Tinfoil. An OpenRouter
route is the plain model id, the one a user gets by default, and an OpenRouter TEE route
is its `:tee` variant. For DeepSeek V4.1 Flash, OpenRouter's `:tee` variant exists only
for the dated snapshot `deepseek-v4.1-flash-1017`, so both the plain id and that
snapshot are in the data. Every route's full identifier is listed in @sec:route-ids.

| [Model]{.header} | [co-op green]{.header} | [co-op TEE]{.header} | [OpenRouter]{.header} | [OpenRouter TEE]{.header} |
| :------------- | :-------- | :-------- | :--------------------------- | :------------------------------- |
| DeepSeek V4.1 Flash | GreenPT | Tinfoil | `deepseek-v4.1-flash` and `deepseek-v4.1-flash-1017` | `deepseek-v4.1-flash-1017:tee` |
| GLM 5.3 | GreenPT | Tinfoil | `glm-5.3` | — |
| GLM 5.3 Flash | GreenPT | — | `glm-5.3-flash` | `glm-5.3-flash:tee` |
| Gemma 4 31B | Regolo | — | `gemma-4-31b-it` | `gemma-4-31b-it:tee` |
| Qwen3.5 122B | Regolo | — | `qwen3.5-122b-a10b` | — |
| Kimi K3.1 Pro | GreenPT | — | `kimi-k3.1-pro` | — |
| gpt-oss-120b | — | Tinfoil | `gpt-oss-120b` | — |
| Inkling 2 Small | — | Tinfoil | `inkling-2-small` | — |

: Upstream provider of each co-op route and OpenRouter model id of each OpenRouter route. A dash means the route does not exist for that model. {#tbl:routes}

Each route's list price, in US dollars per million tokens, is in [@tbl:prices], read on
2026-12-22. A co-op price is the price its gateway meters. An OpenRouter price is
the headline on the model's page; because a call is billed at the price of whichever
endpoint serves it, the median price across that model's endpoints is shown too. When
read, OpenRouter listed 487 models from 137 providers, with
21 `:tee` variants. Its endpoints for these models differ in price and
in numeric precision; the co-op does not publish its upstreams' precision.

OpenRouter calls in this run were made under account settings enforcing zero data
retention (ZDR), so its router selected only among ZDR-eligible endpoints. That
narrowed the marketplace: of the 307 endpoints listed for these
OpenRouter routes, 267 (87.0%) were
ZDR-eligible. Qwen3.5 122B's only listed OpenRouter endpoint did not qualify, so
its OpenRouter route completed no calls, leaving 1 OpenRouter
route with no data and its comparison with no ratios.

| [Model]{.header} | [Route]{.header} | [Input]{.header} | [Output]{.header} | [Endpoint median, input]{.header} | [Endpoint median, output]{.header} |
| :------------- | :----------------------------- | --------: | ---------: | --------------: | ---------------: |
| DeepSeek V4.1 Flash | co-op green | \$0.385 | \$1.550 | — | — |
| DeepSeek V4.1 Flash | co-op TEE | \$0.600 | \$1.450 | — | — |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash`) | \$0.130 | \$0.590 | \$0.203 | \$0.720 |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash-1017`) | \$0.098 | \$0.294 | \$0.150 | \$0.600 |
| DeepSeek V4.1 Flash | OpenRouter TEE | \$0.300 | \$1.200 | \$0.300 | \$1.200 |
| GLM 5.3 | co-op green | \$1.176 | \$4.704 | — | — |
| GLM 5.3 | co-op TEE | \$1.800 | \$5.750 | — | — |
| GLM 5.3 | OpenRouter | \$0.077 | \$1.554 | \$1.050 | \$3.444 |
| GLM 5.3 Flash | co-op green | \$0.118 | \$0.470 | — | — |
| GLM 5.3 Flash | OpenRouter | \$0.110 | \$0.600 | \$0.124 | \$0.412 |
| GLM 5.3 Flash | OpenRouter TEE | \$0.080 | \$0.500 | \$0.080 | \$0.500 |
| Gemma 4 31B | co-op green | \$0.428 | \$0.641 | — | — |
| Gemma 4 31B | OpenRouter | \$0.200 | \$0.400 | \$0.140 | \$0.355 |
| Gemma 4 31B | OpenRouter TEE | \$0.096 | \$0.296 | \$0.120 | \$0.370 |
| Qwen3.5 122B | co-op green | \$0.641 | \$3.635 | — | — |
| Qwen3.5 122B | OpenRouter | \$0.260 | \$2.080 | \$0.260 | \$2.080 |
| Kimi K3.1 Pro | co-op green | \$2.309 | \$11.545 | — | — |
| Kimi K3.1 Pro | OpenRouter | \$0.230 | \$8.991 | \$2.000 | \$10.000 |
| gpt-oss-120b | co-op TEE | \$0.150 | \$0.600 | — | — |
| gpt-oss-120b | OpenRouter | \$0.090 | \$0.360 | \$0.130 | \$0.600 |
| Inkling 2 Small | co-op TEE | \$0.300 | \$1.000 | — | — |
| Inkling 2 Small | OpenRouter | \$0.150 | \$0.500 | \$0.300 | \$1.000 |

: List prices in US dollars per million tokens. Endpoint medians apply to OpenRouter routes only. {#tbl:prices}

In 11 of the 11 comparisons that set a co-op route against an
OpenRouter route, the co-op route lists the higher input price, and in 10
the higher output price ([@fig:prices]). OpenRouter's headline is one price among many: of
its 9 routes served by more than one endpoint, the median endpoint lists a
higher input price than the headline on 8 and a lower one on
1.

![List prices per million input tokens (left) and output tokens (right) on logarithmic axes, one row per model and one marker per route; a line spans each model's routes. Enclave routes are diamonds, the dated OpenRouter snapshot is hollow, and an orange tick marks the median across a model's OpenRouter endpoints where it has more than one.](../../../output/figures/fig_prices.png){#fig:prices width=100%}
