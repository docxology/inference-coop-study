# The pilot {#sec:pilot}

A smaller pilot ran on {{PILOT_DATE}}, {{PILOT_START}} to {{PILOT_END}} UTC, through the
same harness. It sent one short prompt of {{PILOT_PROMPT_WORDS}} words
{{PILOT_RUNS}} times to each of {{PILOT_ARMS}} routes, {{PILOT_CALLS}} calls in all, for
three pairings: GLM 5.3 Flash, DeepSeek V4.1 Flash, and DeepSeek V4.1 Flash on an
enclave route ([@tbl:pilot]). It also ran a short repeated-prefix phase, which this
report does not use.

Unlike the study, the pilot left the harness's context files on, so each call carried
about {{PILOT_INPUT_TOKENS}} input tokens, mostly the harness's own context, and returned about {{PILOT_OUTPUT_TOKENS}} output tokens.
Its co-op routes cost {{PILOT_COST_MIN}} to {{PILOT_COST_MAX}} as much per call as the
OpenRouter routes they were paired with, the same direction as the study. The co-op's
meter rose {{PILOT_METER}} against {{PILOT_RECORDED}} recorded. One window and one prompt
shape make the pilot a check on the harness, not a measurement the study needs; the
study supersedes it.

{{TABLE_PILOT}}

: The pilot: median cost per call of each co-op route over the OpenRouter route it was paired with, and the median first-token time and output speed on each side. {#tbl:pilot}
