# Results {#sec:results}

## Which route leads {#sec:leads}

For every comparison and measure, [@tbl:leads] names the route that leads: the one
that was better overall and in every round, with its overall time ratio also beyond
the noise band ([@def:lead]). Across the {{COOP_VS_OR}} comparisons of a co-op route with an OpenRouter
route, OpenRouter's route led on cost in {{LEAD_COST_OR}} and the co-op's in
{{LEAD_COST_COOP}}. OpenRouter's first token came sooner in {{LEAD_TTFT_OR}}, the
co-op's in {{LEAD_TTFT_COOP}}, and neither led in {{LEAD_TTFT_NEITHER}}. On model time
neither led in {{LEAD_TIME_NEITHER}}, OpenRouter's in {{LEAD_TIME_OR}} and the co-op's in
{{LEAD_TIME_COOP}}; on mean score neither led in {{LEAD_SCORE_NEITHER}}. These counts
include {{THIN_MODEL}}, whose cost and time leads rest on a single task (@sec:thin).
{{LEAD_COOP_TIME_SENTENCE}} The sections below give the size of each difference.

{{TABLE_LEADS}}

: The route that leads each comparison on each measure ([@def:lead]); a dash means neither does. The leads of the thin comparison on cost and time rest on a single task (@sec:thin). {#tbl:leads}

## Cost per call {#sec:cost}

Every comparison appears in [@fig:tradeoff], which sets its cost ratio against its time
ratio, and in [@tbl:cost]. Each is an overall ratio ([@eq:overall]) with its round range
([@eq:round]). The co-op route cost more per call
than the OpenRouter route it was set against in {{COOP_DEARER}} of {{COOP_VS_OR}}
comparisons, and in {{COOP_DEARER_EVERY_ROUND}} it cost more in every round. Against
OpenRouter's ordinary route, the co-op's green routes cost
{{GREEN_OR_COST_MIN}} ({{GREEN_OR_COST_MIN_MODEL}}) to {{GREEN_OR_COST_MAX}}
({{GREEN_OR_COST_MAX_MODEL}}) as much, and its enclave routes {{TEE_OR_COST_MIN}}
({{TEE_OR_COST_MIN_MODEL}}) to {{TEE_OR_COST_MAX}} ({{TEE_OR_COST_MAX_MODEL}}). Cost
per output token, which divides a call's total cost by the output tokens it wrote,
points the same way in {{PER_OUT_SAME_AGAINST}} of these {{COOP_VS_OR}} comparisons.
Among them, the only non-thin ratio inside the noise band around parity is
{{NEAR_PARITY_MODEL}} on the co-op green route ({{NEAR_PARITY_COST}}):
{{NEAR_PARITY_ABOVE}} of its {{NEAR_PARITY_USED}} task ratios lie above parity, and
leaving out any one task moves the ratio from {{NEAR_PARITY_LOO_MIN}} to
{{NEAR_PARITY_LOO_MAX}}. The round-by-round ranges are wide. OpenRouter's price per token
moves with the endpoint that serves each call (@sec:paid); the co-op's does not.

![Cost per call against model time, route B divided by route A, one panel per comparison group, on logarithmic axes with lines at parity; each panel's corners name how its route B fared against route A. Each marker is a comparison's overall ratios, colored by the provider of route B and drawn as a diamond when B is an enclave route; bars span the ratios taken round by round. The shaded band is the noise band on time. The thin comparison is hollow.](../../output/figures/fig_tradeoff.png){#fig:tradeoff width=100%}

{{TABLE_COST}}

: Cost per call of route B against route A: overall ratio, its round-by-round range, cost per output token, and the tasks that enter the ratios. {#tbl:cost}

The pattern holds task by task ([@fig:task-cost]). Of the {{TASK_CELLS}} task ratios
([@eq:task-ratio]) that enter a co-op-against-OpenRouter comparison that is not thin,
{{TASK_CELLS_DEARER}} are above parity. Every value is listed in @sec:task-cost.

![Cost per call of route B against route A for every comparison and task, colored on a logarithmic scale from blue (B cheaper) through gray (parity) to red (B dearer), with the ratio printed in each cell. Hatched cells in parentheses are tasks left out of the comparison's ratios because only one route reasoned.](../../output/figures/fig_task_cost.png){#fig:task-cost width=100%}

Inside the co-op, choosing the Tinfoil enclave route over the green route cost
{{COOP_TEE_GREEN_COST_MIN}} to {{COOP_TEE_GREEN_COST_MAX}} as much per call. Inside
OpenRouter, the `:tee` route cost {{OR_TEE_STD_COST_MIN}} ({{OR_TEE_STD_COST_MIN_MODEL}})
to {{OR_TEE_STD_COST_MAX}} ({{OR_TEE_STD_COST_MAX_MODEL}}) as much as the ordinary one.
The high end sets DeepSeek V4.1 Flash's enclave route against the dated snapshot
`deepseek-v4.1-flash-1017`, whose calls paid {{OR_PAID_MIN}} of its listed price, so it
measures how cheap that snapshot's endpoints were as much as what the enclave costs.

## Time {#sec:time}

Against OpenRouter's ordinary route, the co-op's green routes took {{GREEN_OR_TIME_MIN}}
({{GREEN_OR_TIME_MIN_MODEL}}) to {{GREEN_OR_TIME_MAX}} ({{GREEN_OR_TIME_MAX_MODEL}}) of
the model time, and its enclave routes {{TEE_OR_TIME_MIN}} ({{TEE_OR_TIME_MIN_MODEL}})
to {{TEE_OR_TIME_MAX}} ({{TEE_OR_TIME_MAX_MODEL}}) ([@tbl:time]). Of these {{TIME_NOISE_N}} ratios, {{TIME_NOISE_IN}} fall inside the
noise band ([@def:noise]), within {{NOISE_RATIO}} of parity either way. A lead asks more,
an overall ratio beyond the band and every round's ratio on the same side of parity,
and counts the thin comparison too: on model time neither service led in {{LEAD_TIME_NEITHER}} of the
{{COOP_VS_OR}} ([@tbl:leads]). Against OpenRouter's
ordinary route, the first token came later on the co-op's routes: {{GREEN_OR_TTFT_MIN}} to {{GREEN_OR_TTFT_MAX}} as long on green routes
and {{TEE_OR_TTFT_MIN}} to {{TEE_OR_TTFT_MAX}} on enclave routes.

The enclave routes differ most in time. OpenRouter's `:tee` routes took
{{OR_TEE_STD_TIME_MIN}} ({{OR_TEE_STD_TIME_MIN_MODEL}}) to {{OR_TEE_STD_TIME_MAX}}
({{OR_TEE_STD_TIME_MAX_MODEL}}) of the model time of its ordinary routes. For DeepSeek V4.1 Flash,
 the co-op's enclave route took {{TEE_ORTEE_TIME_MIN}} of the model time of
OpenRouter's enclave route, for {{TEE_ORTEE_COST_MIN}} of the cost. Inside the co-op,
the enclave route took {{COOP_TEE_GREEN_TIME_MIN}} to {{COOP_TEE_GREEN_TIME_MAX}} of the
green route's model time.

{{TABLE_TIME}}

: Model time and first-token time of route B against route A, each with its round-by-round range, and wall time. {#tbl:time}

## Scores {#sec:scores}

Mean scores barely moved between routes ([@tbl:scores]). Across the task-level means of
the {{SCORE_COMPARISONS}} non-thin comparisons of a co-op route with an OpenRouter
route, {{SCORE_TASK_TIES}} of {{SCORE_TASK_PAIRS}} task pairs tie exactly, and the
largest difference on any task is {{SCORE_MAX_TASK_DIFF}}. Across each group, the mean
difference, B minus A, was {{GREEN_OR_SCORE_DIFF}} for co-op green against OpenRouter,
{{TEE_OR_SCORE_DIFF}} for co-op TEE against OpenRouter, {{TEE_ORTEE_SCORE_DIFF}} for
the two enclave routes, {{COOP_TEE_GREEN_SCORE_DIFF}} inside the co-op and
{{OR_TEE_STD_SCORE_DIFF}} inside OpenRouter. The one large gap is {{THIN_MODEL}}. Round to
round the differences swing both ways, so a score lead ([@def:lead]) held in
{{LEAD_SCORE_ANY}} of the {{COMPARISONS}} comparisons: {{LEAD_SCORE_LIST}}.

{{TABLE_SCORES}}

: Mean task score of route A and route B over every task both completed, B's less A's ([@eq:score]), and the range of that difference across rounds. {#tbl:scores}

## {{THIN_MODEL}} {#sec:thin}

Only {{GREEN_OR_KIMI_K3_1_PRO_TASKS_USED}} of {{GREEN_OR_KIMI_K3_1_PRO_TASKS_TOTAL}}
tasks enter this comparison's ratios ([@def:reasoning]). With reasoning turned off, OpenRouter's route
returned reasoning on {{REASONED_KIMI_K3_1_PRO_OPENROUTER_OFF_REASONED}} of
{{REASONED_KIMI_K3_1_PRO_OPENROUTER_OFF}} calls and the co-op's green route on
{{REASONED_KIMI_K3_1_PRO_CO_OP_GREEN_OFF_REASONED}} of
{{REASONED_KIMI_K3_1_PRO_CO_OP_GREEN_OFF}}, so on those tasks the two routes did
different work. With reasoning on, the two returned reasoning on
{{REASONED_KIMI_K3_1_PRO_OPENROUTER_ON_REASONED}} of {{REASONED_KIMI_K3_1_PRO_OPENROUTER_ON}}
and {{REASONED_KIMI_K3_1_PRO_CO_OP_GREEN_ON_REASONED}} of
{{REASONED_KIMI_K3_1_PRO_CO_OP_GREEN_ON}} calls. The scores still cover
every task: {{GREEN_OR_KIMI_K3_1_PRO_SCORE_A}} on OpenRouter against
{{GREEN_OR_KIMI_K3_1_PRO_SCORE_B}} on the co-op route.

## What calls paid against the list price {#sec:paid}

Each call's payment is set against what its tokens would cost at the route's listed
price ([@eq:paid]) in [@fig:paid-vs-list] and [@tbl:paid]. Calls that read cached input are
left out, since a cache discount would lower the ratio, and so is {{COOP_PAID_HELD}} held
for a private report to the co-op ([@sec:limits]).

![What each call paid divided by its tokens at the route's listed price, one row per route grouped by model, on a logarithmic axis with a line at parity. Dots are medians; bars span every call compared. Enclave routes are diamonds, and dated OpenRouter snapshots are hollow.](../../output/figures/fig_paid_vs_list.png){#fig:paid-vs-list width=96%}

The co-op billed its listed price: the median call paid the list price on
{{COOP_PAID_AT_LIST}} of {{COOP_PAID_ROUTES}} co-op routes, and each of the
{{COOP_PAID_CALLS}} co-op calls compared paid it, none above and none below.

OpenRouter's headline price is not what a call pays. Per route, the median call paid
from {{OR_PAID_MIN}} ({{OR_PAID_MIN_ROUTE}}) to {{OR_PAID_MAX}} ({{OR_PAID_MAX_ROUTE}})
of the listed price. The two DeepSeek ids show the spread: the plain id lists a lower
price than the dated snapshot ([@tbl:prices]), yet its calls paid above that price,
while the snapshot's calls paid below theirs. Of the {{OR_MULTI_ROUTES}} OpenRouter
routes served by more than one endpoint, the median endpoint's list price ranges from
{{OR_MEDIAN_IN_MULT_MIN}} to {{OR_MEDIAN_IN_MULT_MAX}} of the headline for input and
from {{OR_MEDIAN_OUT_MULT_MIN}} to {{OR_MEDIAN_OUT_MULT_MAX}} for output; on
{{OR_PAID_BELOW_MEDIAN}} of those routes the median call paid a smaller multiple of the
headline than the median endpoint charged for both input and output tokens. All
{{OR_SINGLE_ENDPOINT_ROUTES}} OpenRouter routes with one endpoint (the three `:tee`
routes and Qwen3.5 122B) paid the listed price on every call compared. OpenRouter's
generation record names the provider that served each call and the endpoint listing
gives each endpoint's price, but the study harness did not save those records, so the
archived run cannot separate which endpoint served a call from what that endpoint
charged; @sec:attribution and @sec:limits describe the record a later run needs.

{{TABLE_PAID}}

: Paid divided by list price per call, without cached calls or the held call: median, range, and how many calls paid below or above list. {#tbl:paid}

## Baskets per allowance {#sec:baskets}

A basket is one call of each of the {{TASKS}} tasks on one route ([@eq:basket]): the sum
of the median costs and median model times, and the mean score. The counts in [@fig:baskets] and
[@tbl:baskets] are how many baskets {{BASKET_SPEND}} buys: on the co-op, at its metered price, the
size of a member's monthly allowance; on OpenRouter, the {{OR_CREDITS_FOR_ALLOWANCE}} of
credit that {{BASKET_SPEND}} buys by card after the fee ([@eq:credit]). A route appears
only if it completed every task; {{BASKET_ROUTES}} of the {{ROUTES}} routes did.

![Baskets per allowance on a logarithmic axis, one row per model and one marker per route; a line spans each model's routes, and further right buys more. Enclave routes are diamonds, and the dated OpenRouter snapshot is hollow.](../../output/figures/fig_baskets.png){#fig:baskets width=96%}

For DeepSeek V4.1 Flash, the allowance buys
{{BASKET_DEEPSEEK_V4_1_FLASH_CO_OP_GREEN_PER_SPEND}} baskets on the co-op's green route
and {{BASKET_DEEPSEEK_V4_1_FLASH_CO_OP_TEE_PER_SPEND}} on its enclave route, against
{{BASKET_DEEPSEEK_V4_1_FLASH_OPENROUTER_DEEPSEEK_V4_1_FLASH_PER_SPEND}} on OpenRouter's
plain id, {{BASKET_DEEPSEEK_V4_1_FLASH_OPENROUTER_DEEPSEEK_V4_1_FLASH_1017_PER_SPEND}}
on its dated snapshot and {{BASKET_DEEPSEEK_V4_1_FLASH_OPENROUTER_TEE_PER_SPEND}} on
its enclave route. For GLM 5.3 Flash the routes come closest:
{{BASKET_GLM_5_3_FLASH_CO_OP_GREEN_PER_SPEND}} on the co-op against
{{BASKET_GLM_5_3_FLASH_OPENROUTER_PER_SPEND}} on OpenRouter.

{{TABLE_BASKETS}}

: One basket per route: summed median cost and model time, mean score, and how many baskets the allowance buys. {#tbl:baskets}

## The co-op's meter {#sec:meter}

The co-op's key reports its cumulative spend. In each segment of the run, its rise
matched the costs the harness recorded for co-op calls ([@eq:meter]) to within
{{METER_DEVIATION_PCT}} ([@tbl:meter]); over the {{SEGMENTS}} segments together it rose
{{METER_SUM}} against {{METER_RECORDED}} recorded ({{METER_SUM_RATIO}}). Between
segments, when the study made no calls, the meter rose a further {{METER_BETWEEN}}:
late metering of a segment's last calls, or other use of the key, which this check
cannot tell apart.

{{TABLE_METER}}

: The co-op key's metered spend against the recorded cost of co-op calls, per segment of the run. {#tbl:meter}

## Across the run's segments {#sec:windows}

Each comparison's model-time ratio is repeated inside each segment in [@tbl:windows]. In
{{WINDOWS_SAME_SIDE}} of {{COMPARISONS}} comparisons the ratio stayed on the same side
of parity in every segment.

{{TABLE_WINDOWS}}

: Model time of route B against route A inside each segment of the run, labeled by its start (UTC). {#tbl:windows}

## Failures {#sec:failures}

{{CALLS_FAILED}} calls failed: {{FAILURE_LIST}}. A failed call with no recorded cost
counted against the spending caps at its harness cap.
