"""The report in docs/manuscript/: its tokens, its typed-number scan and its stamp.

Every quantity in the manuscript is a ``{{TOKEN}}``. The tokens come from the study's
tracked aggregates under ``docs/study/data/``, which the study harness writes
from the run's receipts, so the manuscript never needs the local run directory.

``scan`` rejects a digit typed into prose. Model names, route ids and task ids carry
digits of their own (a version, a size), so the scan removes every name the study
module defines before it looks; no name is listed here by hand.

``stamp`` records the rendered PDF's digest beside the digest of every source it was
rendered from. ``check_stamp`` tells a current PDF from a stale one without TeX,
matplotlib or the template, so the native gate can run it.

Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from icoop import design as study_design

MANUSCRIPT = Path("docs/manuscript")
DATA = Path("docs/study/data")
PDF = Path("output/pdf/inference-coop-study.pdf")
STAMP = Path("output/pdf/inference-coop-study.json")
NOT_SECTIONS = {"README.md", "AGENTS.md", "preamble.md"}
# Files whose bytes decide what the PDF says. The rendered tree under output/ is derived.
SOURCE_GLOBS = ("docs/manuscript/**/*", "docs/study/data/*", "scripts/report/*.py", "VERSION")
SOURCE_FILES = ("src/icoop/manuscript.py", "src/icoop/design.py")

TOKEN_RE = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")


# ---- tokens ------------------------------------------------------------------------------
#
# Every token is formatted here from docs/study/data/facts.json, which the study harness
# writes from the run's receipts with the same functions that write docs/study/. Tables are
# tokens too, so a table's numbers are never typed into a section.

GROUP_SLUG = {
    study_design.GROUP_GREEN: "GREEN_OR",
    study_design.GROUP_TEE: "TEE_OR",
    study_design.GROUP_TEE_TEE: "TEE_ORTEE",
    study_design.GROUP_COOP_TEE: "COOP_TEE_GREEN",
    study_design.GROUP_OR_TEE: "OR_TEE_STD",
}
UPSTREAM = {"greenpt": "GreenPT", "regolo": "Regolo", "tinfoil": "Tinfoil"}


# The parts of facts.json the report reads. The report sees nothing else: `facts()` drops every
# other key, so material kept out of the report cannot reach it, and a public copy of the data
# needs only these (`report_facts`).
REPORT_FACTS = ("generated", "design", "run", "prices", "comparisons", "groups", "noise_ratio", "baskets",
                "paid_vs_list", "paid_calls", "paid_held", "cached", "reasoned", "windows", "sourced", "providers",
                "bootstrap")


def report_facts(full: dict[str, Any]) -> dict[str, Any]:
    missing = [k for k in REPORT_FACTS if k not in full]
    if missing:
        raise KeyError(f"facts.json lacks {missing}; the study harness writes it (bin/icoop study-report --write)")
    return {k: full[k] for k in REPORT_FACTS}


def facts(root: Path) -> dict[str, Any]:
    return report_facts(json.loads((root / DATA / "facts.json").read_text(encoding="utf-8")))


def slug(text: str) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", text.upper()).strip("_")


def x(v: float | None) -> str:
    return "—" if v is None else f"{v:.2f}×"


def x3(v: float | None) -> str:
    """Three decimals for a ratio that sits at or just below parity."""
    return "—" if v is None else f"{v:.3f}×"


def rng(s: dict[str, Any] | None) -> str:
    return "—" if not s or s["n"] < 2 else f"{s['min']:.2f}–{s['max']:.2f}"


def usd(v: float | None, places: int = 2) -> str:
    return "—" if v is None else f"${v:,.{places}f}"


def pct(v: float | None) -> str:
    return "—" if v is None else f"{v * 100:.1f}%"


def ci_ratio(ci: dict[str, Any] | None) -> str:
    if not ci or ci.get("low") is None or ci.get("high") is None:
        return "—"
    return f"{ci['low']:.2f}–{ci['high']:.2f}×"


def ci_signed(ci: dict[str, Any] | None) -> str:
    if not ci or ci.get("low") is None or ci.get("high") is None:
        return "—"
    return f"{signed(ci['low'])} to {signed(ci['high'])}"


def coop_against_openrouter(f: dict[str, Any]) -> list[dict[str, Any]]:
    """The comparisons that set a co-op route (B) against an OpenRouter route (A) and have a cost ratio."""
    return [c for c in f["comparisons"] if c["b"].startswith("inference-coop/") and c["a"].startswith("openrouter/")
            and c["cost_ratio"] is not None]


def coop_cost_counts(f: dict[str, Any]) -> dict[str, int]:
    """How many co-op-against-OpenRouter comparisons there are, how many cost more per call overall, and
    how many cost more in every round. The report's tokens and the cover's headline both count with this."""
    against = coop_against_openrouter(f)
    return {"total": len(against), "dearer": sum(1 for c in against if c["cost_ratio"] > 1),
            "every_round": sum(1 for c in against if c["cost_rounds"] and c["cost_rounds"]["min"] > 1)}


# The measures a lead is judged on (definition `def:lead`): each ratio's field, its round range,
# and whether the noise band applies; the score is a difference with its own round range.
LEAD_MEASURES = {"cost": ("cost_ratio", "cost_rounds", False), "time": ("model_ratio", "model_rounds", True),
                 "ttft": ("ttft_ratio", "ttft_rounds", True), "score": (None, "score_rounds", False)}


def lead(c: dict[str, Any], measure: str, band: float) -> str | None:
    """Which route of comparison `c` leads on `measure` (definition `def:lead`): "A", "B", or None
    when neither does. Lower cost and time lead, and a higher score. A lead holds overall and in every
    round, and a time ratio must also lie outside the noise band `band`; a comparison with fewer than
    two rounds has no lead."""
    field_, rounds_field, banded = LEAD_MEASURES[measure]
    rounds = c.get(rounds_field)
    if not rounds or rounds["n"] < 2:
        return None
    if field_ is None:
        if c["score_a"] is None or c["score_b"] is None:
            return None
        d = c["score_b"] - c["score_a"]
        return "B" if d > 0 and rounds["min"] > 0 else "A" if d < 0 and rounds["max"] < 0 else None
    r = c.get(field_)
    if r is None:
        return None
    theta = band if banded else 1.0
    return "A" if r > theta and rounds["min"] > 1 else "B" if r < 1 / theta and rounds["max"] < 1 else None


def coop_lead_counts(f: dict[str, Any]) -> dict[str, dict[str, int]]:
    """Per measure, over the comparisons of a co-op route (B) with an OpenRouter route (A): how many
    OpenRouter's route led, how many the co-op's, and how many neither. The report's tokens, its table
    of leads and the cover all count with this."""
    against = coop_against_openrouter(f)
    out = {}
    for measure in LEAD_MEASURES:
        leads = [lead(c, measure, f["noise_ratio"]) for c in against]
        out[measure] = {"openrouter": leads.count("A"), "co-op": leads.count("B"), "neither": leads.count(None),
                        "total": len(against)}
    return out


def count_or_none(n: int) -> str:
    return "none" if n == 0 else num(n)


def count_words(n: int, noun: str) -> str:
    """A small count in words with its noun: one call, two calls; larger counts in digits."""
    words = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
    return f"{words[n] if 0 <= n < len(words) else f'{n:,}'} {noun}{'' if n == 1 else 's'}"


def num(v: float | int | None) -> str:
    return "—" if v is None else f"{v:,}" if isinstance(v, int) else f"{v:,.0f}"


def score(v: float | None) -> str:
    return "—" if v is None else f"{v:.2f}"


def signed(v: float | None) -> str:
    """A signed difference with a true minus sign; a value that rounds to zero prints unsigned."""
    if v is None:
        return "—"
    text = f"{v:+.2f}"
    return "0.00" if text in ("+0.00", "-0.00") else text.replace("-", "−")


def signed_range(s: dict[str, Any] | None) -> str:
    return "—" if not s or s["n"] < 2 else f"{signed(s['min'])} to {signed(s['max'])}"


def hhmm(iso: str | None) -> str:
    return "—" if not iso else iso[11:16]


# The template's page: text width in points, LaTeX's space either side of a table column, and a
# generous width for one character of the body or code font.
LINE_PT, TABCOLSEP_PT, CHAR_PT = 469.755, 6.0, 5.3


def table(head: list[str], rows: list[list[str]], align: str | None = None) -> str:
    """A pipe table; align is one letter per column (l or r), right for numbers by default.

    Pandoc shares a wide table's width out in proportion to the dashes in each column's rule, so
    the rules are a width budget. Each column starts at its longest text. If the total is more
    characters than the page's line holds, text columns give way first, but never below their
    longest word, so wrapping happens only at spaces; a numeric column never wraps."""
    align = align or "l" + "r" * (len(head) - 1)
    cols = [[h, *(r[i] for r in rows)] for i, h in enumerate(head)]
    longest_word = [max(3, *(len(w) for v in col for w in v.split())) for col in cols]
    # A numeric column is as wide as its widest value, or as half its header, which wraps onto two
    # lines at most.
    natural = [max(w + 1, -(-len(col[0]) // 2) + 2, *(len(v) for v in col[1:])) if a == "r"
               else max(3, *(len(v) for v in col)) for col, w, a in zip(cols, longest_word, align)]
    floor = [n if a == "r" else w for n, w, a in zip(natural, longest_word, align)]
    widths = [n + 1 for n in natural]
    budget = int((LINE_PT - 2 * TABCOLSEP_PT * len(head)) / CHAR_PT)
    while sum(widths) > budget:
        slack = [(w - (f + 1), i) for i, (w, f, a) in enumerate(zip(widths, floor, align)) if a == "l"]
        give, i = max(slack, default=(0, -1))
        if give <= 0:
            break
        widths[i] -= 1
    rule = ["-" * w + ":" if a == "r" else ":" + "-" * w for a, w in zip(align, widths)]
    # The template's header filter lets a header break between any two letters; it leaves a header
    # holding a span alone, so these wrap at spaces, inside a column sized to their longest word.
    lines = ["| " + " | ".join(f"[{h}]{{.header}}" for h in head) + " |", "| " + " | ".join(rule) + " |"]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(lines)


def route_name(r: dict[str, Any], routes: list[dict[str, Any]]) -> str:
    """The route kind, with the selector's last part when one model has two routes of that kind."""
    twins = [o for o in routes if o["set"] == r["set"] and o["route"] == r["route"]]
    return r["route"] + (f" (`{r['model'].rsplit('/', 1)[1]}`)" if len(twins) > 1 else "")


