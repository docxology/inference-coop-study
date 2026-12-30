# Results {#sec:results}

## Which route leads {#sec:leads}

For every comparison and measure, [@tbl:leads] names the route that leads: the one
that was better overall and in every round, with its overall time ratio also beyond
the noise band ([@def:lead]). Across the 10 comparisons of a co-op route with an OpenRouter
route, OpenRouter's route led on cost in 8 and the co-op's in
none. OpenRouter's first token came sooner in 4, the
co-op's in 1, and neither led in 5. On model time
neither led in 6, OpenRouter's in 3 and the co-op's in
1; on mean score neither led in 10. These counts
include Kimi K3.1 Pro, whose ratios rest on 1 of
7 tasks (@sec:thin).
The co-op's route led on model time and on first-token time only for DeepSeek V4.1 Flash, co-op TEE vs OpenRouter TEE. The sections below give the size of each difference.

| [Model]{.header} | [Comparison (B vs A)]{.header} | [Cost]{.header} | [Model time]{.header} | [First token]{.header} | [Score]{.header} |
| :------------- | :----------------------------- | :----------- | :----------- | :----------- | :------ |
| DeepSeek V4.1 Flash | co-op green vs OpenRouter (`deepseek-v4.1-flash`) | OpenRouter | — | OpenRouter | — |
| GLM 5.3 | co-op green vs OpenRouter | OpenRouter | — | OpenRouter | — |
| GLM 5.3 Flash | co-op green vs OpenRouter | — | — | — | — |
| Gemma 4 31B | co-op green vs OpenRouter | OpenRouter | OpenRouter | — | — |
| Qwen3.5 122B | co-op green vs OpenRouter | — | — | — | — |
| Kimi K3.1 Pro | co-op green vs OpenRouter | — | OpenRouter | — | — |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter (`deepseek-v4.1-flash`) | OpenRouter | — | OpenRouter | — |
| GLM 5.3 | co-op TEE vs OpenRouter | OpenRouter | — | — | — |
| gpt-oss-120b | co-op TEE vs OpenRouter | OpenRouter | — | — | — |
| Inkling 2 Small | co-op TEE vs OpenRouter | OpenRouter | OpenRouter | OpenRouter | — |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter TEE | OpenRouter TEE | co-op TEE | co-op TEE | — |
| DeepSeek V4.1 Flash | co-op TEE vs co-op green | co-op green | — | — | — |
| GLM 5.3 | co-op TEE vs co-op green | co-op green | — | — | — |
| DeepSeek V4.1 Flash | OpenRouter TEE vs OpenRouter (`deepseek-v4.1-flash-1017`) | OpenRouter | OpenRouter | OpenRouter | — |
| GLM 5.3 Flash | OpenRouter TEE vs OpenRouter | — | OpenRouter | OpenRouter | — |
| Gemma 4 31B | OpenRouter TEE vs OpenRouter | — | OpenRouter | — | — |

