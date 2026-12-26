# Method {#sec:method}

## Tasks {#sec:tasks}

Each of the 7 tasks stands for a kind of everyday agent work ([@tbl:tasks]).
Their inputs are either public Python standard-library source, read from the running
interpreter (Python 3.14.10), or synthetic data generated from a fixed seed
(20261214): the orders, names and word problems are made up. The long-document summary
reads an excerpt of 39,986 characters from the start of the
`argparse` module; the
read-only exploration task works in a fresh copy of the `json` package.

| [Task]{.header} | [Stands for]{.header} | [Reasoning]{.header} | [Graded by]{.header} | [Cap per call]{.header} |
| :--------------------- | :------------------- | :---------- | :------------------ | ---------: |
| Short answer | a short chat reply, about 300 words | off | 1 if the reply has exactly 12 numbered sentences, else 0 | \$0.05 |
| Long-document summary | reading a long document (about 10K tokens) and summarizing it | off | F1 of the `CLASS:` lines against the public classes in the excerpt (the summary itself is not graded) | \$0.12 |
| Structured extraction | turning messy notes into exact JSON | off | share of the 100 fields (20 orders × 5) that match exactly | \$0.10 |
| Word problems with reasoning | multi-step arithmetic with reasoning on (low effort) | low | share of the six integer answers that are right | \$0.20 |
| Write a function | writing a small, tested Python function | off | share of 18 fixed cases the function passes, run offline in a sandbox | \$0.10 |
| Read-only code exploration | an agent using read, grep and glob over a code package | off | half for the right file, half for the right function | \$0.40 |
| Long-form writing | writing about 1,200 words | off | half for exactly five `## ` sections, half for 900–1,600 words | \$0.15 |

: The tasks, what each stands for, its reasoning setting, how it is graded, and the harness's spending cap per call. {#tbl:tasks}

## Calls {#sec:calls}

Every call is one non-interactive run of the omp agent harness [@omp], version
19.8.0, with its context files, rules, skills, extensions and language
servers turned off. The system prompt is one line carrying a fresh random session id,
meant to keep calls from sharing a cached prefix; @sec:limits reports where providers
served cached input anyway. Only the read-only exploration task gets tools (read, grep
and glob); no call can run a shell or write a file. The harness still adds its own short
scaffolding to each prompt.

Calls ran one at a time from one host; benchmark clients that run many requests at once
can inflate the first-token times they measure [@chandrasekar2026bias]. The run had 13 rounds, and each round
visited every route and task once, in a shuffled order, so the time of day falls evenly
across routes. It ran in 3 segments on 2026-12-22, 23:57–01:42, 02:10–03:52 and 04:39–06:19 UTC,
and each cell (one route on one task) that completed calls has 11 to 13
successful calls; the unavailable Qwen3.5 122B OpenRouter route has none
(@sec:attribution).
Spending caps of \$8 on the co-op, \$6 on OpenRouter and \$3
per route stopped calls before they could pass a cap; a billing refusal from either
provider would have stopped both, so the two sides kept the same rounds. Calls skipped
because a cap or a segment's deadline was reached: 8.

## Measures {#sec:measures}

Cost is what the provider billed for the call, as the harness recorded it: OpenRouter's
own charge, and the co-op's metered price, checked against the spend the co-op's key
reports (@sec:meter). Model time is the time the provider spent answering, summed over
the turns of a call; it is the headline time measure. First-token time is the harness's
clock on the first turn. Wall time covers the whole run and adds the harness's own
start-up, which on the co-op side includes decrypting the stored key: on single-turn
calls, the median gap between wall time and model time was 0.84 s on
co-op routes and 0.80 s on OpenRouter's.

Scores come from graders that run offline after the calls and check format and answers
mechanically ([@tbl:tasks]); they do not judge prose. Each task scores from zero to one.

Write $S_{R,t}$ for the successful calls of route $R$ on task $t$, and $c_i$ for what
call $i$ cost.

