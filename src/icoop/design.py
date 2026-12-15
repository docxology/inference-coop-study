"""The study's design: the routes, the comparisons between them and the tasks.

Shared by the study harness, which makes the calls, and the report
(`manuscript.py`), which only needs to name things. Nothing here runs, reads or sends
anything.
"""

from __future__ import annotations

from dataclasses import dataclass

# ---- arms ---------------------------------------------------------------------

GREEN, TEE, STANDARD, OR_TEE = "co-op green", "co-op TEE", "OpenRouter", "OpenRouter TEE"


@dataclass(frozen=True)
class Arm:
    set: str  # the model all arms in a set serve
    route: str  # GREEN, TEE, STANDARD or OR_TEE
    side: str  # "co-op" or "openrouter"
    model: str  # omp selector

    @property
    def key(self) -> str:
        return self.model


def _arm(set_: str, route: str, model: str) -> Arm:
    return Arm(set_, route, "co-op" if route in (GREEN, TEE) else "openrouter", model)


ARMS: tuple[Arm, ...] = (
    _arm("DeepSeek V4.1 Flash", GREEN, "inference-coop/greenpt/deepseek-v4.1-flash"),
    _arm("DeepSeek V4.1 Flash", TEE, "inference-coop/tinfoil/deepseek-v4-1-flash"),
    _arm("DeepSeek V4.1 Flash", STANDARD, "openrouter/deepseek/deepseek-v4.1-flash"),
    _arm("DeepSeek V4.1 Flash", STANDARD, "openrouter/deepseek/deepseek-v4.1-flash-1017"),
    _arm("DeepSeek V4.1 Flash", OR_TEE, "openrouter/deepseek/deepseek-v4.1-flash-1017:tee"),
    _arm("GLM 5.3", GREEN, "inference-coop/greenpt/glm-5.3"),
    _arm("GLM 5.3", TEE, "inference-coop/tinfoil/glm-5.3"),
    _arm("GLM 5.3", STANDARD, "openrouter/z-ai/glm-5.3"),
    _arm("GLM 5.3 Flash", GREEN, "inference-coop/greenpt/glm-5.3-flash"),
    _arm("GLM 5.3 Flash", STANDARD, "openrouter/z-ai/glm-5.3-flash"),
    _arm("GLM 5.3 Flash", OR_TEE, "openrouter/z-ai/glm-5.3-flash:tee"),
    _arm("Gemma 4 31B", GREEN, "inference-coop/regolo/gemma4-31b"),
    _arm("Gemma 4 31B", STANDARD, "openrouter/google/gemma-4-31b-it"),
    _arm("Gemma 4 31B", OR_TEE, "openrouter/google/gemma-4-31b-it:tee"),
    _arm("Qwen3.5 122B", GREEN, "inference-coop/regolo/qwen3.5-122b"),
    _arm("Qwen3.5 122B", STANDARD, "openrouter/qwen/qwen3.5-122b-a10b"),
    _arm("Kimi K3.1 Pro", GREEN, "inference-coop/greenpt/kimi-k3.1-pro"),
    _arm("Kimi K3.1 Pro", STANDARD, "openrouter/moonshotai/kimi-k3.1-pro"),
    _arm("gpt-oss-120b", TEE, "inference-coop/tinfoil/gpt-oss-120b"),
    _arm("gpt-oss-120b", STANDARD, "openrouter/openai/gpt-oss-120b"),
    _arm("Inkling 2 Small", TEE, "inference-coop/tinfoil/inkling-2-small"),
    _arm("Inkling 2 Small", STANDARD, "openrouter/thinkingmachines/inkling-2-small"),
)
SETS: tuple[str, ...] = tuple(dict.fromkeys(a.set for a in ARMS))


@dataclass(frozen=True)
class Comparison:
    """B divided by A: how much more (or less) B costs and takes than A."""
    group: str
    label: str
    a: str  # model selector
    b: str