def comparison_label(c: dict[str, Any], routes: list[dict[str, Any]]) -> str:
    """'B vs A' from the two routes, so a dated snapshot on either side is named."""
    by_model = {r["model"]: r for r in routes}
    return f"{route_name(by_model[c['b']], routes)} vs {route_name(by_model[c['a']], routes)}"


def tokens(root: Path) -> dict[str, str]:
    """The manuscript's token map, every value a string."""
    f = facts(root)
    run, design, prices = f["run"], f["design"], f["prices"]
    routes = design["routes"]
    out: dict[str, str] = {"VERSION": (root / "VERSION").read_text(encoding="utf-8").strip()}
    # Where the report's archive lives and the DOI it is cited by: config.yaml sets both, once.
    archive, doi = config_field(root, "repository_url"), config_field(root, "doi")
    if not archive or not doi:
        raise ValueError("config.yaml must name the public archive (repository_url) and the DOI that the "
                         "reproduction section points to")
    out.update({"ARCHIVE_URL": archive, "DOI": doi})

    # -- the run
    segs = run["segments"]
    fails = run["failures"]
    meter = run["meter_segments"]
    ratios = [m["meter"] / m["recorded"] for m in meter if m["recorded"]]
    out.update({
        "CALLS": num(run["calls"]), "CALLS_OK": num(run["ok"]),
        "CALLS_FAILED": num(sum(x_.get("count", 1) for x_ in run["failures"])),
        "SKIPPED": num(run["skipped"]),
        "ROUNDS": num(run["rounds"]), "CELL_MIN": num(run["cell_min"]), "CELL_MAX": num(run["cell_max"]),
        "ROUTES": num(len(routes)), "SETS": num(len(design["sets"])), "TASKS": num(len(design["tasks"])),
        "COOP_ROUTES": num(sum(1 for r in routes if r["side"] == "co-op")),
        "OR_ROUTES": num(sum(1 for r in routes if r["side"] == "openrouter")),
        "COMPARISONS": num(len(f["comparisons"])), "GROUPS": num(len(GROUP_SLUG)),
        "RUN_DATE": segs[0]["started"][:10], "RUN_START": hhmm(segs[0]["started"]),
        "RUN_END": hhmm(segs[-1]["finished"]), "SEGMENTS": num(len(segs)),
        "SEGMENT_WINDOWS": ", ".join(f"{hhmm(s['started'])}–{hhmm(s['finished'])}" for s in segs[:-1])
                           + f" and {hhmm(segs[-1]['started'])}–{hhmm(segs[-1]['finished'])}",
        "SPEND_COOP": usd(run["recorded_usd"]["co-op"]), "SPEND_OR": usd(run["recorded_usd"]["openrouter"]),
        "SPEND_TOTAL": usd(sum(run["recorded_usd"].values())),
        "CAP_COOP": usd(run["caps"]["coop_usd"], 0), "CAP_OR": usd(run["caps"]["openrouter_usd"], 0),
        "CAP_ROUTE": usd(run["caps"]["arm_usd"], 0),
        "METER_DEVIATION_PCT": f"{max(abs(r - 1) for r in ratios) * 100:.1f}%" if ratios else "—",
        "METER_SUM": usd(sum(m["meter"] for m in meter), 4), "METER_RECORDED": usd(sum(m["recorded"] for m in meter), 4),
        "METER_SUM_RATIO": f"{sum(m['meter'] for m in meter) / sum(m['recorded'] for m in meter):.4f}×" if meter else "—",
        "METER_BETWEEN": usd(run["meter_between"], 4), "METER_SPAN": usd(run["meter_span"], 2),
        "OMP_VERSION": (run["omp"] or "—").split("/", 1)[-1], "PYTHON_VERSION": run["python"] or "—",
        "SEED": str(run["seed"]), "SUMMARY_EXCERPT_CHARS": num(run["summary_excerpt_chars"]),
        "FAIL_DEADLINE": num(sum(x.get("count", 1) for x in fails if x.get("error") == "deadline exceeded")),
        "FAIL_IDLE": num(sum(x.get("count", 1) for x in fails if x.get("error") == "upstream idle timeout")),
        "FAIL_ZDR": num(sum(x.get("count", 1) for x in fails if x.get("error") == "ZDR policy")),
        "OVERHEAD_COOP_S": f"{run['overhead_s']['co-op']['median']:.2f}",
        "OVERHEAD_OR_S": f"{run['overhead_s']['openrouter']['median']:.2f}",
        "NOISE_RATIO": f"{f['noise_ratio']}×", "NOISE_THETA": f"{f['noise_ratio']}",
        "REASONING_FLOOR": num(design["reasoning_tokens_floor"]),
        "PAID_TOLERANCE": f"{design['paid_tolerance']:.0%}",
        "ALLOWANCE": usd(f["sourced"]["coop_allowance_usd"], 0),
        "OR_CREDITS_FOR_ALLOWANCE": usd(max(0.0, min(
            f["sourced"]["coop_allowance_usd"] / (1 + f["sourced"]["openrouter_card_fee"]),
            f["sourced"]["coop_allowance_usd"] - f["sourced"]["openrouter_card_fee_min_usd"]))),
        "OR_CARD_FEE": f"{f['sourced']['openrouter_card_fee'] * 100:g}%",
        "OR_CARD_FEE_MIN": usd(f["sourced"]["openrouter_card_fee_min_usd"]),
        "PRICES_READ": prices["read"] or "—", "OR_MODELS": num(prices["openrouter_models"]),
        "OR_PROVIDERS": num(prices["openrouter_providers"]), "OR_TEE_VARIANTS": num(prices["tee_variants"]),
        "TASK_COST_CAP_MIN": usd(min(t["max_cost"] for t in design["tasks"])),
        "TASK_COST_CAP_MAX": usd(max(t["max_cost"] for t in design["tasks"])),
    })

    # -- comparison groups and single comparisons
    for g in f["groups"]:
        k = GROUP_SLUG[g["group"]]
        out.update({f"{k}_N": num(g["cost_n"]), f"{k}_COST_MIN": x(g["cost_min"]), f"{k}_COST_MAX": x(g["cost_max"]),
                    f"{k}_TIME_MIN": x(g["model_min"]), f"{k}_TIME_MAX": x(g["model_max"]),
                    f"{k}_SCORE_DIFF": "—" if g["score_diff"] is None else f"{g['score_diff']:+.2f}"})
    for c in f["comparisons"]:
        k = f"{GROUP_SLUG[c['group']]}_{slug(c['label'])}"
        out.update({f"{k}_COST": x(c["cost_ratio"]), f"{k}_COST_RANGE": rng(c["cost_rounds"]),
                    f"{k}_COST_CI": ci_ratio(c.get("cost_ci")),
                    f"{k}_TIME": x(c["model_ratio"]), f"{k}_TIME_RANGE": rng(c["model_rounds"]),
                    f"{k}_TIME_CI": ci_ratio(c.get("model_ci")),
                    f"{k}_TTFT_CI": ci_ratio(c.get("ttft_ci")),
                    f"{k}_SCORE_CI": ci_signed(c.get("score_ci")),
                    f"{k}_WALL": x(c["wall_ratio"]), f"{k}_TTFT": x(c["ttft_ratio"]),
                    f"{k}_PER_OUT": x(c["cost_per_out_ratio"]),
                    f"{k}_SCORE_A": score(c["score_a"]), f"{k}_SCORE_B": score(c["score_b"]),
                    f"{k}_TASKS_USED": num(len(c["tasks_used"])), f"{k}_TASKS_TOTAL": num(c["tasks_total"])})
    out["THIN_COMPARISONS"] = num(sum(1 for c in f["comparisons"] if c["thin"]))
    thin = [c for c in f["comparisons"] if c["thin"]]
    if thin:
        out["THIN_MODELS"] = " and ".join(
            f"{c['label']} ({comparison_label(c, routes).replace(' vs ', ' against ')})" for c in thin)
    if len(thin) == 1:
        out.update({"THIN_MODEL": thin[0]["label"], "THIN_GROUP_SLUG": GROUP_SLUG[thin[0]["group"]]})
    models_by_route = {r["model"]: r for r in routes}
    coop_thin = [c for c in thin if models_by_route[c["b"]]["side"] == "co-op"
                 and models_by_route[c["a"]]["side"] == "openrouter"]
    inside_thin = [c for c in thin if models_by_route[c["b"]]["side"] == "co-op"
                   and models_by_route[c["a"]]["side"] == "co-op"]
    if len(coop_thin) == 1:
        c = coop_thin[0]
        out.update({"THIN_COOP_MODEL": c["label"],
                    "THIN_COOP_TASKS_USED": num(len(c["tasks_used"])),
                    "THIN_COOP_TASKS_TOTAL": num(c["tasks_total"]),
                    "THIN_COOP_SCORE_A": score(c["score_a"]), "THIN_COOP_SCORE_B": score(c["score_b"])})
    if len(inside_thin) == 1:
        c = inside_thin[0]
        out.update({"THIN_INSIDE_MODEL": c["label"],
                    "THIN_INSIDE_TASKS_USED": num(len(c["tasks_used"])),
                    "THIN_INSIDE_TASKS_TOTAL": num(c["tasks_total"]),
                    "THIN_INSIDE_SCORE_A": score(c["score_a"]), "THIN_INSIDE_SCORE_B": score(c["score_b"])})

    # Per group, over the comparisons that are not thin: which model sits at each end, and the
    # first-token and wall-time ranges.
    for g in GROUP_SLUG:
        comps = [c for c in f["comparisons"] if c["group"] == g and not c["thin"]]
        k = GROUP_SLUG[g]
        for field, name in (("cost_ratio", "COST"), ("model_ratio", "TIME")):
            have = [c for c in comps if c[field] is not None]
            if len(have) > 1:
                out[f"{k}_{name}_MIN_MODEL"] = min(have, key=lambda c: c[field])["label"]
                out[f"{k}_{name}_MAX_MODEL"] = max(have, key=lambda c: c[field])["label"]
        for field, name in (("ttft_ratio", "TTFT"), ("wall_ratio", "WALL")):
            vals = [c[field] for c in comps if c[field] is not None]
            if vals:
                out[f"{k}_{name}_MIN"], out[f"{k}_{name}_MAX"] = x(min(vals)), x(max(vals))

    # Co-op route (B) against an OpenRouter route (A): how many cost more per call.
    against = coop_against_openrouter(f)
    counts = coop_cost_counts(f)
    out.update({"COOP_VS_OR": num(counts["total"]), "COOP_DEARER": num(counts["dearer"]),
                "COOP_DEARER_EVERY_ROUND": num(counts["every_round"])})
    same_per_out = sum(1 for c in against if (c["cost_ratio"] > 1) == (c["cost_per_out_ratio"] > 1))

    def cost_lead_at(c: dict[str, Any], theta: float) -> str | None:
        ratio, rounds = c.get("cost_ratio"), c.get("cost_rounds")
        if ratio is None or not rounds or rounds["n"] < 2:
            return None
        return "A" if ratio > theta and rounds["min"] > 1 else "B" if ratio < 1 / theta and rounds["max"] < 1 else None

    cost_band_changed = sum(1 for c in against if cost_lead_at(c, 1.0) != cost_lead_at(c, f["noise_ratio"]))
    out.update({"PER_OUT_SAME_AGAINST": num(same_per_out), "COST_BAND_CHANGED_LEADS": num(cost_band_changed)})
    # Which route leads on each measure (definition `def:lead`), counted over the same comparisons.
    leads = coop_lead_counts(f)
    for measure, key in (("cost", "COST"), ("time", "TIME"), ("ttft", "TTFT"), ("score", "SCORE")):
        out.update({f"LEAD_{key}_OR": count_or_none(leads[measure]["openrouter"]),
                    f"LEAD_{key}_COOP": count_or_none(leads[measure]["co-op"]),
                    f"LEAD_{key}_NEITHER": count_or_none(leads[measure]["neither"])})
    band_ = f["noise_ratio"]

    def led(cs: list[dict[str, Any]], measure: str, side: str | None = None) -> list[dict[str, Any]]:
        return [c for c in cs if (lead(c, measure, band_) if side is None else lead(c, measure, band_) == side)]

    def named(cs: list[dict[str, Any]]) -> str:
        return "; ".join(f"{c['label']}, {comparison_label(c, routes)}" for c in cs) or "none"
    time_coop, ttft_coop = named(led(against, "time", "B")), named(led(against, "ttft", "B"))
    out["LEAD_COOP_TIME_SENTENCE"] = (
        f"The co-op's route led on model time and on first-token time only for {time_coop}." if time_coop == ttft_coop
        else f"The co-op's route led on model time only for {time_coop}, and on first-token time only for {ttft_coop}.")
    coop_scores = leads["score"]["co-op"]
    out["LEAD_SCORE_SENTENCE"] = (
        "On these tasks and graders, the co-op's higher price bought no higher score."
        if coop_scores == 0 and coop_cost_counts(f)["dearer"] == leads["score"]["total"]
        else f"The co-op's route led on mean score in {count_or_none(coop_scores)} of them.")
    out.update({"LEAD_TIME_COOP_LIST": time_coop, "LEAD_TTFT_COOP_LIST": ttft_coop,
                "LEAD_SCORE_ANY": count_or_none(len(led(f["comparisons"], "score"))),
                "LEAD_SCORE_LIST": named(led(f["comparisons"], "score"))})
    # Of the co-op-against-OpenRouter comparisons that are not thin, how many model-time ratios sit
    # inside the noise band either side of parity.
    timed = [c for c in against if not c["thin"] and c["model_ratio"] is not None]
    band = f["noise_ratio"]
    out.update({"TIME_NOISE_N": num(len(timed)),
                "TIME_NOISE_IN": num(sum(1 for c in timed if 1 / band <= c["model_ratio"] <= band))})

    # Model-time ratios that stay on the same side of parity in every segment of the run.
    windows = f["windows"]
    same = 0
    for i, c in enumerate(f["comparisons"]):
        per = [w["comparisons"][i]["model_ratio"] for w in windows]
        if c["model_ratio"] is not None and all(v is not None and (v > 1) == (c["model_ratio"] > 1) for v in per):
            same += 1
    out["WINDOWS_SAME_SIDE"] = num(same)

    # Baskets: for each co-op route set against an OpenRouter route, does the allowance buy fewer
    # baskets on the co-op route?
    per_spend = {b["model"]: b["per_spend"] for b in f["baskets"]}
    pairs = [(per_spend[c["b"]], per_spend[c["a"]]) for c in against if c["b"] in per_spend and c["a"] in per_spend]
    out.update({"BASKET_PAIRS": num(len(pairs)), "BASKET_COOP_FEWER": num(sum(1 for b, a in pairs if b < a))})

    # The failed calls, as a sentence.
    titles = {t["id"]: t["title"] for t in design["tasks"]}
    out["FAILURE_LIST"] = "; ".join(
        f"{x_['set']} on the {x_['route']} route ({len(x_.get('tasks') or [])} "
        f"task{'s' if len(x_.get('tasks') or []) != 1 else ''}, {x_['error']}, "
        f"{num(x_.get('count', 1))} call{'s' if x_.get('count', 1) != 1 else ''})"
        for x_ in fails) or "none"

    # -- what calls paid against the listed price
    paid = f["paid_vs_list"]
    or_paid = [(r, paid[r["model"]]) for r in routes if r["side"] == "openrouter" and r["model"] in paid]
    coop_paid = [(r, paid[r["model"]]) for r in routes if r["side"] == "co-op" and r["model"] in paid]
    lo = min(or_paid, key=lambda p: p[1]["median"])
    hi = max(or_paid, key=lambda p: p[1]["median"])
    held_n = int(f.get("paid_held") or 0)
    out.update({
        "OR_PAID_MIN": x(lo[1]["median"]), "OR_PAID_MIN_ROUTE": f"{lo[0]['set']}, {route_name(lo[0], routes)}",
        "OR_PAID_MAX": x(hi[1]["median"]), "OR_PAID_MAX_ROUTE": f"{hi[0]['set']}, {route_name(hi[0], routes)}",
        "COOP_PAID_AT_LIST": num(sum(1 for _, p in coop_paid if abs(p["median"] - 1) <= design["paid_tolerance"])),
        "COOP_PAID_ROUTES": num(len(coop_paid)),
        "COOP_PAID_CALLS": num(f["paid_calls"]["co-op"]),
        "COOP_PAID_HELD": count_words(held_n, "call"),
        "COOP_PAID_HELD_EXCLUDE": (
            "Calls that read cached input are left out, since a cache discount would lower the ratio, and so "
            f"is {count_words(held_n, 'call')} held for a private report to the co-op ([@sec:limits])."
            if held_n else
            "Calls that read cached input are left out, since a cache discount would lower the ratio."),
        "COOP_PAID_HELD_SENTENCE": (
            f"Leaving out {count_words(held_n, 'call')} held for a private report to the co-op, every co-op call "
            "that read no cached input was billed at its listed price."
            if held_n else
            "Every co-op call that read no cached input was billed at its listed price."),
        "COOP_PAID_HELD_LIMIT": (
            f"One of them concerns {count_words(held_n, 'call')}, which the paid-versus-list comparison "
            "([@sec:paid]) leaves out."
            if held_n else
            "The paid-versus-list comparison ([@sec:paid]) leaves out no held call in this run."),
    })
    # The report says every co-op call it compares paid list price; off-list calls need a held-call note.
    off_list = sum(p["below"] + p["above"] for _, p in coop_paid)
    if off_list and not held_n:
        raise ValueError(f"04_results.md states that every co-op call compared paid list price and that a held call "
                         f"is left out; the facts have {off_list} off list and 0 held: revise the text")
    if off_list:
        raise ValueError(f"04_results.md states that every co-op call compared paid list price; the facts have "
                         f"{off_list} off list: revise the text")

    # -- baskets, per route
    for b in f["baskets"]:
        k = f"BASKET_{slug(b['set'])}_{slug(b['route'])}" + (
            f"_{slug(b['model'].rsplit('/', 1)[1])}" if len([o for o in f["baskets"] if o["set"] == b["set"]
                                                            and o["route"] == b["route"]]) > 1 else "")
        out.update({f"{k}_PER_SPEND": num(b["per_spend"]), f"{k}_COST": usd(b["cost_usd"], 4)})
    if f["baskets"]:
        out["BASKET_SPEND"] = usd(f["baskets"][0]["spend_usd"], 0)
        out["BASKET_ROUTES"] = num(len(f["baskets"]))
    # Whether each route returned reasoning with thinking off and on: this explains the thin comparison.
    for h in f["reasoned"]:
        k = f"REASONED_{slug(h['set'])}_{slug(h['route'])}"
        if len([o for o in f["reasoned"] if o["set"] == h["set"] and o["route"] == h["route"]]) > 1:
            k += f"_{slug(h['model'].rsplit('/', 1)[1])}"
        out.update({f"{k}_OFF": num(h["off"]), f"{k}_OFF_REASONED": num(h["off_reasoned"]),
                    f"{k}_ON": num(h["on"]), f"{k}_ON_REASONED": num(h["on_reasoned"])})

    # Single-turn calls that read cached input despite the per-call session id.
    cached = f["cached"]
    mostly = [c for c in cached if c["calls"] and c["cached"] * 2 > c["calls"]]
    out.update({"CACHED_SINGLE": num(sum(c["cached"] for c in cached)),
                "SINGLE_CALLS": num(sum(c["calls"] for c in cached)),
                "CACHED_MOSTLY_ROUTES": num(len(mostly))})
    for c in cached:
        k = f"CACHE_{slug(c['set'])}_{slug(c['route'])}"
        if len([o for o in cached if o["set"] == c["set"] and o["route"] == c["route"]]) > 1:
            k += f"_{slug(c['model'].rsplit('/', 1)[1])}"
        out.update({f"{k}_CACHED": num(c["cached"]), f"{k}_CALLS": num(c["calls"])})
    # Whether Gemma 4 31B's OpenRouter cost ratio can carry a cache discount follows from its own
    # cached counts: a route that read no cached input must not be described as discounted.
    gemma_tee = next(c for c in cached if c["set"] == "Gemma 4 31B" and c["route"] == study_design.OR_TEE)
    gemma_std = next(c for c in cached if c["set"] == "Gemma 4 31B" and c["route"] == study_design.STANDARD)
    if gemma_tee["cached"] or gemma_std["cached"]:
        out["CACHE_DISCOUNT_NOTE"] = (
            f"Gemma 4 31B's OpenRouter TEE route read cached input on {num(gemma_tee['cached'])} of "
            f"{num(gemma_tee['calls'])} single-turn calls against {num(gemma_std['cached'])} of "
            f"{num(gemma_std['calls'])} on its ordinary route, so that model's cost ratio inside OpenRouter "
            f"({out['OR_TEE_STD_GEMMA_4_31B_COST']}) may partly reflect the discount.")
    else:
        out["CACHE_DISCOUNT_NOTE"] = (
            f"Neither Gemma 4 31B OpenRouter route read cached input, so that model's cost ratio inside "
            f"OpenRouter ({out['OR_TEE_STD_GEMMA_4_31B_COST']}) is not affected by a cache discount.")

    out.update(tables(f, routes))
    out.update(task_cost_table(root, f, routes))
    out.update(sensitivity_tokens(root, f))
    out.update(bootstrap_tokens(f))
    out.update(list_price_tokens(f))
    out.update(provider_tokens(f))
    out.update(pilot_tokens(root))
    return dict(sorted(out.items()))