::: {.definition #def:paid title="Paid against list"}
For a call $i$ on route $R$ that read no cached input, with $n^{\mathrm{in}}_i$ input
and $n^{\mathrm{out}}_i$ output tokens, and the route's listed prices
$p^{\mathrm{in}}_R$ and $p^{\mathrm{out}}_R$ per token,

$$
q_i = \frac{c_i}{n^{\mathrm{in}}_i \, p^{\mathrm{in}}_R + n^{\mathrm{out}}_i \, p^{\mathrm{out}}_R} .
$$ {#eq:paid}

The call paid its list price when $q_i$ is within 1% of one, and paid
below or above list otherwise.
:::

::: {.definition #def:basket title="Basket and allowance"}
A route's basket is one call of each task at the cell's median cost, and $N_R$ is how
many baskets a budget $M_R$ buys:

$$
b_R = \sum_{t \in T} \operatorname*{med}_{i \in S_{R,t}} c_i ,
\qquad
N_R = \frac{M_R}{b_R} .
$$ {#eq:basket}

On a co-op route $M_R$ is the monthly allowance, \$15. On an OpenRouter route
it is the credit that the same spend $s$ buys by card, after a fee at rate $f$ with a
minimum $f_{\min}$:

$$
M = \min\!\left( \frac{s}{1 + f} ,\; s - f_{\min} \right) ,
$$ {#eq:credit}

with $f$ of 5.5% and $f_{\min}$ of \$0.80 [@openrouter-faq], which
gives \$14.20. A route enters the baskets only if it completed every
task.
:::

::: {.definition #def:meter title="Meter ratio"}
For a segment $k$ of the run, with co-op calls $C_k$ and a rise $\Delta K_k$ in the spend
the co-op key reports across it,

$$
m_k = \frac{\Delta K_k}{\sum_{i \in C_k} c_i} .
$$ {#eq:meter}
:::

## Serving provider and endpoint attribution {#sec:attribution}

OpenRouter reports which provider served a request. A chat completion response carries a
top-level `provider` field where present, and the `X-Generation-Id` response header gives
the generation id, which `GET /api/v1/generation` resolves to a record whose
`provider_name` is the provider that served the request. That record also carries
`provider_responses`, one entry per attempt, with fallback attempts, status, endpoint id,
served model slug, latency and service tier, as well as the model served, token counts,
total cost, cache discount and generation time [@openrouter-generation]. Sending
`X-OpenRouter-Metadata: enabled` on a request adds an `openrouter_metadata` object to a
successful response with the selected provider, every endpoint available for the request
and which was selected, the attempt number and any fallback attempts, strategy, region,
generation time and pipeline stages; on a streaming response it arrives on the final
chunk before completion, and cache hits carry none [@openrouter-router-metadata]. The
model endpoint listing, `GET /api/v1/models/{author}/{slug}/endpoints`, gives each
endpoint's provider, tag, list price, cache-read price, quantization, service tier and
status [@openrouter-routing]. OpenRouter also lets a request restrict routing by provider
or quantization, through `provider.only`, `provider.order`, `provider.allow_fallbacks`
and `provider.quantizations` [@openrouter-routing].

In this study's run on 2026-12-22, omp recorded the generation id of every OpenRouter
assistant turn. A localhost metadata-only proxy forwarded each OpenRouter request,
added the opt-in `X-OpenRouter-Metadata: enabled` header, streamed the response back
unchanged, and logged the generation id, selected provider, candidate endpoints,
router strategy and response usage cost; it logged no prompts, completions or
credentials. Joining the proxy log to the study records by generation id attributed
998 of 998 successful OpenRouter calls to
46 providers; omp's recorded OpenRouter cost differed from the
proxy's response usage cost on 0 turns. The endpoint listing
was snapshotted before and after the run, on 2026-12-22. For each non-cached
OpenRouter turn, the billed cost was compared with each listed endpoint price for the
serving provider at that turn's token counts; a turn matched when the closest endpoint
was within half a percent, which gives the endpoint's quantization and list price. On
909 of 919 non-cached turns (98.9%)
the billed cost matched a listed endpoint price; the remaining 10
were unmatched and 0 named a provider missing from the listing.
Across matched turns the closest listed endpoint differed from the billed cost by a
median of 0.00% and at most 0.14%.
OpenRouter calls ran under account privacy settings that enforce zero data retention
(ZDR), so its router considered only ZDR-eligible endpoints; Qwen3.5 122B's
OpenRouter route completed no calls, so its comparison carries no ratios. The archive's
offline `attribution` command generalizes
the same normalization for exported generation records.

## Comparisons {#sec:comparisons}

A comparison sets route B against route A for the same model and divides B by A, so a
ratio of two means B cost, or took, twice as much as A. The 16 comparisons
fall into 5 groups: co-op green against OpenRouter, co-op TEE against
OpenRouter, co-op TEE against OpenRouter TEE, and, inside each provider, the enclave route
against the ordinary one. Inside a provider the upstream changes too, Tinfoil for GreenPT
on the co-op and one OpenRouter endpoint for another, so those comparisons measure the
cost of choosing the enclave route, not of the enclave alone. OpenRouter's enclave
comparison for DeepSeek V4.1 Flash uses the dated snapshot as its ordinary route, because
the `:tee` variant exists only for it. Let $x_i$ be one measure of call $i$: its cost,
model time, wall time or first-token time. Route B is the one named first: a co-op route
against an OpenRouter route, and the enclave route against the ordinary one inside a
provider.

::: {.definition #def:task-ratio title="Task ratio"}
On task $t$, B's median over A's:

$$
r_t = \frac{\operatorname*{med}_{i \in S_{B,t}} x_i}{\operatorname*{med}_{i \in S_{A,t}} x_i} .
$$ {#eq:task-ratio}
:::

The word-problem task asks every route for low-effort reasoning; the others ask for none,
though some models reason anyway. Where one route of a pair reasoned on a task and the
other did not, the two did different work, so that task stays out of the pair's cost and
time ratios.

::: {.definition #def:reasoning title="Reasoning cell and tasks used"}
A cell $(R, t)$ reasons, $\phi_{R,t}$, when its calls' median reasoning text is not
empty, or their median count of reasoning tokens exceeds $\tau$; $\tau$ is
16, so a few counted tokens with no text do not count as reasoning.
With $h_i$ the characters of reasoning call $i$ returned and $k_i$ the reasoning tokens
it counted,

$$
\phi_{R,t} = \Bigl[ \operatorname*{med}_{i \in S_{R,t}} h_i > 0 \Bigr]
\lor \Bigl[ \operatorname*{med}_{i \in S_{R,t}} k_i > \tau \Bigr] .
$$ {#eq:reasoning}

Of the tasks $T_{AB}$ that both routes completed, the comparison uses those where the two
agree,

$$
T^{*} = \{\, t \in T_{AB} : \phi_{A,t} = \phi_{B,t} \,\} ,
$$ {#eq:tasks-used}

and it is thin when $2\,\lvert T^{*} \rvert < \lvert T_{AB} \rvert$. A thin comparison is
drawn hollow in [@fig:tradeoff] and left out of every range quoted for its group.
:::

::: {.definition #def:overall title="Overall ratio"}
The geometric mean of the task ratios over the tasks used:

$$
R = \Bigl( \prod_{t \in T^{*}} r_t \Bigr)^{1 / \lvert T^{*} \rvert} .
$$ {#eq:overall}
:::

::: {.definition #def:round-range title="Round range"}
In round $k$, with $T^{*}_k \subseteq T^{*}$ the tasks on which both routes succeeded in
that round, and $x_{R,k,t}$ the measure of route $R$'s one call there,

$$
R_k = \Bigl( \prod_{t \in T^{*}_k} \frac{x_{B,k,t}}{x_{A,k,t}} \Bigr)^{1 / \lvert T^{*}_k \rvert} ,
$$ {#eq:round}

and the range is $[\min_k R_k , \max_k R_k]$. It pairs single calls rather than medians,
so it shows how stable a ratio is from round to round, not an interval for $R$.
:::

::: {.definition #def:noise title="Noise band"}
A time ratio $R$, of model, wall or first-token time, with

$$
\theta^{-1} \le R \le \theta
$$ {#eq:noise}

is read as noise unless it repeats across tasks; $\theta$ is 1.2.
:::

Scores are not filtered by reasoning, because a wrong answer is wrong whatever work
produced it, so a score compares every task both routes completed.

::: {.definition #def:score title="Score difference"}
With $\bar g_{R,t}$ the mean score of route $R$'s graded calls on task $t$, and
$g_{R,k,t}$ the score of its one call there in round $k$,

$$
\Delta = \frac{1}{\lvert T_{AB} \rvert} \sum_{t \in T_{AB}} \bigl( \bar g_{B,t} - \bar g_{A,t} \bigr) ,
\qquad
\Delta_k = \frac{1}{\lvert T_{AB,k} \rvert} \sum_{t \in T_{AB,k}} \bigl( g_{B,k,t} - g_{A,k,t} \bigr) ,
$$ {#eq:score}

where $T_{AB}$ is every task both routes completed, including any that $T^{*}$ leaves out
([@eq:tasks-used]), and $T_{AB,k} \subseteq T_{AB}$ holds the tasks on which both routes
have a graded call in round $k$. $\Delta$ is B's mean score less A's, and the range of $\Delta_k$, like a round
range ([@def:round-range]), shows how stable it is from round to round.
:::

A comparison's numbers say by how much the routes differ; whether one route is better
depends on whether the difference holds up.

::: {.definition #def:lead title="Lead"}
Lower cost and time are better, and a higher score. A route leads a comparison on a
measure when it is better overall and in every round. For a ratio $R$ with round ratios
$R_k$ ([@eq:round]),

$$
\operatorname{lead}(R) =
\begin{cases}
\mathrm{B} & \text{if } R < \theta_x^{-1} \text{ and } R_k < 1 \text{ in every round } k ,\\
\mathrm{A} & \text{if } R > \theta_x \text{ and } R_k > 1 \text{ in every round } k ,\\
\text{neither} & \text{otherwise,}
\end{cases}
$$ {#eq:lead}

where $\theta_x$ is one for cost and $\theta$ ([@def:noise]) for model and first-token
time. On score, B leads when $\Delta > 0$ and every $\Delta_k > 0$ ([@eq:score]), A leads
when both are below zero, and otherwise neither does. A comparison with fewer than two
rounds has no lead. For cost the threshold $\theta_x$ is one; using the time noise band
for cost as well changes 0 cost leads among the
co-op-against-OpenRouter comparisons.
:::

Uncertainty is estimated with a nonparametric bootstrap over rounds [@efron1993bootstrap].
Each of 1,000 replicates draws the run's 13 rounds with replacement,
recomputes each task's median and the overall ratio, and recomputes the mean score
difference, taking the 2.5th and 97.5th percentiles as a
95% interval (seed 20261222). This interval reflects
round-to-round variation under this run's schedule, not task-sampling uncertainty, and is
reported beside the round range.