def _first(set_: str, route: str, suffix: str = "") -> str:
    for a in ARMS:
        if a.set == set_ and a.route == route and a.model.endswith(suffix):
            return a.model
    raise KeyError((set_, route, suffix))


GROUP_GREEN = "Co-op green route vs OpenRouter"
GROUP_TEE = "Co-op TEE route vs OpenRouter"
GROUP_TEE_TEE = "Co-op TEE route vs OpenRouter TEE route"
GROUP_COOP_TEE = "Inside the co-op: TEE route vs green route (upstream differs too)"
GROUP_OR_TEE = "Inside OpenRouter: :tee route vs ordinary route (endpoint differs too)"

# Co-op comparisons use OpenRouter's plain DeepSeek id, the one a user picks by default.
COMPARISONS: tuple[Comparison, ...] = (
    # The co-op's green routes against OpenRouter's ordinary route for the same weights.
    *(Comparison(GROUP_GREEN, s, _first(s, STANDARD), _first(s, GREEN))
      for s in ("DeepSeek V4.1 Flash", "GLM 5.3", "GLM 5.3 Flash", "Gemma 4 31B", "Qwen3.5 122B", "Kimi K3.1 Pro")),
    # The co-op's enclave routes against OpenRouter's ordinary route.
    *(Comparison(GROUP_TEE, s, _first(s, STANDARD), _first(s, TEE))
      for s in ("DeepSeek V4.1 Flash", "GLM 5.3", "gpt-oss-120b", "Inkling 2 Small")),
    # Enclave against enclave.
    Comparison(GROUP_TEE_TEE, "DeepSeek V4.1 Flash",
               _first("DeepSeek V4.1 Flash", OR_TEE), _first("DeepSeek V4.1 Flash", TEE)),
    # TEE route against non-TEE route inside each provider, same weights. The upstream changes too
    # (Tinfoil against GreenPT; one OpenRouter endpoint against another), so this is not the enclave alone.
    *(Comparison(GROUP_COOP_TEE, s, _first(s, GREEN), _first(s, TEE))
      for s in ("DeepSeek V4.1 Flash", "GLM 5.3")),
    # OpenRouter's :tee DeepSeek exists only for the 1017 snapshot, so this one pair uses that snapshot.
    Comparison(GROUP_OR_TEE, "DeepSeek V4.1 Flash",
               _first("DeepSeek V4.1 Flash", STANDARD, "-1017"), _first("DeepSeek V4.1 Flash", OR_TEE)),
    *(Comparison(GROUP_OR_TEE, s, _first(s, STANDARD), _first(s, OR_TEE))
      for s in ("GLM 5.3 Flash", "Gemma 4 31B")),
)


# ---- tasks ----------------------------------------------------------------------


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    kind: str  # what a reader should take the task to stand for
    thinking: str
    tools: tuple[str, ...] = ()
    max_cost: float = 0.10  # per call, passed to omp


TASKS: tuple[Task, ...] = (
    Task("chat", "Short answer", "a short chat reply, about 300 words", "off", max_cost=0.05),
    Task("summary", "Long-document summary", "reading a long document (about 10K tokens) and summarizing it", "off", max_cost=0.12),
    Task("extract", "Structured extraction", "turning messy notes into exact JSON", "off", max_cost=0.10),
    Task("reason", "Word problems with reasoning", "multi-step arithmetic with reasoning on (low effort)", "low", max_cost=0.20),
    Task("code", "Write a function", "writing a small, tested Python function", "off", max_cost=0.10),
    Task("agent", "Read-only code exploration", "an agent using read, grep and glob over a code package", "off",
         tools=("read", "grep", "glob"), max_cost=0.40),
    Task("longform", "Long-form writing", "writing about 1,200 words", "off", max_cost=0.15),
)
TASK_BY_ID = {t.id: t for t in TASKS}