def task_cost_table(root: Path, f: dict[str, Any], routes: list[dict[str, Any]]) -> dict[str, str]:
    """Per comparison and task, cost per call B ÷ A (ratio of medians), from comparisons.csv, as two
    tables of a few tasks each so they fit the page. A task left out of the comparison's ratios is
    shown in parentheses. Also counts, over the co-op-against-OpenRouter comparisons that are not
    thin, the task ratios that enter a ratio and how many of them are above parity."""
    import csv
    with (root / DATA / "comparisons.csv").open(encoding="utf-8", newline="") as fh:
        cells: dict[tuple[str, str, str], str] = {}
        for r in csv.DictReader(fh):
            key = (r["a"], r["b"], r["task"])
            if key in cells:
                raise ValueError(f"comparisons.csv repeats {key}")
            cells[key] = r["cost_ratio"]
    tasks = f["design"]["tasks"]
    by_model = {r["model"]: r for r in routes}
    half = (len(tasks) + 1) // 2
    out = {}
    for name, part in (("TABLE_TASK_COST_A", tasks[:half]), ("TABLE_TASK_COST_B", tasks[half:])):
        rows = []
        for c in f["comparisons"]:
            row = [c["label"], comparison_label(c, routes)]
            for task in part:
                v = cells.get((c["a"], c["b"], task["id"]))
                text = "—" if not v else x(float(v))
                row.append(text if task["id"] in c["tasks_used"] or text == "—" else f"({text})")
            rows.append(row)
        out[name] = table(["Model", "Comparison (B vs A)", *[t["title"] for t in part]], rows, "ll" + "r" * len(part))
    against = [c for c in f["comparisons"] if not c["thin"] and by_model[c["b"]]["side"] == "co-op"
               and by_model[c["a"]]["side"] == "openrouter"]
    used = [float(cells[(c["a"], c["b"], t)]) for c in against for t in c["tasks_used"] if cells.get((c["a"], c["b"], t))]
    out.update({"TASK_CELLS": num(len(used)), "TASK_CELLS_DEARER": num(sum(1 for v in used if v > 1))})
    return out


