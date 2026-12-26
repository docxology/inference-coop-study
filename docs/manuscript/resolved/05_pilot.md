# The pilot {#sec:pilot}

A smaller pilot ran on 2026-12-13, 23:15 to 23:21 UTC, through the
same harness. It sent one short prompt of 22 words
8 times to each of 7 routes, 56 calls in all, for
three pairings: GLM 5.3 Flash, DeepSeek V4.1 Flash, and DeepSeek V4.1 Flash on an
enclave route ([@tbl:pilot]). It also ran a short repeated-prefix phase, which this
report does not use.

Unlike the study, the pilot left the harness's context files on, so each call carried
about 2,317 input tokens, mostly the harness's own context, and returned about 342 output tokens.
Its co-op routes cost 1.21× to 6.34× as much per call as the
OpenRouter routes they were paired with, the same direction as the study. The co-op's
meter rose \$0.03439 against \$0.03439 recorded. One window and one prompt
shape make the pilot a check on the harness, not a measurement the study needs; the
study supersedes it.

| [Model]{.header} | [Co-op route]{.header} | [OpenRouter route]{.header} | [Cost per call, co-op ÷ OpenRouter]{.header} | [First token, ms (co-op / OpenRouter)]{.header} | [Output tokens/s (co-op / OpenRouter)]{.header} |
| :--------- | :------ | :----------- | --------------------: | ---------------------: | ---------------------: |
| GLM 5.3 Flash | co-op green | OpenRouter | 1.21× | 1,172 / 850 | 75 / 160 |
| DeepSeek V4.1 Flash | co-op green | OpenRouter (dated snapshot) | 6.34× | 1,095 / 833 | 233 / 160 |
| DeepSeek V4.1 Flash | co-op green | OpenRouter | 3.32× | 1,095 / 892 | 233 / 156 |
| DeepSeek V4.1 Flash | co-op TEE | OpenRouter TEE (dated snapshot) | 1.80× | 1,242 / 2,496 | 178 / 44 |

: The pilot: median cost per call of each co-op route over the OpenRouter route it was paired with, and the median first-token time and output speed on each side. {#tbl:pilot}
