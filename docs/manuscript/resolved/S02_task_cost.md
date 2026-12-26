# Cost per call by task {#sec:task-cost}

Cost per call of route B against route A on each task ([@eq:task-ratio]), the values drawn
in [@fig:task-cost]. A value in parentheses is a task left out of the comparison's ratios
because only one of its routes reasoned ([@def:reasoning]).

| [Model]{.header} | [Comparison (B vs A)]{.header} | [Short answer]{.header} | [Long-document summary]{.header} | [Structured extraction]{.header} | [Word problems with reasoning]{.header} |
| :------------- | :----------------------------- | ---------: | ---------------: | --------------: | -----------------: |
| DeepSeek V4.1 Flash | co-op green vs OpenRouter (`deepseek-v4.1-flash`) | 2.85× | 3.04× | 2.64× | 3.15× |
| GLM 5.3 | co-op green vs OpenRouter | (1.66×) | 2.32× | 2.49× | (1.68×) |
| GLM 5.3 Flash | co-op green vs OpenRouter | 1.09× | 1.04× | 1.32× | 1.40× |
| Gemma 4 31B | co-op green vs OpenRouter | 2.25× | 3.81× | 2.25× | (1.08×) |
| Qwen3.5 122B | co-op green vs OpenRouter | — | — | — | — |
| Kimi K3.1 Pro | co-op green vs OpenRouter | (0.31×) | (1.09×) | (0.86×) | 1.29× |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter (`deepseek-v4.1-flash`) | 3.17× | 4.46× | 2.90× | 2.98× |
| GLM 5.3 | co-op TEE vs OpenRouter | 2.28× | 3.33× | (3.22×) | 3.00× |
| gpt-oss-120b | co-op TEE vs OpenRouter | 2.16× | 1.65× | 2.14× | 1.60× |
| Inkling 2 Small | co-op TEE vs OpenRouter | 3.34× | 2.21× | 1.14× | 2.03× |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter TEE | 1.37× | 1.87× | 1.42× | 1.24× |
| DeepSeek V4.1 Flash | co-op TEE vs co-op green | 1.11× | 1.47× | 1.10× | 0.94× |
| GLM 5.3 | co-op TEE vs co-op green | (1.37×) | 1.43× | (1.29×) | (1.78×) |
| DeepSeek V4.1 Flash | OpenRouter TEE vs OpenRouter (`deepseek-v4.1-flash-1017`) | 2.49× | 2.95× | 2.76× | 2.98× |
| GLM 5.3 Flash | OpenRouter TEE vs OpenRouter | 0.97× | 0.78× | 1.29× | (0.93×) |
| Gemma 4 31B | OpenRouter TEE vs OpenRouter | 0.81× | 0.88× | 0.85× | 0.88× |

: Cost per call, route B divided by route A, on the first tasks. {#tbl:task-cost-a}

| [Model]{.header} | [Comparison (B vs A)]{.header} | [Write a function]{.header} | [Read-only code exploration]{.header} | [Long-form writing]{.header} |
| :------------- | :----------------------------- | -----------: | ----------------: | ------------: |
| DeepSeek V4.1 Flash | co-op green vs OpenRouter (`deepseek-v4.1-flash`) | 3.61× | 2.29× | 4.52× |
| GLM 5.3 | co-op green vs OpenRouter | 1.94× | 2.69× | 2.60× |
| GLM 5.3 Flash | co-op green vs OpenRouter | (1.07×) | 0.92× | 1.05× |
| Gemma 4 31B | co-op green vs OpenRouter | 2.21× | 3.49× | 2.05× |
| Qwen3.5 122B | co-op green vs OpenRouter | — | — | — |
| Kimi K3.1 Pro | co-op green vs OpenRouter | (1.18×) | (1.56×) | (1.30×) |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter (`deepseek-v4.1-flash`) | 3.56× | 3.04× | 3.98× |
| GLM 5.3 | co-op TEE vs OpenRouter | (2.27×) | 3.62× | 2.89× |
| gpt-oss-120b | co-op TEE vs OpenRouter | 1.66× | 0.70× | 2.11× |
| Inkling 2 Small | co-op TEE vs OpenRouter | 1.81× | 1.81× | 1.24× |
| DeepSeek V4.1 Flash | co-op TEE vs OpenRouter TEE | 1.27× | 1.31× | 1.17× |
| DeepSeek V4.1 Flash | co-op TEE vs co-op green | 0.99× | 1.33× | 0.88× |
| GLM 5.3 | co-op TEE vs co-op green | (1.17×) | 1.35× | 1.11× |
| DeepSeek V4.1 Flash | OpenRouter TEE vs OpenRouter (`deepseek-v4.1-flash-1017`) | 2.48× | 3.24× | 3.15× |
| GLM 5.3 Flash | OpenRouter TEE vs OpenRouter | 1.03× | 1.12× | 1.10× |
| Gemma 4 31B | OpenRouter TEE vs OpenRouter | 0.82× | 0.77× | 0.94× |

: Cost per call, route B divided by route A, on the remaining tasks. {#tbl:task-cost-b}