def sensitivity_tokens(root: Path, f: dict[str, Any]) -> dict[str, str]:
    """Task-level sensitivity from comparisons.csv: leave-one-task-out cost ratios for the one
    non-thin co-op-against-OpenRouter comparison inside the noise band around parity, and the
    task-level score ties across all non-thin comparisons of that set."""
    import csv
    with (root / DATA / "comparisons.csv").open(encoding="utf-8", newline="") as fh:
        cells = {(r["a"], r["b"], r["task"]): r for r in csv.DictReader(fh)}
    band = f["noise_ratio"]
    non_thin = [c for c in coop_against_openrouter(f) if not c["thin"]]
    near = [c for c in non_thin if 1 / band <= c["cost_ratio"] <= band]
    by_model = {r["model"]: r for r in f["design"]["routes"]}

    def route_label(c: dict[str, Any]) -> str:
        arm = by_model.get(c["b"])
        return route_name(arm, f["design"]["routes"]) if arm else "co-op route"

    ratios: list[float] = []
    loo: list[float] = []
    if near:
        c = near[0]
        ratios = [float(cells[(c["a"], c["b"], t)]["cost_ratio"]) for t in c["tasks_used"]]
        geomean = lambda xs: math.exp(sum(math.log(v) for v in xs) / len(xs))  # noqa: E731
        loo = [geomean(ratios[:i] + ratios[i + 1:]) for i in range(len(ratios))] if len(ratios) > 1 else ratios
    if len(near) == 1:
        c = near[0]
        near_sentence = (f"Among these comparisons, the only non-thin ratio inside the noise band around parity is "
                         f"{c['label']} on the {route_label(c)} ({x(c['cost_ratio'])}): "
                         f"{num(sum(1 for v in ratios if v > 1))} of its {num(len(ratios))} task ratios lie above "
                         f"parity, and leaving out any one task moves the ratio from {x3(min(loo))} to "
                         f"{x3(max(loo))}.")
    elif near:
        parts = "; ".join(f"{c['label']} on the {route_label(c)} ({x(c['cost_ratio'])})" for c in near)
        near_sentence = (f"Among these comparisons, {num(len(near))} non-thin ratios fall inside the noise band "
                         f"around parity: {parts}.")
    else:
        near_sentence = "Among these comparisons, no non-thin cost ratio falls inside the noise band around parity."
    task_ids = [t["id"] for t in f["design"]["tasks"]]
    pairs = ties = 0
    largest = 0.0
    for c_ in non_thin:
        for t in task_ids:
            row = cells[(c_["a"], c_["b"], t)]
            a, b = float(row["score_a"]), float(row["score_b"])
            pairs += 1
            if abs(b - a) < 1e-9:
                ties += 1
            else:
                largest = max(largest, abs(b - a))
    scored = [c for c in f["comparisons"] if c["score_a"] is not None and c["score_b"] is not None]
    gap = max(scored, key=lambda c: abs(c["score_b"] - c["score_a"])) if scored else None
    return {
        "NEAR_PARITY_SENTENCE": near_sentence,
        "NEAR_PARITY_MODEL": near[0]["label"] if near else "—",
        "NEAR_PARITY_COST": x(near[0]["cost_ratio"]) if near else "—",
        "NEAR_PARITY_ABOVE": num(sum(1 for v in ratios if v > 1)) if near else "0",
        "NEAR_PARITY_USED": num(len(ratios)) if near else "0",
        "NEAR_PARITY_LOO_MIN": x3(min(loo)) if loo else "—",
        "NEAR_PARITY_LOO_MAX": x3(max(loo)) if loo else "—",
        "SCORE_COMPARISONS": num(len(non_thin)),
        "SCORE_TASK_PAIRS": num(pairs),
        "SCORE_TASK_TIES": num(ties),
        "SCORE_MAX_TASK_DIFF": f"{largest:.2f}",
        "LARGEST_SCORE_GAP_MODEL": gap["label"] if gap else "—",
        "LARGEST_SCORE_GAP_DIFF": signed(gap["score_b"] - gap["score_a"]) if gap else "—",
        "LARGEST_SCORE_GAP_ABS": f"{abs(gap['score_b'] - gap['score_a']):.2f}" if gap else "—",
    }