: The route that leads each comparison on each measure ([@def:lead]); a dash means neither does. The ratios of thin comparisons rest on fewer than half the tasks both routes completed (@sec:thin). {#tbl:leads}

## Cost per call {#sec:cost}

Every comparison appears in [@fig:tradeoff], which sets its cost ratio against its time
ratio, and in [@tbl:cost]. Each is an overall ratio ([@eq:overall]) with its round range
([@eq:round]). The co-op route cost more per call
than the OpenRouter route it was set against in 10 of 10
comparisons, and in 8 it cost more in every round. Against
OpenRouter's ordinary route, the co-op's green routes cost
1.12× (GLM 5.3 Flash) to 3.09×
(DeepSeek V4.1 Flash) as much, and its enclave routes 1.63×
(gpt-oss-120b) to 3.40× (DeepSeek V4.1 Flash). Cost
per output token, which divides a call's total cost by the output tokens it wrote,
points the same way in 10 of these 10 comparisons.
Among these comparisons, the only non-thin ratio inside the noise band around parity is GLM 5.3 Flash on the co-op green (1.12×): 5 of its 6 task ratios lie above parity, and leaving out any one task moves the ratio from 1.077× to 1.171×. The 95% bootstrap interval for the cost ratio
lay wholly above parity in 9 of 9 non-thin
co-op-against-OpenRouter comparisons, wholly below in 0, and included
parity in 0. The round-by-round ranges are wide. OpenRouter's price
per token
moves with the endpoint that serves each call (@sec:paid); the co-op's does not.

![Cost per call against model time, route B divided by route A, one panel per comparison group, on logarithmic axes with lines at parity; each panel's corners name how its route B fared against route A. Each marker is a comparison's overall ratios, colored by the provider of route B and drawn as a diamond when B is an enclave route; bars span the ratios taken round by round. The shaded band is the noise band on time. Thin comparisons are hollow.](../../../output/figures/fig_tradeoff.png){#fig:tradeoff width=100%}

| [Model]{.header} | [Comparison (B vs A)]{.header} | [Cost per call]{.header} | [Round range]{.header} | [Per output token]{.header} | [Tasks]{.header} |
| :------------- | :----------------------------- | ----------: | -----------: | -----------: | -------: |
| DeepSeek V4.1 Flash | co-op green vs OpenRouter (`deepseek-v4.1-flash`) | 3.09× | 2.40–4.15 | 3.14× | 7 of 7 |
| GLM 5.3 | co-op green vs OpenRouter | 2.39× | 1.58–3.87 | 2.39× | 5 of 7 |
| GLM 5.3 Flash | co-op green vs OpenRouter | 1.12× | 0.89–1.39 | 1.16× | 6 of 7 |
| Gemma 4 31B | co-op green vs OpenRouter | 2.60× | 2.06–2.83 | 2.32× | 6 of 7 |
| Qwen3.5 122B | co-op green vs OpenRouter | — | — | — | 0 of 0 |
| Kimi K3.1 Pro | co-op green vs OpenRouter | 1.29× | 0.62–2.45 | 1.19× | 1 of 7 |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter (`deepseek-v4.1-flash`) | 3.40× | 2.72–4.53 | 3.75× | 7 of 7 |
| GLM 5.3 | co-op TEE vs OpenRouter | 2.99× | 1.84–4.48 | 3.24× | 5 of 7 |
| gpt-oss-120b | co-op TEE vs OpenRouter | 1.63× | 1.28–2.07 | 1.73× | 7 of 7 |
| Inkling 2 Small | co-op TEE vs OpenRouter | 1.83× | 1.46–3.62 | 1.52× | 7 of 7 |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter TEE | 1.36× | 1.14–1.86 | 1.53× | 7 of 7 |
| DeepSeek V4.1 Flash | co-op TEE vs co-op green | 1.10× | 1.01–1.27 | 1.19× | 7 of 7 |
| GLM 5.3 | co-op TEE vs co-op green | 1.29× | 1.10–1.67 | 1.51× | 3 of 7 |
| DeepSeek V4.1 Flash | OpenRouter TEE vs OpenRouter (`deepseek-v4.1-flash-1017`) | 2.85× | 2.16–3.70 | 2.81× | 7 of 7 |
| GLM 5.3 Flash | OpenRouter TEE vs OpenRouter | 1.04× | 0.79–1.37 | 1.11× | 6 of 7 |
| Gemma 4 31B | OpenRouter TEE vs OpenRouter | 0.85× | 0.73–1.02 | 0.83× | 7 of 7 |

: Cost per call of route B against route A: overall ratio, its round-by-round range, cost per output token, and the tasks that enter the ratios. {#tbl:cost}

The pattern holds task by task ([@fig:task-cost]). Of the 57 task ratios
([@eq:task-ratio]) that enter a co-op-against-OpenRouter comparison that is not thin,
55 are above parity. Every value is listed in @sec:task-cost.

![Cost per call of route B against route A for every comparison and task, colored on a logarithmic scale from blue (B cheaper) through gray (parity) to red (B dearer), with the ratio printed in each cell. Hatched cells in parentheses are tasks left out of the comparison's ratios because only one route reasoned.](../../../output/figures/fig_task_cost.png){#fig:task-cost width=100%}

Inside the co-op, choosing the Tinfoil enclave route over the green route cost
1.10× to 1.10× as much per call. Inside
OpenRouter, the `:tee` route cost 0.85× (Gemma 4 31B)
to 2.85× (DeepSeek V4.1 Flash) as much as the ordinary one.
The high end sets DeepSeek V4.1 Flash's enclave route against the dated snapshot
`deepseek-v4.1-flash-1017`, whose calls paid 1.37× of its listed price, so it
measures how cheap that snapshot's endpoints were as much as what the enclave costs.

## Time {#sec:time}

Against OpenRouter's ordinary route, the co-op's green routes took 0.88×
(DeepSeek V4.1 Flash) to 2.40× (Gemma 4 31B) of
the model time, and its enclave routes 0.90× (DeepSeek V4.1 Flash)
to 2.05× (Inkling 2 Small) ([@tbl:time]). Of these 9 ratios, 3 fall inside the
noise band ([@def:noise]), within 1.2× of parity either way. A lead asks more,
an overall ratio beyond the band and every round's ratio on the same side of parity,
and counts thin comparisons too: on model time neither service led in 6 of the
10 ([@tbl:leads]). The 95% bootstrap interval for model time
excluded parity in 8 of 9 non-thin
co-op-against-OpenRouter comparisons, included parity in 1, and lay
wholly outside the 1.2× noise band in 3. Against
OpenRouter's
ordinary route, the first token came later on the co-op's routes: 1.41× to 1.60× as long on green routes
and 1.48× to 1.85× on enclave routes.

The enclave routes differ most in time. OpenRouter's `:tee` routes took
2.06× (GLM 5.3 Flash) to 3.51×
(DeepSeek V4.1 Flash) of the model time of its ordinary routes. For DeepSeek V4.1 Flash,
 the co-op's enclave route took 0.24× of the model time of
OpenRouter's enclave route, for 1.36× of the cost. Inside the co-op,
the enclave route took 1.02× to 1.02× of the
green route's model time.

| [Model]{.header} | [Comparison (B vs A)]{.header} | [Model time]{.header} | [Round range]{.header} | [First token]{.header} | [Round range]{.header} | [Wall time]{.header} |
| :------------- | :----------------------------- | --------: | ------------: | ---------: | -----------: | --------: |
| DeepSeek V4.1 Flash | co-op green vs OpenRouter (`deepseek-v4.1-flash`) | 0.88× | 0.65–1.27 | 1.47× | 1.16–2.13 | 0.93× |
| GLM 5.3 | co-op green vs OpenRouter | 1.22× | 0.82–1.89 | 1.60× | 1.14–2.37 | 1.10× |
| GLM 5.3 Flash | co-op green vs OpenRouter | 1.22× | 0.93–1.67 | 1.41× | 0.91–1.88 | 1.11× |
| Gemma 4 31B | co-op green vs OpenRouter | 2.40× | 1.25–2.98 | 1.43× | 0.62–2.24 | 2.11× |
| Qwen3.5 122B | co-op green vs OpenRouter | — | — | — | — | — |
| Kimi K3.1 Pro | co-op green vs OpenRouter | 3.25× | 1.14–13.64 | 1.62× | 0.97–4.70 | 2.82× |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter (`deepseek-v4.1-flash`) | 0.90× | 0.72–1.27 | 1.62× | 1.14–2.09 | 0.95× |
| GLM 5.3 | co-op TEE vs OpenRouter | 0.91× | 0.78–1.51 | 1.48× | 0.71–2.29 | 0.90× |
| gpt-oss-120b | co-op TEE vs OpenRouter | 1.35× | 0.91–1.70 | 1.63× | 0.98–1.98 | 1.25× |
| Inkling 2 Small | co-op TEE vs OpenRouter | 2.05× | 1.10–5.11 | 1.85× | 1.28–2.25 | 2.01× |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter TEE | 0.24× | 0.14–0.42 | 0.43× | 0.19–0.69 | 0.29× |
| DeepSeek V4.1 Flash | co-op TEE vs co-op green | 1.02× | 0.72–1.32 | 1.10× | 0.73–1.33 | 1.02× |
| GLM 5.3 | co-op TEE vs co-op green | 0.81× | 0.49–1.15 | 1.00× | 0.63–1.55 | 0.85× |
| DeepSeek V4.1 Flash | OpenRouter TEE vs OpenRouter (`deepseek-v4.1-flash-1017`) | 3.51× | 2.53–5.91 | 3.74× | 1.96–8.63 | 2.86× |
| GLM 5.3 Flash | OpenRouter TEE vs OpenRouter | 2.06× | 1.36–2.63 | 2.15× | 1.25–2.85 | 1.88× |
| Gemma 4 31B | OpenRouter TEE vs OpenRouter | 2.64× | 1.63–3.49 | 1.15× | 0.60–1.33 | 2.31× |

: Model time and first-token time of route B against route A, each with its round-by-round range, and wall time. {#tbl:time}

## Scores {#sec:scores}

Mean scores barely moved between routes ([@tbl:scores]). Across the task-level means of
the 9 non-thin comparisons of a co-op route with an OpenRouter
route, 36 of 63 task pairs tie exactly, and the
largest difference on any task is 0.23. The 95%
bootstrap interval for the mean score difference included zero in 8 of
9 non-thin comparisons, was wholly above zero in 0, and
wholly below in 1. Across each group, the mean
difference, B minus A, was -0.02 for co-op green against OpenRouter,
-0.01 for co-op TEE against OpenRouter, +0.01 for
the two enclave routes, +0.01 inside the co-op and
-0.01 inside OpenRouter. The one large gap is
Kimi K3.1 Pro (−0.26), a thin comparison (@sec:thin).
Round to round the differences swing both ways, so a score lead ([@def:lead]) held in
none of the 16 comparisons: none.

| [Model]{.header} | [Comparison (B vs A)]{.header} | [Score A]{.header} | [Score B]{.header} | [Difference]{.header} | [Round range]{.header} |
| :------------- | :----------------------------- | -------: | -------: | ------------: | ---------------: |
| DeepSeek V4.1 Flash | co-op green vs OpenRouter (`deepseek-v4.1-flash`) | 0.95 | 0.95 | 0.00 | −0.07 to +0.07 |
| GLM 5.3 | co-op green vs OpenRouter | 0.96 | 0.91 | −0.05 | −0.21 to +0.12 |
| GLM 5.3 Flash | co-op green vs OpenRouter | 0.97 | 0.98 | 0.00 | −0.06 to +0.15 |
| Gemma 4 31B | co-op green vs OpenRouter | 0.98 | 0.96 | −0.02 | −0.09 to +0.09 |
| Qwen3.5 122B | co-op green vs OpenRouter | — | — | — | — |
| Kimi K3.1 Pro | co-op green vs OpenRouter | 0.98 | 0.72 | −0.26 | −0.56 to +0.01 |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter (`deepseek-v4.1-flash`) | 0.95 | 0.96 | +0.01 | −0.12 to +0.16 |
| GLM 5.3 | co-op TEE vs OpenRouter | 0.96 | 0.98 | +0.01 | −0.14 to +0.12 |
| gpt-oss-120b | co-op TEE vs OpenRouter | 0.93 | 0.88 | −0.05 | −0.14 to +0.09 |
| Inkling 2 Small | co-op TEE vs OpenRouter | 0.98 | 0.98 | +0.01 | −0.07 to +0.14 |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter TEE | 0.95 | 0.96 | +0.01 | −0.14 to +0.14 |
| DeepSeek V4.1 Flash | co-op TEE vs co-op green | 0.95 | 0.96 | +0.01 | −0.12 to +0.14 |
| GLM 5.3 | co-op TEE vs co-op green | 0.91 | 0.98 | +0.06 | −0.13 to +0.21 |
| DeepSeek V4.1 Flash | OpenRouter TEE vs OpenRouter (`deepseek-v4.1-flash-1017`) | 0.95 | 0.95 | 0.00 | −0.14 to +0.17 |
| GLM 5.3 Flash | OpenRouter TEE vs OpenRouter | 0.97 | 0.97 | −0.01 | −0.15 to +0.17 |
| Gemma 4 31B | OpenRouter TEE vs OpenRouter | 0.98 | 0.97 | −0.01 | −0.08 to +0.09 |

: Mean task score of route A and route B over every task both completed, B's less A's ([@eq:score]), and the range of that difference across rounds. {#tbl:scores}

## Uncertainty {#sec:intervals}

For every comparison, [@fig:intervals] shows its cost and model-time ratio with its round
range and its 95% bootstrap interval over rounds. The interval is narrowest
where routes stayed close to their own typical ratio from round to round and widest where
provider or endpoint choice moved the bill between rounds; it resamples rounds, not
tasks, so it should be read with the cross-task ranges and the limits in @sec:limits.

![Cost per call and model time for every comparison, route B divided by route A, on logarithmic axes with lines at parity. Each row shows the overall ratio as a marker colored by route B's side, a dark line for the 95% bootstrap interval over rounds, and a tall gray bar for the round range; the model-time panel shades the noise band.](../../../output/figures/fig_intervals.png){#fig:intervals width=100%}

| [Model]{.header} | [Comparison (B vs A)]{.header} | [Cost per call (95% CI)]{.header} | [Model time (95% CI)]{.header} | [Score B − A (95% CI)]{.header} |
| :------------- | :----------------------------- | -------------------: | -------------------: | -----------------------: |
| DeepSeek V4.1 Flash | co-op green vs OpenRouter (`deepseek-v4.1-flash`) | 3.09× (2.70–3.62×) | 0.88× (0.80–0.96×) | 0.00 (−0.03 to +0.03) |
| GLM 5.3 | co-op green vs OpenRouter | 2.39× (1.97–2.71×) | 1.22× (1.04–1.45×) | −0.05 (−0.10 to 0.00) |
| GLM 5.3 Flash | co-op green vs OpenRouter | 1.12× (1.02–1.22×) | 1.22× (1.03–1.38×) | 0.00 (−0.03 to +0.04) |
| Gemma 4 31B | co-op green vs OpenRouter | 2.60× (2.28–2.70×) | 2.40× (2.05–2.72×) | −0.02 (−0.05 to +0.01) |
| Kimi K3.1 Pro | co-op green vs OpenRouter | 1.29× (1.20–1.61×) | 3.25× (2.18–4.69×) | −0.26 (−0.35 to −0.18) |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter (`deepseek-v4.1-flash`) | 3.40× (3.05–3.89×) | 0.90× (0.82–0.96×) | +0.01 (−0.03 to +0.05) |
| GLM 5.3 | co-op TEE vs OpenRouter | 2.99× (2.72–3.51×) | 0.91× (0.82–1.10×) | +0.01 (−0.02 to +0.05) |
| gpt-oss-120b | co-op TEE vs OpenRouter | 1.63× (1.49–1.96×) | 1.35× (1.15–1.53×) | −0.05 (−0.09 to −0.01) |
| Inkling 2 Small | co-op TEE vs OpenRouter | 1.83× (1.54–2.55×) | 2.05× (1.51–2.59×) | +0.01 (−0.03 to +0.04) |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter TEE | 1.36× (1.27–1.46×) | 0.24× (0.20–0.27×) | +0.01 (−0.04 to +0.05) |
| DeepSeek V4.1 Flash | co-op TEE vs co-op green | 1.10× (1.06–1.17×) | 1.02× (0.93–1.10×) | +0.01 (−0.03 to +0.05) |
| GLM 5.3 | co-op TEE vs co-op green | 1.29× (1.20–1.37×) | 0.81× (0.67–0.94×) | +0.06 (+0.01 to +0.11) |
| DeepSeek V4.1 Flash | OpenRouter TEE vs OpenRouter (`deepseek-v4.1-flash-1017`) | 2.85× (2.57–3.08×) | 3.51× (3.09–4.07×) | 0.00 (−0.04 to +0.04) |
| GLM 5.3 Flash | OpenRouter TEE vs OpenRouter | 1.04× (0.90–1.14×) | 2.06× (1.60–2.38×) | −0.01 (−0.05 to +0.04) |
| Gemma 4 31B | OpenRouter TEE vs OpenRouter | 0.85× (0.80–0.89×) | 2.64× (2.30–3.00×) | −0.01 (−0.03 to +0.02) |

: Overall ratio and score difference of route B against route A with 95% bootstrap interval over rounds in parentheses; comparisons without data are omitted. {#tbl:intervals}

## Thin comparisons {#sec:thin}

2 comparisons are thin ([@def:reasoning]): only
1 of 7 tasks enter the ratios for
Kimi K3.1 Pro on the co-op's green route against OpenRouter, and only
3 of 7 for GLM 5.3 on
the co-op's TEE route against its green route. On the tasks left out, one route returned
reasoning and the other did not, so the two routes did different work.

For Kimi K3.1 Pro, with reasoning turned off, OpenRouter's route returned reasoning on
78 of
78 calls and the co-op's green route on
0 of
78; with reasoning on, the two returned reasoning on
13 of 13
and 13 of
13 calls. For GLM 5.3, with reasoning
turned off, the co-op's TEE route returned reasoning on
34 of 78 calls
and its green route on 47 of
78; with reasoning on, the two returned reasoning on
10 of 13 and
5 of 13 calls.
The scores still cover every task both routes completed:
0.98 on OpenRouter against 0.72 on the co-op's green
route for Kimi K3.1 Pro, and 0.91 on the co-op's green route
against 0.98 on its TEE route for GLM 5.3.

## What calls paid against the list price {#sec:paid}

Each call's payment is set against what its tokens would cost at the route's listed
price ([@eq:paid]) in [@fig:paid-vs-list] and [@tbl:paid]. Calls that read cached input are left out, since a cache discount would lower the ratio.

![What each call paid divided by its tokens at the route's listed price, one row per route grouped by model, on a logarithmic axis with a line at parity. Dots are medians; bars span every call compared. Enclave routes are diamonds, and dated OpenRouter snapshots are hollow.](../../../output/figures/fig_paid_vs_list.png){#fig:paid-vs-list width=96%}

The co-op billed its listed price: the median call paid the list price on
10 of 10 co-op routes, and each of the
732 co-op calls compared paid it, none above and none below.

OpenRouter's headline price is not what a call pays. Per route, the median call paid
from 0.69× (GLM 5.3 Flash, OpenRouter) to 1.96× (GLM 5.3, OpenRouter)
of the listed price. The two DeepSeek ids show the spread: the plain id lists a higher
price than the dated snapshot ([@tbl:prices]), yet its calls paid
0.83× of list, while the snapshot's calls paid
1.37×. Of the 9 OpenRouter
routes served by more than one endpoint, the median endpoint's list price ranges from
0.70× to 13.57× of the headline for input and
from 0.69× to 2.22× for output; on
6 of those routes the median call paid a smaller multiple of the
headline than the median endpoint charged for both input and output tokens. The
3 OpenRouter routes with one endpoint are the `:tee`
routes for DeepSeek V4.1 Flash and GLM 5.3 Flash together with
Qwen3.5 122B; the 2 single-endpoint
`:tee` routes paid the listed price on every call compared, while the `:tee` route for
Gemma 4 31B lists 3 endpoints, and
Qwen3.5 122B completed no calls under ZDR (@sec:routes). OpenRouter's generation
record names the provider that served each call and the endpoint listing gives each
endpoint's price; @sec:providers uses the provider and endpoint snapshot recorded in
this run to separate which endpoint served a call from what that endpoint charged.

| [Model]{.header} | [Route]{.header} | [Paid ÷ list, median]{.header} | [Range]{.header} | [Below list]{.header} | [Above list]{.header} |
| :------------- | :----------------------------- | -------------: | ------------: | --------: | --------: |
| DeepSeek V4.1 Flash | co-op green | 1.00× | 1.00–1.00 | 0 | 0 |
| DeepSeek V4.1 Flash | co-op TEE | 1.00× | 1.00–1.00 | 0 | 0 |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash`) | 0.83× | 0.27–2.11 | 42 | 15 |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash-1017`) | 1.37× | 0.64–2.78 | 18 | 44 |
| DeepSeek V4.1 Flash | OpenRouter TEE | 1.00× | 1.00–1.00 | 0 | 0 |
| GLM 5.3 | co-op green | 1.00× | 1.00–1.00 | 0 | 0 |
| GLM 5.3 | co-op TEE | 1.00× | 1.00–1.00 | 0 | 0 |
| GLM 5.3 | OpenRouter | 1.96× | 0.85–10.03 | 1 | 53 |
| GLM 5.3 Flash | co-op green | 1.00× | 1.00–1.00 | 0 | 0 |
| GLM 5.3 Flash | OpenRouter | 0.69× | 0.31–1.29 | 65 | 7 |
| GLM 5.3 Flash | OpenRouter TEE | 1.00× | 1.00–1.00 | 0 | 0 |
| Gemma 4 31B | co-op green | 1.00× | 1.00–1.00 | 0 | 0 |
| Gemma 4 31B | OpenRouter | 0.77× | 0.51–1.33 | 68 | 10 |
| Gemma 4 31B | OpenRouter TEE | 1.00× | 1.00–3.55 | 0 | 6 |
| Qwen3.5 122B | co-op green | 1.00× | 1.00–1.00 | 0 | 0 |
| Kimi K3.1 Pro | co-op green | 1.00× | 1.00–1.00 | 0 | 0 |
| Kimi K3.1 Pro | OpenRouter | 1.15× | 0.57–4.24 | 15 | 42 |
| gpt-oss-120b | co-op TEE | 1.00× | 1.00–1.00 | 0 | 0 |
| gpt-oss-120b | OpenRouter | 1.00× | 1.00–1.67 | 0 | 1 |
| Inkling 2 Small | co-op TEE | 1.00× | 1.00–1.00 | 0 | 0 |
| Inkling 2 Small | OpenRouter | 1.00× | 0.50–2.89 | 20 | 21 |

: Paid divided by list price per call, without cached calls or the held call: median, range, and how many calls paid below or above list. {#tbl:paid}

## Serving providers and endpoint prices {#sec:providers}

The study recorded the provider that served each OpenRouter turn (@sec:attribution).
Across 998 successful OpenRouter calls, 998 carried a
provider (0 did not) and were served by 46
providers over 1,577 assistant turns; 4 calls changed
provider between turns, and omp recorded 0 model or provider
fallback events. Individual routes used from 1 to
21 providers ([@fig:providers]); the widest was
DeepSeek V4.1 Flash on the OpenRouter (`deepseek-v4.1-flash-1017`) route with
21 providers (ModelRun 12.5%; Venice 9.7%; Reka 8.3%; Doubleword 7.6%; +17 more). Across all attributed turns,
Near AI served the largest share, 16.9%. Turn counts
by matched endpoint quantization were: unknown 521; fp4 385; fp8 250; bf16 238; nvfp4 106; mxfp4 72; fp16 5.

![Share of each OpenRouter route's attributed assistant turns served by each provider. One stacked horizontal bar per route, grouped by model; provider segments are colored and labeled with name and share where wide enough, smaller providers share a gray segment, and a legend names the largest providers.](../../../output/figures/fig_providers.png){#fig:providers width=100%}

| [Model]{.header} | [Route]{.header} | [Turns]{.header} | [Providers]{.header} | [Main providers]{.header} | [Quantizations]{.header} |
| :------------- | :----------------------------- | -------: | -----------: | :--------------- | :-------------- |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash`) | 143 | 12 | Relace 28.7%; Wafer 16.8%; CoreWeave 16.1%; +9 more | unknown 75; fp8 44; mxfp4 24 |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash-1017`) | 144 | 21 | ModelRun 12.5%; Venice 9.7%; Reka 8.3%; +18 more | fp8 61; unknown 58; fp4 22; mxfp4 3 |
| DeepSeek V4.1 Flash | OpenRouter TEE | 131 | 1 | Near AI 100.0% | unknown 131 |
| GLM 5.3 | OpenRouter | 131 | 16 | Decart 20.6%; Wafer 14.5%; InferenceNet 10.7%; +13 more | fp4 83; unknown 26; nvfp4 22 |
| GLM 5.3 Flash | OpenRouter | 126 | 19 | Perplexity 17.5%; Wafer 10.3%; Doubleword 9.5%; +16 more | unknown 65; fp4 29; nvfp4 27; fp8 5 |
| GLM 5.3 Flash | OpenRouter TEE | 135 | 1 | Near AI 100.0% | fp8 135 |
| Gemma 4 31B | OpenRouter | 164 | 12 | KT 20.1%; Inferact vLLM 14.6%; ModelRun 13.4%; +9 more | fp4 57; nvfp4 57; unknown 48; fp8 2 |
| Gemma 4 31B | OpenRouter TEE | 171 | 2 | Cohere 96.5%; Tinfoil 3.5% | bf16 165; unknown 6 |
| Kimi K3.1 Pro | OpenRouter | 125 | 21 | Wafer 13.6%; Fireworks 12.8%; DigitalOcean 10.4%; +18 more | unknown 51; mxfp4 45; fp4 25; fp8 3; bf16 1 |
| gpt-oss-120b | OpenRouter | 146 | 6 | Crusoe 49.3%; BaseTen 21.9%; Google 17.8%; +3 more | bf16 72; fp4 47; unknown 27 |
| Inkling 2 Small | OpenRouter | 161 | 4 | PrimeIntellect 75.8%; Together 13.7%; Reka 7.5%; +1 more | fp4 122; unknown 34; fp16 5 |

: OpenRouter turns and distinct serving providers per route, the main providers by turn share, and matched endpoint quantizations. {#tbl:provider-mix}

What a call paid against the headline is mostly a statement about which endpoint
OpenRouter picked. For non-cached turns, the median call paid 1.00×
of the route headline (range 0.00×–10.03×), while the listed endpoint
prices for the same tokens ranged from 0.21× to
18.10× of the headline (median 1.00×).
Against the serving provider's listed endpoint price for those same tokens, the median
call paid 1.000× (range 1.000×–1.001×), and the
billed cost matched a listed endpoint price on 909 of
919 non-cached turns (98.9%). Thus the route-level
price variation comes from endpoint selection; within an endpoint, the bill tracks that
endpoint's listed price.

![What OpenRouter calls paid against the route headline price and against the serving endpoint's list price. Left: per route, a gray bar spans the cheapest to dearest listed endpoint multiple of the headline for the call's tokens, an orange tick marks the median listed endpoint multiple, and a route-styled marker marks the median call paid as a multiple of the headline, on a logarithmic axis at parity. Right: a bar spans the range and a marker the median of paid divided by the serving provider's listed endpoint price for the same tokens, on an axis centered at parity.](../../../output/figures/fig_endpoint_prices.png){#fig:endpoint-prices width=100%}

| [Model]{.header} | [Route]{.header} | [Paid ÷ headline]{.header} | [Endpoint list × headline]{.header} | [Paid ÷ endpoint list]{.header} | [Matched list price]{.header} |
| :------------- | :----------------------------- | -----------: | ---------------: | -------------: | --------------------: |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash`) | 0.88× | 0.73×–1.00× | 1.000× | 88 of 88 (100.0%) |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash-1017`) | 1.36× | 1.28×–1.41× | 1.000× | 83 of 83 (100.0%) |
| DeepSeek V4.1 Flash | OpenRouter TEE | 1.00× | 1.00×–1.00× | 1.000× | 97 of 98 (99.0%) |
| GLM 5.3 | OpenRouter | 2.02× | 2.02×–2.12× | 1.000× | 68 of 68 (100.0%) |
| GLM 5.3 Flash | OpenRouter | 0.75× | 0.75×–0.80× | 1.000× | 103 of 104 (99.0%) |
| GLM 5.3 Flash | OpenRouter TEE | 1.00× | 1.00×–1.00× | 1.000× | 99 of 99 (100.0%) |
| Gemma 4 31B | OpenRouter | 0.76× | 0.76×–0.76× | 1.000× | 102 of 102 (100.0%) |
| Gemma 4 31B | OpenRouter TEE | 1.00× | 1.00×–1.00× | 1.000× | 104 of 104 (100.0%) |
| Kimi K3.1 Pro | OpenRouter | 1.19× | 1.17×–1.50× | 1.000× | 65 of 73 (89.0%) |
| gpt-oss-120b | OpenRouter | 1.00× | 1.00×–1.00× | 1.000× | 16 of 16 (100.0%) |
| Inkling 2 Small | OpenRouter | 1.00× | 0.50×–2.00× | 1.000× | 84 of 84 (100.0%) |

: Per OpenRouter route: median paid against the headline, listed endpoint multiples of the headline, median paid against the serving endpoint's list price, and how many non-cached turns matched a listed endpoint price. {#tbl:provider-prices}

## Baskets per allowance {#sec:baskets}

A basket is one call of each of the 7 tasks on one route ([@eq:basket]): the sum
of the median costs and median model times, and the mean score. The counts in [@fig:baskets] and
[@tbl:baskets] are how many baskets \$15 buys: on the co-op, at its metered price, the
size of a member's monthly allowance; on OpenRouter, the \$14.20 of
credit that \$15 buys by card after the fee ([@eq:credit]). A route appears
only if it completed every task; 21 of the 22 routes did.

![Baskets per allowance on a logarithmic axis, one row per model and one marker per route; a line spans each model's routes, and further right buys more. Enclave routes are diamonds, and the dated OpenRouter snapshot is hollow.](../../../output/figures/fig_baskets.png){#fig:baskets width=96%}

For DeepSeek V4.1 Flash, the allowance buys
1,109 baskets on the co-op's green route
and 943 on its enclave route, against
3,249 on OpenRouter's
plain id, 3,833
on its dated snapshot and 1,287 on
its enclave route. For GLM 5.3 Flash the routes come closest:
4,088 on the co-op against
4,166 on OpenRouter.

| [Model]{.header} | [Route]{.header} | [Basket cost]{.header} | [Model time (s)]{.header} | [Mean score]{.header} | [Baskets per allowance]{.header} |
| :------------- | :----------------------------- | ---------: | ----------: | --------: | --------------: |
| DeepSeek V4.1 Flash | co-op green | \$0.0135 | 23 | 0.95 | 1,109 |
| DeepSeek V4.1 Flash | co-op TEE | \$0.0159 | 24 | 0.96 | 943 |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash`) | \$0.0044 | 30 | 0.95 | 3,249 |
| DeepSeek V4.1 Flash | OpenRouter (`deepseek-v4.1-flash-1017`) | \$0.0037 | 32 | 0.95 | 3,833 |
| DeepSeek V4.1 Flash | OpenRouter TEE | \$0.0110 | 111 | 0.95 | 1,287 |
| GLM 5.3 | co-op green | \$0.0396 | 49 | 0.91 | 379 |
| GLM 5.3 | co-op TEE | \$0.0518 | 38 | 0.98 | 290 |
| GLM 5.3 | OpenRouter | \$0.0168 | 43 | 0.96 | 845 |
| GLM 5.3 Flash | co-op green | \$0.0037 | 38 | 0.98 | 4,088 |
| GLM 5.3 Flash | OpenRouter | \$0.0034 | 32 | 0.97 | 4,166 |
| GLM 5.3 Flash | OpenRouter TEE | \$0.0034 | 65 | 0.97 | 4,184 |
| Gemma 4 31B | co-op green | \$0.0132 | 73 | 0.96 | 1,136 |
| Gemma 4 31B | OpenRouter | \$0.0046 | 32 | 0.98 | 3,095 |
| Gemma 4 31B | OpenRouter TEE | \$0.0039 | 90 | 0.97 | 3,665 |
| Qwen3.5 122B | co-op green | \$0.0299 | 41 | 0.91 | 502 |
| Kimi K3.1 Pro | co-op green | \$0.0902 | 98 | 0.72 | 166 |
| Kimi K3.1 Pro | OpenRouter | \$0.0893 | 55 | 0.98 | 159 |
| gpt-oss-120b | co-op TEE | \$0.0059 | 42 | 0.88 | 2,539 |
| gpt-oss-120b | OpenRouter | \$0.0037 | 31 | 0.93 | 3,840 |
| Inkling 2 Small | co-op TEE | \$0.0163 | 54 | 0.98 | 921 |
| Inkling 2 Small | OpenRouter | \$0.0093 | 25 | 0.98 | 1,533 |

: One basket per route: summed median cost and model time, mean score, and how many baskets the allowance buys. {#tbl:baskets}

## The co-op's meter {#sec:meter}

The co-op's key reports its cumulative spend. In each segment of the run, its rise
matched the costs the harness recorded for co-op calls ([@eq:meter]) to within
2.2% ([@tbl:meter]); over the 3 segments together it rose
\$3.5401 against \$3.5610 recorded (0.9941×). Between
segments, when the study made no calls, the meter rose a further \$0.9650:
late metering of a segment's last calls, or other use of the key, which this check
cannot tell apart.

| [Segment]{.header} | [Window (UTC)]{.header} | [Meter rise]{.header} | [Recorded]{.header} | [Meter ÷ recorded]{.header} |
| :-------- | -------------: | ---------: | ----------: | -----------: |
| 1 | 23:57–01:42 | \$1.1877 | \$1.1835 | 1.0036× |
| 2 | 02:10–03:52 | \$1.1486 | \$1.1742 | 0.9782× |
| 3 | 04:39–06:19 | \$1.2038 | \$1.2034 | 1.0004× |

: The co-op key's metered spend against the recorded cost of co-op calls, per segment of the run. {#tbl:meter}

## Across the run's segments {#sec:windows}

Each comparison's model-time ratio is repeated inside each segment in [@tbl:windows]. In
13 of 16 comparisons the ratio stayed on the same side
of parity in every segment.

| [Model]{.header} | [Comparison (B vs A)]{.header} | [23:57 UTC]{.header} | [02:10 UTC]{.header} | [04:39 UTC]{.header} |
| :------------------- | :---------------------------------- | --------: | --------: | --------: |
| DeepSeek V4.1 Flash | co-op green vs OpenRouter (`deepseek-v4.1-flash`) | 0.87× | 0.92× | 0.76× |
| GLM 5.3 | co-op green vs OpenRouter | 1.43× | 1.20× | 1.04× |
| GLM 5.3 Flash | co-op green vs OpenRouter | 1.11× | 1.29× | 1.05× |
| Gemma 4 31B | co-op green vs OpenRouter | 2.26× | 2.81× | 2.14× |
| Qwen3.5 122B | co-op green vs OpenRouter | — | — | — |
| Kimi K3.1 Pro | co-op green vs OpenRouter | 8.54× | 2.00× | 2.19× |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter (`deepseek-v4.1-flash`) | 0.85× | 0.91× | 0.85× |
| GLM 5.3 | co-op TEE vs OpenRouter | 1.04× | 0.95× | 0.91× |
| gpt-oss-120b | co-op TEE vs OpenRouter | 1.45× | 1.38× | 1.12× |
| Inkling 2 Small | co-op TEE vs OpenRouter | 1.89× | 2.14× | 2.11× |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter TEE | 0.18× | 0.27× | 0.27× |
| DeepSeek V4.1 Flash | co-op TEE vs co-op green | 0.98× | 0.99× | 1.13× |
| GLM 5.3 | co-op TEE vs co-op green | 0.73× | 0.81× | 0.94× |
| DeepSeek V4.1 Flash | OpenRouter TEE vs OpenRouter (`deepseek-v4.1-flash-1017`) | 4.67× | 2.94× | 3.13× |
| GLM 5.3 Flash | OpenRouter TEE vs OpenRouter | 1.94× | 2.37× | 1.94× |
| Gemma 4 31B | OpenRouter TEE vs OpenRouter | 2.50× | 2.95× | 2.31× |

: Model time of route B against route A inside each segment of the run, labeled by its start (UTC). {#tbl:windows}

## Failures {#sec:failures}

24 calls failed: Qwen3.5 122B on the OpenRouter route (7 tasks, model not found, 20 calls); DeepSeek V4.1 Flash on the OpenRouter TEE route (2 tasks, TEE verification error, 3 calls); Gemma 4 31B on the co-op green route (1 task, timeout, 1 call). A failed call with no recorded cost
counted against the spending caps at its harness cap.
