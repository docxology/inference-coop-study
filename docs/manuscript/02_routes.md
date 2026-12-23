# Routes and prices {#sec:routes}

The study ran {{SETS}} open-weight models on {{ROUTES}} routes: {{COOP_ROUTES}} on the
co-op and {{OR_ROUTES}} on OpenRouter ([@tbl:routes]). A co-op green route is the
model on GreenPT or Regolo; a co-op TEE route is the model on Tinfoil. An OpenRouter
route is the plain model id, the one a user gets by default, and an OpenRouter TEE route
is its `:tee` variant. For DeepSeek V4.1 Flash, OpenRouter's `:tee` variant exists only
for the dated snapshot `deepseek-v4.1-flash-1017`, so both the plain id and that
snapshot are in the data. Every route's full identifier is listed in @sec:route-ids.

{{TABLE_ROUTES}}

: Upstream provider of each co-op route and OpenRouter model id of each OpenRouter route. A dash means the route does not exist for that model. {#tbl:routes}

Each route's list price, in US dollars per million tokens, is in [@tbl:prices], read on
{{PRICES_READ}}. A co-op price is the price its gateway meters. An OpenRouter price is
the headline on the model's page; because a call is billed at the price of whichever
endpoint serves it, the median price across that model's endpoints is shown too. When
read, OpenRouter listed {{OR_MODELS}} models from {{OR_PROVIDERS}} providers, with
{{OR_TEE_VARIANTS}} `:tee` variants. Its endpoints for these models differ in price and
in numeric precision; the co-op does not publish its upstreams' precision.

OpenRouter calls in this run were made under account settings enforcing zero data
retention (ZDR), so its router selected only among ZDR-eligible endpoints. That
narrowed the marketplace: of the {{OR_ZDR_LISTED_ENDPOINTS}} endpoints listed for these
OpenRouter routes, {{OR_ZDR_ELIGIBLE_ENDPOINTS}} ({{OR_ZDR_ELIGIBLE_PCT}}) were
ZDR-eligible. {{ZDR_ROUTE_MODEL}}'s only listed OpenRouter endpoint did not qualify, so
its OpenRouter route completed no calls, leaving {{OR_PROV_UNAVAILABLE}} OpenRouter
route with no data and its comparison with no ratios.

{{TABLE_PRICES}}

: List prices in US dollars per million tokens. Endpoint medians apply to OpenRouter routes only. {#tbl:prices}

In {{LIST_ABOVE_IN}} of the {{LIST_PAIRS}} comparisons that set a co-op route against an
OpenRouter route, the co-op route lists the higher input price, and in {{LIST_ABOVE_OUT}}
the higher output price ([@fig:prices]). OpenRouter's headline is one price among many: of
its {{OR_MULTI_ROUTES}} routes served by more than one endpoint, the median endpoint lists a
higher input price than the headline on {{OR_MEDIAN_ABOVE_IN}} and a lower one on
{{OR_MEDIAN_BELOW_IN}}.

![List prices per million input tokens (left) and output tokens (right) on logarithmic axes, one row per model and one marker per route; a line spans each model's routes. Enclave routes are diamonds, the dated OpenRouter snapshot is hollow, and an orange tick marks the median across a model's OpenRouter endpoints where it has more than one.](../../output/figures/fig_prices.png){#fig:prices width=100%}