def list_price_tokens(f: dict[str, Any]) -> dict[str, str]:
    """Over every co-op-against-OpenRouter comparison: in how many the co-op route's listed input and
    output prices are above the OpenRouter route's headline prices. Also endpoint dispersion on
    OpenRouter routes and the paid-versus-list anchor of single-endpoint routes."""
    price = {r["model"]: r for r in f["prices"]["rows"] if r.get("in") is not None}
    routes = {r["model"]: r for r in f["design"]["routes"]}
    pairs = [(price[c["b"]], price[c["a"]]) for c in f["comparisons"]
             if routes[c["b"]]["side"] == "co-op" and routes[c["a"]]["side"] == "openrouter"
             and c["a"] in price and c["b"] in price]
    # OpenRouter routes served by more than one endpoint: where the median endpoint's input and
    # output prices sit against the headline, and where the median call's payment sits.
    multi = [r for r in price.values() if r["side"] == "openrouter" and (r.get("endpoints") or 0) > 1
             and r.get("median_in") is not None and r.get("median_out") is not None]
    paid = f["paid_vs_list"]
    single = [r for r in price.values() if r["side"] == "openrouter" and r.get("endpoints") == 1]
    tolerance = f["design"]["paid_tolerance"]
    single_at_list = [r for r in single if r["model"] in paid and paid[r["model"]]["below"] == 0
                      and paid[r["model"]]["above"] == 0
                      and abs(paid[r["model"]]["median"] - 1) <= tolerance]
    in_mult = [r["median_in"] / r["in"] for r in multi]
    out_mult = [r["median_out"] / r["out"] for r in multi]
    paid_below_median = sum(
        1 for r in multi if r["model"] in paid
        and paid[r["model"]]["median"] < r["median_in"] / r["in"]
        and paid[r["model"]]["median"] < r["median_out"] / r["out"])
    single_at_list_names = sorted({r["set"] for r in single_at_list if r["route"] == "OpenRouter TEE"})
    other_single_names = sorted({r["set"] for r in single if r["route"] != "OpenRouter TEE"})
    tee_multi = [r for r in price.values() if r["side"] == "openrouter"
                 and r["route"] == "OpenRouter TEE" and (r.get("endpoints") or 0) > 1]
    deepseek = [r for r in price.values() if r["side"] == "openrouter"
                and r["set"] == "DeepSeek V4.1 Flash" and (r.get("endpoints") or 0) > 1
                and r["model"] in paid]
    snapshot = next((r for r in deepseek if re.search(r"-\d{4}$", r["model"])), None)
    plain = next((r for r in deepseek if r is not snapshot), None)

    def names(items: list[str]) -> str:
        if not items:
            return "none"
        return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]

    return {"LIST_PAIRS": num(len(pairs)),
            "LIST_ABOVE_IN": num(sum(1 for b, a in pairs if b["in"] > a["in"])),
            "LIST_ABOVE_OUT": num(sum(1 for b, a in pairs if b["out"] > a["out"])),
            "OR_MULTI_ROUTES": num(len(multi)),
            "OR_MEDIAN_ABOVE_IN": num(sum(1 for r in multi if r["median_in"] > r["in"])),
            "OR_MEDIAN_BELOW_IN": num(sum(1 for r in multi if r["median_in"] < r["in"])),
            "OR_MEDIAN_IN_MULT_MIN": x(min(in_mult)) if in_mult else "—",
            "OR_MEDIAN_IN_MULT_MAX": x(max(in_mult)) if in_mult else "—",
            "OR_MEDIAN_OUT_MULT_MIN": x(min(out_mult)) if out_mult else "—",
            "OR_MEDIAN_OUT_MULT_MAX": x(max(out_mult)) if out_mult else "—",
            "OR_PAID_BELOW_MEDIAN": num(paid_below_median),
            "OR_PAID_DEEPSEEK_PLAIN": x(paid[plain["model"]]["median"]) if plain else "—",
            "OR_PAID_DEEPSEEK_SNAPSHOT": x(paid[snapshot["model"]]["median"]) if snapshot else "—",
            "OR_SINGLE_ENDPOINT_ROUTES": num(len(single)),
            "OR_SINGLE_ENDPOINT_AT_LIST": num(len(single_at_list)),
            "OR_SINGLE_ENDPOINT_TEE_MODELS": names(single_at_list_names),
            "OR_SINGLE_ENDPOINT_OTHER_MODELS": names(other_single_names),
            "OR_TEE_MULTI_MODEL": names(sorted({r["set"] for r in tee_multi})),
            "OR_TEE_MULTI_ENDPOINTS": (num(max((r.get("endpoints") or 0) for r in tee_multi))
                                       if tee_multi else "—")}


def bootstrap_tokens(f: dict[str, Any]) -> dict[str, str]:
    """Summary of the nonparametric bootstrap intervals stored with each comparison."""
    boot = f.get("bootstrap") or {}
    against = [c for c in coop_against_openrouter(f) if not c["thin"]]
    cost = [c.get("cost_ci") for c in against if c.get("cost_ci")]
    time = [c.get("model_ci") for c in against if c.get("model_ci")]
    scores = [c.get("score_ci") for c in against if c.get("score_ci")]
    band = f["noise_ratio"]

    def count_null(ci: dict[str, Any] | None) -> bool:
        return bool(ci and ci.get("low") is not None and ci.get("low") <= 1 <= ci.get("high"))

    def count_outside_band(ci: dict[str, Any] | None) -> bool:
        return bool(ci and ci.get("low") is not None and (ci["low"] > band or ci["high"] < 1 / band))

    rows = []
    for c in f["comparisons"]:
        if c.get("cost_ratio") is None:
            continue
        # Parentheses, not square brackets: the template's math-delimiter repair turns escaped
        # brackets containing "+" into display math, which breaks a table cell's PDF tagging.
        rows.append([c["label"], comparison_label(c, f["design"]["routes"]),
                     f"{x(c['cost_ratio'])} ({ci_ratio(c.get('cost_ci'))})",
                     f"{x(c['model_ratio'])} ({ci_ratio(c.get('model_ci'))})",
                     f"{signed(None if c['score_a'] is None or c['score_b'] is None else c['score_b'] - c['score_a'])}"
                     f" ({ci_signed(c.get('score_ci'))})"])
    return {
        "BOOTSTRAP_REPS": num(boot.get("reps")),
        "BOOTSTRAP_SEED": str(boot.get("seed", "—")),
        "BOOTSTRAP_LEVEL": "95%",
        "BOOTSTRAP_LOW_PCT": "2.5th",
        "BOOTSTRAP_HIGH_PCT": "97.5th",
        "CI_COST_N": num(len(cost)),
        "CI_COST_ABOVE": num(sum(1 for ci in cost if ci["low"] > 1)),
        "CI_COST_BELOW": num(sum(1 for ci in cost if ci["high"] < 1)),
        "CI_COST_INCLUDES": num(sum(1 for ci in cost if count_null(ci))),
        "CI_TIME_N": num(len(time)),
        "CI_TIME_OUTSIDE": num(sum(1 for ci in time if count_outside_band(ci))),
        "CI_TIME_EXCLUDES_PARITY": num(sum(1 for ci in time if ci["low"] > 1 or ci["high"] < 1)),
        "CI_TIME_INCLUDES": num(sum(1 for ci in time if count_null(ci))),
        "CI_SCORE_N": num(len(scores)),
        "CI_SCORE_ZERO": num(sum(1 for ci in scores if ci["low"] <= 0 <= ci["high"])),
        "CI_SCORE_POSITIVE": num(sum(1 for ci in scores if ci["low"] > 0)),
        "CI_SCORE_NEGATIVE": num(sum(1 for ci in scores if ci["high"] < 0)),
        "TABLE_INTERVALS": table(
            ["Model", "Comparison (B vs A)", "Cost per call (95% CI)", "Model time (95% CI)", "Score B − A (95% CI)"],
            rows, "llrrr"),
    }


def provider_tokens(f: dict[str, Any]) -> dict[str, str]:
    """Serving-provider attribution tokens and tables from the facts' providers block."""
    pf = f.get("providers") or {}
    routes = [r for r in pf.get("routes", []) if r.get("attributed_calls")]
    totals = pf.get("totals") or {}
    merge = pf.get("merge") or {}
    design_routes = f["design"]["routes"]
    by_model = {r["model"]: r for r in design_routes}
    routes = sorted(routes, key=lambda r: [x["model"] for x in design_routes].index(r["model"])
                    if r["model"] in by_model else len(design_routes))

    def dist(d: dict[str, Any] | None, key: str = "median", places: int = 2) -> str:
        return "—" if not d or d.get("n") == 0 or d.get(key) is None else f"{d[key]:.{places}f}×"

    def dist_range(d: dict[str, Any] | None, places: int = 2) -> str:
        if not d or d.get("n") == 0 or d.get("min") is None or d.get("max") is None:
            return "—"
        return f"{d['min']:.{places}f}×–{d['max']:.{places}f}×"

    aggregate: dict[str, float] = {}
    total_turns = sum(r.get("turns", 0) for r in routes)
    for r in routes:
        for p in r["providers"]:
            aggregate[p["provider"]] = aggregate.get(p["provider"], 0) + p["turns"]
    top_provider, top_turns = ("—", 0)
    if aggregate:
        top_provider = max(aggregate, key=lambda name: (aggregate[name], name.casefold()))
        top_turns = aggregate[top_provider]
    quant_mix: dict[str, int] = {}
    for r in routes:
        for q, n in (r.get("quantizations") or {}).items():
            quant_mix[q] = quant_mix.get(q, 0) + n
    quant_text = "; ".join(f"{q} {n:,}" for q, n in sorted(quant_mix.items(), key=lambda kv: (-kv[1], kv[0]))) or "—"
    widest = max(routes, key=lambda r: (r["distinct_providers"], r["turns"])) if routes else None
    widest_top = "—"
    if widest:
        ps = sorted(widest["providers"], key=lambda p: (-p["turns"], p["provider"].casefold()))
        widest_top = "; ".join(f"{p['provider']} {pct(p['turn_share'])}" for p in ps[:4])
        if len(ps) > 4:
            widest_top += f"; +{len(ps) - 4} more"
    per_route = [r["distinct_providers"] for r in routes] or [0]
    single_routes = [r for r in routes if r["distinct_providers"] == 1]

    def route_label(r: dict[str, Any]) -> str:
        arm = by_model.get(r["model"])
        return route_name(arm, design_routes) if arm else r["model"]

    unavailable = [r for r in pf.get("routes", []) if not r.get("attributed_calls") and not r.get("ok_calls")]
    unavailable_names = sorted({str(r.get("set") or r.get("model")) for r in unavailable})
    out: dict[str, str] = {
        "ZDR_ROUTE_MODEL": ", ".join(unavailable_names) or "none",
        "ZDR_ROUTE_CALLS": num(sum(x.get("count", 1) for x in f["run"].get("failures", [])
                                   if x.get("side") == "openrouter" and x.get("set") in unavailable_names)),
        "OR_PROV_UNAVAILABLE": num(len(unavailable)),
        "OR_PROV_CALLS": num(totals.get("ok_calls")),
        "OR_PROV_ATTRIBUTED": num(totals.get("attributed_calls")),
        "OR_PROV_UNATTRIBUTED": num(totals.get("unattributed_calls")),
        "OR_PROV_DISTINCT": num(totals.get("distinct_providers")),
        "OR_PROV_TURNS": num(total_turns),
        "OR_PROV_MULTI": num(totals.get("multi_provider_calls")),
        "OR_PROV_FALLBACKS": num(totals.get("fallback_events")),
        "OR_PROV_NONCACHED": num(totals.get("noncached_turns")),
        "OR_PROV_MATCHED": num(totals.get("matched_turns")),
        "OR_PROV_MATCHED_PCT": pct(totals.get("matched_share")),
        "OR_PROV_MATCH_ERROR_MEDIAN_PCT": ("—" if totals.get("match_error_median") is None
                                            else f"{totals['match_error_median'] * 100:.2f}%"),
        "OR_PROV_MATCH_ERROR_MAX_PCT": ("—" if totals.get("match_error_max") is None
                                        else f"{totals['match_error_max'] * 100:.2f}%"),
        "OR_PROV_UNMATCHED": num(totals.get("unmatched_turns")),
        "OR_PROV_UNLISTED": num(totals.get("unlisted_turns")),
        "OR_PROV_ENDPOINT_MEDIAN": dist(totals.get("paid_vs_endpoint_list"), places=3),
        "OR_PROV_ENDPOINT_RANGE": dist_range(totals.get("paid_vs_endpoint_list"), places=3),
        "OR_PROV_HEADLINE_MEDIAN": dist(totals.get("paid_vs_headline")),
        "OR_PROV_HEADLINE_RANGE": dist_range(totals.get("paid_vs_headline")),
        "OR_PROV_ENDPOINT_MULT_MEDIAN": dist(totals.get("endpoint_median_multiple"), "median"),
        "OR_PROV_ENDPOINT_MULT_MIN": dist(totals.get("endpoint_min_multiple"), "min"),
        "OR_PROV_ENDPOINT_MULT_MAX": dist(totals.get("endpoint_max_multiple"), "max"),
        "OR_PROV_MIN_PER_ROUTE": num(min(per_route)),
        "OR_PROV_MAX_PER_ROUTE": num(max(per_route)),
        "OR_PROV_TOP_PROVIDER": top_provider,
        "OR_PROV_TOP_SHARE": pct(top_turns / total_turns if total_turns else None),
        "OR_PROV_SINGLE_ROUTES": num(len(single_routes)),
        "OR_PROV_MULTI_ROUTES_ACTUAL": num(len(routes) - len(single_routes)),
        "OR_PROV_QUANT_MIX": quant_text,
        "OR_ZDR_LISTED_ENDPOINTS": num(totals.get("listed_endpoints")),
        "OR_ZDR_ELIGIBLE_ENDPOINTS": num(totals.get("zdr_endpoints")),
        "OR_ZDR_ELIGIBLE_PCT": pct(totals.get("zdr_eligible_share")),
        "OR_ZDR_LISTED_ROUTE_PROVIDERS": num(totals.get("listed_route_providers")),
        "OR_ZDR_ELIGIBLE_ROUTE_PROVIDERS": num(totals.get("zdr_route_providers")),
        "OR_ZDR_ZERO_ROUTES": num(totals.get("zdr_zero_routes")),
        "OR_PROV_PROXY_GENERATIONS": num(merge.get("proxy_generations")),
        "OR_PROV_MATCHED_RECORDS": num(merge.get("matched_records")),
        "OR_PROV_MISSING_TURNS": num(merge.get("missing_generation_turns")),
        "OR_PROV_COST_MISMATCHES": num(merge.get("cost_mismatch_turns")),
        "OR_PROV_HEADLINE_RANGE_ALL": (dist_range(totals.get("paid_vs_headline"))
                                       if totals.get("paid_vs_headline") else "—"),
    }
    if widest:
        out.update({
            "OR_PROV_WIDEST_MODEL": widest["set"] or widest["model"],
            "OR_PROV_WIDEST_ROUTE": route_label(widest),
            "OR_PROV_WIDEST_N": num(widest["distinct_providers"]),
            "OR_PROV_WIDEST_TOP": widest_top,
            "OR_PROV_WIDEST_TURNS": num(widest["turns"]),
        })
    mix_rows, price_rows = [], []
    for r in routes:
        ps = sorted(r["providers"], key=lambda p: (-p["turns"], p["provider"].casefold()))
        main = "; ".join(f"{p['provider']} {pct(p['turn_share'])}" for p in ps[:3])
        if len(ps) > 3:
            main += f"; +{len(ps) - 3} more"
        quants = "; ".join(f"{q} {n:,}" for q, n in sorted((r.get("quantizations") or {}).items(),
                                                          key=lambda kv: (-kv[1], kv[0]))) or "—"
        mix_rows.append([r["set"] or r["model"], route_label(r), num(r["turns"]), num(r["distinct_providers"]),
                         main, quants])
        price_rows.append([r["set"] or r["model"], route_label(r), dist(r["paid_vs_headline"]),
                           f"{dist(r['endpoint_min_multiple'])}–{dist(r['endpoint_max_multiple'])}",
                           dist(r["paid_vs_endpoint_list"], places=3),
                           f"{num(r['matched_turns'])} of {num(r['noncached_turns'])} ({pct(r['matched_share'])})"])
    out["TABLE_PROVIDER_MIX"] = table(["Model", "Route", "Turns", "Providers", "Main providers", "Quantizations"],
                                       mix_rows, "llrrll")
    out["TABLE_PROVIDER_PRICES"] = table(
        ["Model", "Route", "Paid ÷ headline", "Endpoint list × headline", "Paid ÷ endpoint list", "Matched list price"],
        price_rows, "llrrrr")
    return out


def pilot_route(model: str) -> str:
    """A pilot arm named as the study names its routes; full selectors stay in the pilot's data."""
    if model.startswith("inference-coop/"):
        return "co-op TEE" if model.split("/")[1] == "tinfoil" else "co-op green"
    name = "OpenRouter TEE" if model.endswith(":tee") else "OpenRouter"
    return name + (" (dated snapshot)" if re.search(r"-\d{4}(:tee)?$", model) else "")


def pilot_tokens(root: Path) -> dict[str, str]:
    """The pilot of 2026-12-13, from docs/study/data/pilot.json."""
    pf = json.loads((root / DATA / "pilot.json").read_text(encoding="utf-8"))
    arms = pf["arms"]
    check = pf["coop_spend_check"] or {}
    by_model = {a["model"]: a for a in arms}
    rows = []
    for r in pf["ratios"]:
        coop = next(a for a in arms if a["pair"] == r["pair"] and a["side"] == "co-op")
        orr = by_model[r["a"]]
        rows.append([r["pair"].split(": ", 1)[-1].removesuffix(" in a TEE"), pilot_route(coop["model"]), pilot_route(orr["model"]),
                     x(r["cost_ratio"]), f"{coop['ttft_ms']:,.0f} / {orr['ttft_ms']:,.0f}",
                     f"{coop['tokens_per_s']:.0f} / {orr['tokens_per_s']:.0f}"])
    ratios = [r["cost_ratio"] for r in pf["ratios"]]
    return {
        "PILOT_DATE": pf["started"][:10], "PILOT_START": hhmm(pf["started"]), "PILOT_END": hhmm(pf["finished"]),
        "PILOT_RUNS": num(pf["runs"]), "PILOT_ARMS": num(len(arms)), "PILOT_PROMPT_WORDS": num(pf["prompt_words"]),
        "PILOT_CALLS": num(sum(a["runs"] for a in arms)),
        "PILOT_INPUT_TOKENS": num(round(sorted(a["input_tokens"] for a in arms)[len(arms) // 2])),
        "PILOT_OUTPUT_TOKENS": num(round(sorted(a["output_tokens"] for a in arms)[len(arms) // 2])),
        "PILOT_COST_MIN": x(min(ratios)), "PILOT_COST_MAX": x(max(ratios)),
        "PILOT_METER": usd(check.get("spend_delta"), 5), "PILOT_RECORDED": usd(check.get("recorded"), 5),
        "TABLE_PILOT": table(["Model", "Co-op route", "OpenRouter route", "Cost per call, co-op ÷ OpenRouter",
                              "First token, ms (co-op / OpenRouter)", "Output tokens/s (co-op / OpenRouter)"],
                             rows, "lllrrr"),
    }


def tables(f: dict[str, Any], routes: list[dict[str, Any]]) -> dict[str, str]:
    """The report's tables, each a token."""
    design, run, prices = f["design"], f["run"], f["prices"]
    kinds = (study_design.GREEN, study_design.TEE, study_design.STANDARD, study_design.OR_TEE)

    def cell(set_: str, kind: str) -> str:
        found = [r for r in routes if r["set"] == set_ and r["route"] == kind]
        if not found:
            return "—"
        if kind in (study_design.GREEN, study_design.TEE):
            return UPSTREAM.get(found[0]["model"].split("/")[1], found[0]["model"].split("/")[1])
        return " and ".join(f"`{r['model'].split('/', 2)[2]}`" for r in found)

    out = {"TABLE_ROUTES": table(["Model", *kinds], [[s, *(cell(s, k) for k in kinds)] for s in design["sets"]],
                                 "lllll")}
    out["TABLE_TASKS"] = table(
        ["Task", "Stands for", "Reasoning", "Graded by", "Cap per call"],
        [[t["title"], t["kind"], t["thinking"], t["grader"] or "—", usd(t["max_cost"])] for t in design["tasks"]],
        "llllr")
    comps = f["comparisons"]
    out["TABLE_COST"] = table(
        ["Model", "Comparison (B vs A)", "Cost per call", "Round range", "Per output token", "Tasks"],
        [[c["label"], comparison_label(c, routes), x(c["cost_ratio"]), rng(c["cost_rounds"]), x(c["cost_per_out_ratio"]),
          f"{len(c['tasks_used'])} of {c['tasks_total']}"] for c in comps], "llrrrr")
    band = f["noise_ratio"]
    by_model = {r["model"]: r for r in routes}

    def leader(c: dict[str, Any], measure: str) -> str:
        side = lead(c, measure, band)
        return "—" if side is None else by_model[c["a" if side == "A" else "b"]]["route"]
    out["TABLE_LEADS"] = table(
        ["Model", "Comparison (B vs A)", "Cost", "Model time", "First token", "Score"],
        [[c["label"], comparison_label(c, routes), *(leader(c, m) for m in LEAD_MEASURES)] for c in comps],
        "llllll")
    out["TABLE_SCORES"] = table(
        ["Model", "Comparison (B vs A)", "Score A", "Score B", "Difference", "Round range"],
        [[c["label"], comparison_label(c, routes), score(c["score_a"]), score(c["score_b"]),
          signed(None if c["score_a"] is None or c["score_b"] is None else c["score_b"] - c["score_a"]),
          signed_range(c.get("score_rounds"))] for c in comps], "llrrrr")
    out["TABLE_TIME"] = table(
        ["Model", "Comparison (B vs A)", "Model time", "Round range", "First token", "Round range", "Wall time"],
        [[c["label"], comparison_label(c, routes), x(c["model_ratio"]), rng(c["model_rounds"]), x(c["ttft_ratio"]),
          rng(c.get("ttft_rounds")), x(c["wall_ratio"])] for c in comps], "llrrrrr")
    out["TABLE_PRICES"] = table(
        ["Model", "Route", "Input", "Output", "Endpoint median, input", "Endpoint median, output"],
        [[r["set"], route_name(r, routes), usd(r["in"], 3), usd(r["out"], 3), usd(r["median_in"], 3),
          usd(r["median_out"], 3)]
         for r in prices["rows"]], "llrrrr")
    paid = f["paid_vs_list"]
    out["TABLE_PAID"] = table(
        ["Model", "Route", "Paid ÷ list, median", "Range", "Below list", "Above list"],
        [[r["set"], route_name(r, routes), x(paid[r["model"]]["median"]),
          f"{paid[r['model']]['min']:.2f}–{paid[r['model']]['max']:.2f}",
          num(paid[r["model"]]["below"]), num(paid[r["model"]]["above"])] for r in routes if r["model"] in paid],
        "llrrrr")
    out["TABLE_BASKETS"] = table(
        ["Model", "Route", "Basket cost", "Model time (s)", "Mean score", "Baskets per allowance"],
        [[b["set"], route_name(b, f["baskets"]), usd(b["cost_usd"], 4), f"{b['model_s']:.0f}", score(b["score"]),
          num(b["per_spend"])] for b in f["baskets"]], "llrrrr")
    out["TABLE_CACHE"] = table(
        ["Model", "Route", "Single-turn calls", "Read cached input"],
        [[c["set"], route_name(c, routes), num(c["calls"]), num(c["cached"])] for c in f["cached"] if c["cached"]],
        "llrr")
    meter = run["meter_segments"]
    out["TABLE_METER"] = table(
        ["Segment", "Window (UTC)", "Meter rise", "Recorded", "Meter ÷ recorded"],
        [[str(i + 1), f"{hhmm(s['started'])}–{hhmm(s['finished'])}", usd(m["meter"], 4), usd(m["recorded"], 4),
          f"{m['meter'] / m['recorded']:.4f}×"] for i, (s, m) in enumerate(zip(run["segments"], meter))], "lrrrr")
    windows = f["windows"]
    out["TABLE_WINDOWS"] = table(
        ["Model", "Comparison (B vs A)", *[w["window"][11:] for w in windows]],
        [[c["label"], comparison_label(c, routes), *[x(w["comparisons"][i]["model_ratio"]) for w in windows]]
         for i, c in enumerate(f["comparisons"])], "ll" + "r" * len(windows))
    out["TABLE_ROUTE_IDS"] = table(
        ["Model", "Route", "omp selector"],
        [[r["set"], r["route"], f"`{r['model']}`"] for r in routes], "lll")
    return out


# ---- the typed-number scan -----------------------------------------------------------------


def designations() -> list[str]:
    """Names that carry digits of their own, longest first, taken from the study module."""
    names = set(study_design.SETS)
    for arm in study_design.ARMS:
        names.add(arm.model)
        names.add(arm.model.split("/", 1)[1])
        names.add(arm.model.rsplit("/", 1)[1])
    names.update(t.id for t in study_design.TASKS)
    return sorted((n for n in names if re.search(r"\d", n)), key=len, reverse=True)


_PRE = (
    re.compile(r"^```.*?^```", re.S | re.M),  # fenced blocks
    re.compile(r"<!--.*?-->", re.S),  # comments
    re.compile(r"`[^`\n]*`"),  # code spans
    TOKEN_RE,  # tokens
)
# Display math, then inline math. Notation may use single digits (a subscript, a fraction's one);
# a decimal or a number of two or more digits inside math is data and must be a token.
MATH = (re.compile(r"^\$\$.*?^\$\$", re.S | re.M), re.compile(r"\$[^$\n]+\$"))
MATH_NUMBER = re.compile(r"\d+\.\d+|\d{2,}")
_STRIP = (
    *MATH,
    re.compile(r"\[@[^\]]*\]|@(?:fig|sec|tbl|eq|def|prop)[\w:-]*"),  # citations and cross-references
    re.compile(r"\{[#.][^}]*\}"),  # attributes and labels
    re.compile(r"\]\([^)]*\)"),  # link and image targets
    re.compile(r"https?://\S+"),  # bare addresses
)


def sections(root: Path) -> list[Path]:
    return sorted(p for p in (root / MANUSCRIPT).glob("*.md") if p.name not in NOT_SECTIONS)


def hydrated_abstract(root: Path) -> list[str]:
    """The abstract as plain paragraphs, its tokens filled in and its heading and citations dropped:
    the text the archive's README and its DOI record carry, so neither types a number."""
    text = (root / MANUSCRIPT / "00_abstract.md").read_text(encoding="utf-8")
    text = re.sub(r"^#.*$", "", text, flags=re.M)
    known = tokens(root)
    text = TOKEN_RE.sub(lambda m: known[m.group(1)], text)
    text = re.sub(r"\s*\[@[^\]]+\]", "", text)
    return [" ".join(p.split()) for p in re.split(r"\n\s*\n", text) if p.strip()]


def changelog(root: Path) -> Path:
    """The report's changelog: ``CHANGELOG.md`` in a published archive, ``docs/release/CHANGELOG.md`` here."""
    top = root / "CHANGELOG.md"
    return top if top.is_file() else root / "docs" / "release" / "CHANGELOG.md"


def alt_texts(root: Path) -> dict[str, str]:
    """The figures' alt text, by label, and the cover's under ``cover``: text the PDF carries as tags."""
    path = root / MANUSCRIPT / "figure_alt.json"
    alts = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    if (root / MANUSCRIPT / "config.yaml").is_file():
        try:
            alts["cover"] = config_field(root, "alt")
        except KeyError:  # no cover configured
            pass
    return alts


def scan(root: Path) -> list[str]:
    """Every digit typed into a section's prose or a figure's alt text, with where it is."""
    names = designations()
    failures = []
    for label, alt in alt_texts(root).items():
        text = alt
        for name in names:
            text = re.sub(r"\s+".join(map(re.escape, name.split())), " ", text)
        if re.search(r"\d", text):
            failures.append(f"alt text of {label}: typed digit: {alt.strip()[:100]}")
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))  # noqa: E731
    for path in sections(root):
        text = path.read_text(encoding="utf-8")
        for pattern in _PRE:
            text = pattern.sub(blank, text)
        for pattern in MATH:
            for m in pattern.finditer(text):
                if MATH_NUMBER.search(m.group(0)):
                    n = text.count("\n", 0, m.start()) + 1
                    failures.append(f"{path.relative_to(root)}:{n}: typed number in math: {m.group(0).strip()[:100]}")
        for pattern in _STRIP:
            text = pattern.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
        for name in names:  # a name may wrap across lines in the source
            text = re.sub(r"\s+".join(map(re.escape, name.split())),
                          lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
        for n, line in enumerate(text.splitlines(), 1):
            for m in re.finditer(r"\d", line):
                original = path.read_text(encoding="utf-8").splitlines()[n - 1]
                failures.append(f"{path.relative_to(root)}:{n}: typed digit in prose: {original.strip()[:100]}")
                break
    return failures


def unknown_tokens(root: Path) -> list[str]:
    """Tokens a section uses that the token map does not define."""
    known = tokens(root)
    out = []
    for path in sections(root):
        for name in sorted(set(TOKEN_RE.findall(path.read_text(encoding="utf-8")))):
            if name not in known:
                out.append(f"{path.relative_to(root)}: unknown token {{{{{name}}}}}")
    return out


def config_field(root: Path, key: str) -> str:
    """One quoted scalar of config.yaml, read without a YAML library (the file keeps them literal)."""
    config = (root / MANUSCRIPT / "config.yaml").read_text(encoding="utf-8")
    m = re.search(rf'^\s*(?:-\s+)?{re.escape(key)}:\s*"([^"]*)"', config, re.M)
    if m is None:
        raise KeyError(f"config.yaml has no quoted {key}")
    return m.group(1)


def cff_field(root: Path, key: str) -> str | None:
    cff = root / "CITATION.cff"
    if not cff.is_file():
        return None
    m = re.search(rf'^{re.escape(key)}:\s*"?([^"\n]*)"?\s*$', cff.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else None


def config_version(root: Path) -> list[str]:
    """config.yaml's version fields must equal VERSION (the template reads config literally), and
    CITATION.cff must agree with both: its version with VERSION, and any DOI it gives with the
    DOI in config.yaml, the one place the report's DOI is set."""
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    config = (root / MANUSCRIPT / "config.yaml").read_text(encoding="utf-8")
    found = re.findall(r'^\s*(?:version|intended_version):\s*"([^"]*)"', config, re.M)
    out = [f"config.yaml says version {v!r}; VERSION says {version!r}" for v in found if v != version]
    try:
        dated = datetime.strptime(config_field(root, "date"), "%B %d, %Y").strftime("%Y.%m.%d")
    except (KeyError, ValueError):
        dated = None
    if dated != version:
        out.append(f"config.yaml paper.date must be VERSION's date written as Month D, YYYY; VERSION says {version!r}")
    cff_version = cff_field(root, "version")
    if cff_version is not None and cff_version != version:
        out.append(f"CITATION.cff says version {cff_version!r}; VERSION says {version!r}")
    cff_doi, doi = cff_field(root, "doi"), config_field(root, "doi")
    if cff_doi is not None and cff_doi != doi:
        out.append(f"CITATION.cff gives DOI {cff_doi!r}; config.yaml gives {doi!r}")
    return out


DOI = re.compile(r"^10\.\d{4,9}/\S+$")
GITHUB = re.compile(r"^https://github\.com/([\w.-]+/[\w.-]+)$")


def release_problems(root: Path) -> list[str]:
    """What a published archive needs beyond a passing check: a DOI, the public repository, a
    license and a changelog entry for this version. An unreleased tree fails only this profile."""
    out = []
    log, version = changelog(root), (root / "VERSION").read_text(encoding="utf-8").strip()
    if not log.is_file():
        out.append(f"no changelog at {log.relative_to(root)}")
    elif not re.search(rf"^## {re.escape(version)}\s*$", log.read_text(encoding="utf-8"), re.M):
        out.append(f"{log.relative_to(root)} has no entry headed ## {version}")
    doi, url, slug = (config_field(root, k) for k in ("doi", "repository_url", "github_repository"))
    if not DOI.match(doi):
        out.append(f"config.yaml publication.doi is {doi!r}, not a DOI")
    m = GITHUB.match(url)
    if not m:
        out.append(f"config.yaml publication.repository_url is {url!r}, not a GitHub repository address")
    elif slug != m.group(1):
        out.append(f"config.yaml publication.github_repository is {slug!r}; repository_url names {m.group(1)!r}")
    if not (root / "LICENSE").is_file():
        out.append("no LICENSE for the code")
    content = f"LICENSE-{config_field(root, 'license')}.md"
    if not (root / content).is_file():
        out.append(f"no {content} for the report's text, figures and data")
    if cff_field(root, "doi") != doi:
        out.append("CITATION.cff does not give the report's DOI")
    return out


# ---- the stamp -----------------------------------------------------------------------------


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_files(root: Path) -> list[Path]:
    files = {p for g in SOURCE_GLOBS for p in root.glob(g) if p.is_file() and "__pycache__" not in p.parts}
    files.update(root / f for f in SOURCE_FILES)
    return sorted(files)


def sources_digest(root: Path) -> str:
    h = hashlib.sha256()
    for path in source_files(root):
        h.update(path.relative_to(root).as_posix().encode() + b"\0" + _sha(path).encode() + b"\n")
    return h.hexdigest()


def stamp(root: Path, template_commit: str) -> dict[str, Any]:
    record = {"pdf": _sha(root / PDF), "sources": sources_digest(root), "template_commit": template_commit}
    (root / STAMP).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def check_stamp(root: Path) -> list[str]:
    if not (root / STAMP).is_file() or not (root / PDF).is_file():
        return [f"no rendered PDF and stamp at {PDF} and {STAMP}; run scripts/report/build.py"]
    record = json.loads((root / STAMP).read_text(encoding="utf-8"))
    out = []
    if record.get("pdf") != _sha(root / PDF):
        out.append(f"{PDF} is not the PDF the stamp records")
    if record.get("sources") != sources_digest(root):
        out.append(f"{PDF} is older than its sources; rerun scripts/report/build.py")
    return out


def check(root: Path, *, rendered: bool = True) -> list[str]:
    out = scan(root) + unknown_tokens(root) + config_version(root)
    if rendered:
        out += check_stamp(root)
    return out


def main(argv: list[str] | None = None) -> int:
    import argparse
    import sys

    p = argparse.ArgumentParser(prog="icoop manuscript", description=__doc__.splitlines()[0])
    p.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--tokens", action="store_true", help="print the token map as JSON")
    g.add_argument("--check", action="store_true", help="scan, tokens, version and the PDF stamp")
    g.add_argument("--check-sources", action="store_true", help="as --check, without the PDF stamp")
    g.add_argument("--stamp", metavar="TEMPLATE_COMMIT", help="record the PDF and source digests")
    p.add_argument("--release", action="store_true",
                   help="with --check: also require the DOI, the public repository and a LICENSE")
    a = p.parse_args(argv)
    if a.release and not a.check:
        p.error("--release goes with --check")
    root = Path(a.root).resolve()
    if a.tokens:
        print(json.dumps(tokens(root), indent=2, ensure_ascii=False))
        return 0
    if a.stamp:
        print(json.dumps(stamp(root, a.stamp), indent=2))
        return 0
    failures = check(root, rendered=a.check) + (release_problems(root) if a.release else [])
    for f in failures:
        print(f"FAIL  {f}", file=sys.stderr)
    if not failures:
        print(f"manuscript: {len(sections(root))} sections, no typed digits, every token known"
              + (", PDF current" if a.check else "") + (", release metadata complete" if a.release else ""))
    return 1 if failures else 0
