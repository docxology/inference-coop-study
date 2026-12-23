#!/usr/bin/env python3
"""Draw the report's figures from the study's tracked aggregates in ``docs/study/data/``.

Run with an interpreter that has matplotlib (``scripts/report/build.py`` uses the
template's). Writes PNGs to ``output/figures/``: the figures the report places, and
``cover_results.png``, the title page's summary of every comparison in the study and its pilot. Every mark is a value in
``facts.json`` or ``comparisons.csv``; nothing is simulated or typed here, and the
noise band is the facts file's own threshold.

Color carries one job per figure. Identity: two categorical hues, co-op and
OpenRouter, validated as a pair for color vision deficiency; orange sits below 3:1
on white, so every mark is also named by a label, a legend or a table. Enclave
routes add a diamond marker, and a dated OpenRouter snapshot is drawn hollow, so no
identity rests on color alone. Polarity: the per-task heatmap uses a blue-red
diverging ramp with a gray midpoint at parity, and prints each value in its cell in ink or
white, whichever contrasts more. Each arm of the ramp passes the ordinal checks (one hue,
monotone lightness, visible steps) except light-end contrast, by design: a cell near parity
should look near neutral, and its printed value carries it. The poles pass the color-vision
checks as a pair. Every figure has a table with the same values in the report.
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
import textwrap
from pathlib import Path

import matplotlib
import matplotlib.transforms  # noqa: F401  (blended transforms for row labels)

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import NullLocator  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from icoop.manuscript import (  # noqa: E402  (the report's own rule and counts, for the cover)
    LEAD_MEASURES, coop_against_openrouter, coop_cost_counts, coop_lead_counts, lead)
DATA = ROOT / "docs" / "study" / "data"
FACTS = DATA / "facts.json"
COMPARISONS = DATA / "comparisons.csv"
OUT = ROOT / "output" / "figures"

INK, MUTED, GRID, BASELINE, BAND, SURFACE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#f2f2f2", "#ffffff"
SIDE = {"co-op": "#257de0", "openrouter": "#f47230"}
SIDE_NAME = {"co-op": "Inference Cooperative", "openrouter": "OpenRouter"}
# Diverging blue-red through a gray midpoint, equal steps per arm (reference palette ramps).
DIVERGING = LinearSegmentedColormap.from_list(
    "parity", ["#1757ac", "#519ced", "#b6d5f8", "#efefef", "#f6b9b9", "#ec4647", "#a32021"])
LABEL_BOX = {"facecolor": "#ffffff", "edgecolor": "none", "pad": 0.4, "alpha": 0.8}
HEAT_LIMIT = 3.0  # the heatmap's color saturates at 2**±3, an eighth or eight times; the cell text does not

plt.rcParams.update({
    "font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": BASELINE, "axes.labelcolor": MUTED,
    "axes.titlecolor": INK, "axes.titlesize": 8, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.color": MUTED, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "savefig.dpi": 220, "hatch.color": "#8c8c8c", "hatch.linewidth": 0.4,
})


def facts() -> dict:
    return json.loads(FACTS.read_text(encoding="utf-8"))


def save(fig: plt.Figure, name: str, dpi: int | None = None) -> None:
    fig.savefig(OUT / name, metadata={"Software": None}, facecolor=SURFACE, dpi=dpi or "figure")
    plt.close(fig)


def luminance(rgb) -> float:
    """WCAG relative luminance of an sRGB color with channels in 0..1."""
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb[:3]]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def text_on(face) -> str:
    """Ink or white, whichever has the higher contrast on `face`."""
    bg = luminance(face)
    ink = luminance(tuple(int(INK[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    return SURFACE if (1.05 / (bg + 0.05)) > ((bg + 0.05) / (ink + 0.05)) else INK


def times(v: float) -> str:
    return f"{v:g}×"


def times_short(v: float) -> str:
    """A ratio label for a narrow axis: quarters and halves as fractions."""
    return {0.25: "¼×", 0.5: "½×"}.get(v, times(v))


def log_ticks(ax: plt.Axes, axis: str, lo: float, hi: float, candidates: tuple[float, ...], fmt=times) -> None:
    shown = [t for t in candidates if lo <= t <= hi]
    if axis == "x":
        ax.set_xticks(shown, [fmt(t) for t in shown])
        ax.xaxis.set_minor_locator(NullLocator())
    else:
        ax.set_yticks(shown, [fmt(t) for t in shown])
        ax.yaxis.set_minor_locator(NullLocator())


# ---- routes ---------------------------------------------------------------------------------

def twins(route: dict, routes: list[dict]) -> bool:
    return sum(1 for r in routes if r["set"] == route["set"] and r["route"] == route["route"]) > 1


def snapshot(route: dict) -> bool:
    """A dated OpenRouter snapshot: the selector ends in four digits, before any variant suffix."""
    return bool(re.search(r"-\d{4}(:[a-z]+)?$", route["model"]))


def route_label(route: dict, routes: list[dict]) -> str:
    """The route kind; where one model has two routes of that kind, which one."""
    if twins(route, routes):
        return route["route"] + (" (dated snapshot)" if snapshot(route) else " (plain id)")
    return route["route"]


def style(route: dict) -> dict:
    """Marker for a route: color by provider, diamond for an enclave route, hollow for a dated snapshot."""
    color = SIDE[route["side"]]
    return {"marker": "D" if "TEE" in route["route"] else "o", "edgecolors": color,
            "facecolors": SURFACE if snapshot(route) else color, "linewidths": 1.3}


def legend_handles(routes: list[dict]) -> list[Line2D]:
    """One entry per marker style the figure draws, in a fixed order, so no entry names a style
    that is absent and every style drawn is named."""
    def h(color: str, marker: str, hollow: bool, label: str) -> Line2D:
        return Line2D([], [], linestyle="none", marker=marker, markersize=5.5, markeredgewidth=1.3,
                      markeredgecolor=color, markerfacecolor=SURFACE if hollow else color, label=label)
    drawn = {(r["side"], "TEE" in r["route"], snapshot(r)) for r in routes}
    order = [(("co-op", False, False), "co-op green"), (("co-op", True, False), "co-op TEE"),
             (("openrouter", False, False), "OpenRouter"), (("openrouter", True, False), "OpenRouter TEE"),
             (("openrouter", False, True), "OpenRouter, dated snapshot"),
             (("openrouter", True, True), "OpenRouter TEE, dated snapshot")]
    return [h(SIDE[side], "D" if tee else "o", hollow, label) for (side, tee, hollow), label in order
            if (side, tee, hollow) in drawn]


def stacked(values: list[float], gap: float = 0.24, near: float = 0.05) -> list[float]:
    """Vertical offsets for markers on one row: values within `near` of each other on a log scale
    share a stack centered on the row, so no marker hides another."""
    offsets = [0.0] * len(values)
    order = sorted(range(len(values)), key=lambda i: values[i])
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and abs(math.log(values[order[j + 1]] / values[order[i]])) < near:
            j += 1
        k = j - i + 1
        for rank, idx in enumerate(order[i:j + 1]):
            offsets[idx] = (rank - (k - 1) / 2) * gap
        i = j + 1
    return offsets


# ---- label placement --------------------------------------------------------------------------

def place_labels(ax: plt.Axes, points: list[tuple[float, float, str]], avoid: tuple = ()) -> None:
    """Name each point beside it, trying right, left, above and below in turn, and taking the first
    spot that overlaps no other label, point or artist in `avoid` and stays inside the axes."""
    fig = ax.figure
    renderer = fig.canvas.get_renderer()
    taken = [tuple(a.get_window_extent(renderer).extents) for a in avoid]
    for x, y, _ in points:
        px, py = ax.transData.transform((x, y))
        taken.append((px - 4, py - 4, px + 4, py + 4))
    frame = ax.get_window_extent(renderer)
    offsets = ((6, 0, "left", "center"), (-6, 0, "right", "center"), (0, 7, "center", "bottom"),
               (0, -7, "center", "top"), (6, 7, "left", "bottom"), (-6, -7, "right", "top"))
    for x, y, text in points:
        for dx, dy, ha, va in offsets:
            t = ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                            fontsize=6.8, color=INK, zorder=5, bbox=LABEL_BOX)
            box = t.get_window_extent(renderer)
            inside = frame.x0 <= box.x0 and box.x1 <= frame.x1 and frame.y0 <= box.y0 and box.y1 <= frame.y1
            clear = all(box.x1 < a or box.x0 > c or box.y1 < b or box.y0 > d for a, b, c, d in taken)
            if inside and clear:
                taken.append((box.x0, box.y0, box.x1, box.y1))
                break
            t.remove()
        else:  # nowhere clear: keep the first spot rather than drop the name
            t = ax.annotate(text, (x, y), xytext=offsets[0][:2], textcoords="offset points", ha="left",
                            va="center", fontsize=6.8, color=INK, zorder=5, bbox=LABEL_BOX)


# ---- figures ------------------------------------------------------------------------------------

def fig_tradeoff(f: dict) -> None:
    """One panel per comparison group: cost per call (up) against model time (right), both B ÷ A on
    log axes, with each ratio's round-by-round range and the noise band on time shaded."""
    comps = [c for c in f["comparisons"] if c["cost_ratio"] and c["model_ratio"]]
    routes = f["design"]["routes"]
    by_model = {r["model"]: r for r in routes}
    groups = list(dict.fromkeys(c["group"] for c in comps))
    band = f["noise_ratio"]
    xs = [v for c in comps for v in (c["model_ratio"], *(c["model_rounds"][k] for k in ("min", "max")))]
    ys = [v for c in comps for v in (c["cost_ratio"], *(c["cost_rounds"][k] for k in ("min", "max")))]
    xlo, xhi = min(xs + [1 / band]) / 1.3, max(xs + [band]) * 1.3
    ylo, yhi = min(ys + [1.0]) / 1.3, max(ys + [1.0]) * 1.3
    ncols = 2
    nrows = math.ceil((len(groups) + 1) / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(6.7, 2.55 * nrows + 0.3), sharex=True, sharey=True,
                             squeeze=False)
    flat = [ax for row in axes for ax in row]
    for ax in flat:
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(xlo, xhi)
        ax.set_ylim(ylo, yhi)
        ax.axvspan(1 / band, band, color=BAND, zorder=0, linewidth=0)
        ax.axhline(1, color=BASELINE, linewidth=0.8, zorder=1)
        ax.axvline(1, color=BASELINE, linewidth=0.8, zorder=1)
        ax.grid(color=GRID, linewidth=0.5, zorder=0)
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(True)
        log_ticks(ax, "x", xlo, xhi, (0.25, 0.5, 1, 2, 4, 8))
        log_ticks(ax, "y", ylo, yhi, (0.5, 1, 2, 4, 8))
        ax.tick_params(labelsize=6.8)
    for ax, g in zip(flat, groups):
        rows = [c for c in comps if c["group"] == g]
        ax.set_title(textwrap.fill(g, 46), fontsize=7.2, loc="left", pad=4)
        points = []
        for c in rows:
            b = by_model[c["b"]]
            color = SIDE[b["side"]]
            mr, cr = c["model_rounds"], c["cost_rounds"]
            ax.plot([mr["min"], mr["max"]], [c["cost_ratio"]] * 2, color=color, alpha=0.35, linewidth=1.6,
                    solid_capstyle="round", zorder=2)
            ax.plot([c["model_ratio"]] * 2, [cr["min"], cr["max"]], color=color, alpha=0.35, linewidth=1.6,
                    solid_capstyle="round", zorder=2)
            ax.scatter([c["model_ratio"]], [c["cost_ratio"]], s=30, zorder=4, linewidths=1.3, edgecolors=color,
                       facecolors=SURFACE if c["thin"] else color, marker="D" if "TEE" in b["route"] else "o")
            a = by_model[c["a"]]
            name = c["label"] + (" (snapshot)" if twins(a, routes) and snapshot(a) else "")
            points.append((c["model_ratio"], c["cost_ratio"], name + (" (thin)" if c["thin"] else "")))
        # The corners say how this group's route B fared against its route A, by name.
        b_name = by_model[rows[0]["b"]]["route"]  # the panel title names route A
        k = {"fontsize": 6.0, "color": MUTED, "transform": ax.transAxes, "style": "italic", "zorder": 3}
        corners = [ax.text(0.02, 0.98, f"{b_name} dearer, faster", ha="left", va="top", **k),
                   ax.text(0.98, 0.98, f"{b_name} dearer, slower", ha="right", va="top", **k),
                   ax.text(0.02, 0.02, f"{b_name} cheaper, faster", ha="left", va="bottom", **k),
                   ax.text(0.98, 0.02, f"{b_name} cheaper, slower", ha="right", va="bottom", **k)]
        fig.canvas.draw()
        place_labels(ax, points, avoid=tuple(corners))
    # The spare panel is the key.
    key = flat[len(groups)]
    for ax in flat[len(groups) + 1:]:
        ax.set_visible(False)
    key.set_title("How to read a panel", fontsize=7.2, loc="left", pad=4)
    key.grid(False)
    key.tick_params(labelleft=False)  # its x labels stay: they are the right column's only ones
    k = {"fontsize": 6.8, "color": MUTED, "transform": key.transAxes}
    key.text(0.03, 0.97, "B dearer, faster", ha="left", va="top", **k)
    key.text(0.97, 0.97, "B dearer, slower", ha="right", va="top", **k)
    key.text(0.03, 0.03, "B cheaper, faster", ha="left", va="bottom", **k)
    key.text(0.97, 0.03, "B cheaper, slower", ha="right", va="bottom", **k)
    key.legend(handles=[
        Line2D([], [], linestyle="none", marker="o", markersize=5.5, color=SIDE["co-op"], label="B is a co-op route"),
        Line2D([], [], linestyle="none", marker="o", markersize=5.5, color=SIDE["openrouter"],
               label="B is an OpenRouter route"),
        Line2D([], [], linestyle="none", marker="D", markersize=5, color=MUTED, label="B is an enclave (TEE) route"),
        Line2D([], [], linestyle="none", marker="o", markersize=5.5, markerfacecolor=SURFACE,
               markeredgecolor=MUTED, label="thin comparison"),
        Line2D([], [], color=MUTED, alpha=0.5, linewidth=1.6, label="range over rounds"),
        Patch(facecolor=BAND, edgecolor=BASELINE, linewidth=0.5, label="model time within the noise band")],
        loc="center", frameon=True, facecolor=SURFACE, edgecolor=GRID, fontsize=6.5, ncol=1)
    for ax in axes[-1]:
        ax.set_xlabel("model time, B ÷ A")
    for row in axes:
        row[0].set_ylabel("cost per call, B ÷ A")
    fig.tight_layout(h_pad=1.4, w_pad=0.8)
    save(fig, "fig_tradeoff.png")


def fig_task_cost(f: dict) -> None:
    """Cost per call, B ÷ A, for every comparison and task: one cell each, colored by the ratio on a
    log scale centered at parity, with the value printed in the cell."""
    with COMPARISONS.open(encoding="utf-8", newline="") as fh:
        cells = {(r["a"], r["b"], r["task"]): float(r["cost_ratio"]) for r in csv.DictReader(fh) if r["cost_ratio"]}
    tasks = f["design"]["tasks"]
    routes = f["design"]["routes"]
    by_model = {r["model"]: r for r in routes}
    comps = f["comparisons"]
    groups = list(dict.fromkeys(c["group"] for c in comps))
    n_rows = len(comps) + len(groups)
    fig = plt.figure(figsize=(6.7, 0.235 * n_rows + 1.8))
    ax = fig.add_axes((0.30, 0.205, 0.69, 0.705))
    ax.set_xlim(-0.5, len(tasks) - 0.5)
    ax.set_ylim(n_rows - 0.5, -0.5)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks(range(len(tasks)), [textwrap.fill(t["title"], 13) for t in tasks], fontsize=6.5, color=INK)
    ax.xaxis.tick_top()
    y = 0
    ticks, labels = [], []
    for g in groups:
        # A group's name runs from the figure's left edge across its own empty row.
        ax.annotate(g, (0.01, y), xycoords=(fig.transFigure, ax.transData), ha="left", va="center",
                    fontsize=6.6, fontweight="bold", color=INK, annotation_clip=False)
        y += 1
        for c in [c for c in comps if c["group"] == g]:
            a = by_model[c["a"]]
            name = c["label"] + (" (snapshot)" if twins(a, routes) and snapshot(a) else "")
            ticks.append(y)
            labels.append(name + (" (thin)" if c["thin"] else ""))
            for i, t in enumerate(tasks):
                v = cells.get((c["a"], c["b"], t["id"]))
                if v is None:
                    ax.text(i, y, "—", ha="center", va="center", fontsize=6.6, color=MUTED)
                    continue
                level = max(-HEAT_LIMIT, min(HEAT_LIMIT, math.log2(v)))
                face = DIVERGING((level + HEAT_LIMIT) / (2 * HEAT_LIMIT))
                excluded = t["id"] not in c["tasks_used"]
                ax.add_patch(plt.Rectangle((i - 0.5, y - 0.5), 1, 1, facecolor=face, edgecolor=SURFACE,
                                           linewidth=1.2, hatch="//" if excluded else None, zorder=1))
                text = f"{v:.2f}×"
                ax.text(i, y, f"({text})" if excluded else text, ha="center", va="center", fontsize=6.6,
                        color=text_on(face), zorder=3)
            y += 1
    ax.set_yticks(ticks, labels, fontsize=6.5)
    # Color scale.
    cax = fig.add_axes((0.30, 0.115, 0.69, 0.022))
    steps = [i / 100 for i in range(-300, 301)]
    cax.imshow([[s for s in steps]], aspect="auto", cmap=DIVERGING, vmin=-HEAT_LIMIT, vmax=HEAT_LIMIT,
               extent=(-HEAT_LIMIT, HEAT_LIMIT, 0, 1))
    cax.set_yticks([])
    for side in ("left", "top", "right"):
        cax.spines[side].set_visible(False)
    limit = int(HEAT_LIMIT)
    scale = [times(2 ** k) for k in range(-limit, limit + 1)]
    scale[0], scale[-1] = "≤" + scale[0], "≥" + scale[-1]  # the color saturates there; the cell text does not
    cax.set_xticks(range(-limit, limit + 1), scale, fontsize=6.6)
    ends = cax.get_xticklabels()
    ends[0].set_horizontalalignment("left")  # the scale's end labels stay inside the figure
    ends[-1].set_horizontalalignment("right")
    cax.set_xlabel("cost per call, B ÷ A: blue, B cheaper; red, B dearer\n"
                   "hatched and in parentheses: a task left out of the comparison's ratio", fontsize=6.6,
                   labelpad=3, linespacing=1.35)
    save(fig, "fig_task_cost.png")


def fig_prices(f: dict) -> None:
    """List prices per million tokens, input and output, for every route: one row per model, one marker
    per route, with OpenRouter's median across a model's endpoints as a small tick where it has more
    than one."""
    rows = [r for r in f["prices"]["rows"] if r.get("in") is not None]
    routes = f["design"]["routes"]
    sets = [s for s in f["design"]["sets"] if any(r["set"] == s for r in rows)]
    fig, axes = plt.subplots(1, 2, figsize=(6.7, 0.36 * len(sets) + 1.35), sharey=True)
    for ax, (key, median, title) in zip(axes, (("in", "median_in", "input"), ("out", "median_out", "output"))):
        vals = [r[key] for r in rows] + [r[median] for r in rows if r.get(median)]
        lo, hi = min(vals) / 1.6, max(vals) * 1.6
        ax.set_xscale("log")
        ax.set_xlim(lo, hi)
        ax.grid(axis="x", color=GRID, linewidth=0.5, zorder=0)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        log_ticks(ax, "x", lo, hi, (0.03, 0.1, 0.3, 1, 3, 10, 30), fmt=lambda v: f"${v:g}")
        ax.set_xlabel(f"US dollars per million {title} tokens")
        ax.set_title(f"{title.capitalize()} price", fontsize=7.6)
        for y, s in enumerate(sets):
            mine = [r for r in rows if r["set"] == s]
            xs = [r[key] for r in mine]
            ax.plot([min(xs), max(xs)], [y, y], color=BASELINE, linewidth=1, zorder=1)
            # Routes at about one price (a snapshot and its :tee variant) stack, centered on the row.
            for r, dy in zip(mine, stacked(xs)):
                ax.scatter([r[key]], [y + dy], s=26, zorder=3, **style(r))
                if r.get(median) and (r.get("endpoints") or 0) > 1:
                    ax.plot([r[median]] * 2, [y + dy - 0.16, y + dy + 0.16], color=SIDE["openrouter"],
                            linewidth=1.3, zorder=2)
    axes[0].set_yticks(range(len(sets)), sets)
    axes[0].set_ylim(len(sets) - 0.35, -0.65)
    handles = legend_handles([r for r in routes if any(p["model"] == r["model"] for p in rows)]) + [
        Line2D([], [], color=SIDE["openrouter"], linestyle="none", marker="|", markersize=8, markeredgewidth=1.3,
               label="OpenRouter, median across endpoints")]
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=6.4)
    save(fig, "fig_prices.png")


def fig_paid_vs_list(f: dict) -> None:
    """Per route, what the median call paid as a multiple of the route's listed price, with its range;
    the routes for one model sit together."""
    routes = [r for r in f["design"]["routes"] if r["model"] in f["paid_vs_list"]]
    sets = [s for s in f["design"]["sets"] if any(r["set"] == s for r in routes)]
    vals = [v for r in routes for v in (f["paid_vs_list"][r["model"]]["min"], f["paid_vs_list"][r["model"]]["max"])]
    lo, hi = min(vals + [1.0]) / 1.6, max(vals + [1.0]) * 1.6
    n = len(routes) + len(sets)
    fig, ax = plt.subplots(figsize=(6.7, 0.17 * n + 1.2))
    y, ticks, labels = 0.0, [], []
    for s in sets:
        ax.annotate(s, (0, y), xycoords=("axes fraction", "data"), xytext=(-4, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=6.6, fontweight="bold", color=INK, annotation_clip=False)
        y += 0.85
        for r in [r for r in routes if r["set"] == s]:
            p = f["paid_vs_list"][r["model"]]
            color = SIDE[r["side"]]
            ax.plot([p["min"], p["max"]], [y, y], color=color, linewidth=1.8, alpha=0.35, solid_capstyle="round",
                    zorder=2)
            ax.scatter([p["median"]], [y], s=24, zorder=3, **style(r))
            ticks.append(y)
            labels.append(route_label(r, routes))
            y += 0.85
        y += 0.35
    ax.set_yticks(ticks, labels, fontsize=6.5)
    ax.set_ylim(y - 0.4, -0.6)
    ax.set_xscale("log")
    ax.set_xlim(lo, hi)
    ax.axvline(1, color=MUTED, linewidth=0.9, zorder=1)
    ax.grid(axis="x", color=GRID, linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    log_ticks(ax, "x", lo, hi, (0.01, 0.03, 0.1, 0.3, 1, 3, 10))
    ax.set_xlabel("paid ÷ listed price for the same tokens (dot: median; bar: every call compared)")
    fig.tight_layout(rect=(0.08, 0, 1, 0.93))
    fig.legend(handles=legend_handles(routes), loc="upper center", bbox_to_anchor=(0.55, 1.0), ncol=3,
               frameon=False, fontsize=6.6, handletextpad=0.3, columnspacing=1.2)
    save(fig, "fig_paid_vs_list.png")


def fig_baskets(f: dict) -> None:
    """Per model, how many baskets (one call of each task) the same spend buys on each route, on one
    log axis; a line spans the model's routes."""
    baskets = f["baskets"]
    sets = [s for s in f["design"]["sets"] if any(b["set"] == s for b in baskets)]
    vals = [b["per_spend"] for b in baskets]
    lo, hi = min(vals) / 1.8, max(vals) * 1.8
    fig, ax = plt.subplots(figsize=(6.7, 0.34 * len(sets) + 1.2))
    for y, s in enumerate(sets):
        mine = [b for b in baskets if b["set"] == s]
        xs = [b["per_spend"] for b in mine]
        ax.plot([min(xs), max(xs)], [y, y], color=BASELINE, linewidth=1.2, zorder=1)
        for b, dy in zip(mine, stacked(xs)):
            ax.scatter([b["per_spend"]], [y + dy], s=34, zorder=3, **style(b))
    ax.set_yticks(range(len(sets)), sets)
    ax.set_ylim(len(sets) - 0.35, -0.65)
    ax.set_xscale("log")
    ax.set_xlim(lo, hi)
    ax.grid(axis="x", color=GRID, linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    log_ticks(ax, "x", lo, hi, (30, 100, 300, 1000, 3000, 10000, 30000), fmt=lambda v: f"{v:,.0f}")
    ax.set_xlabel(f"baskets (one call of each task) that ${baskets[0]['spend_usd']:g} buys; further right buys more")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.legend(handles=legend_handles(baskets), loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=3,
               frameon=False, fontsize=6.6)
    save(fig, "fig_baskets.png")


def or_route_rows(f: dict) -> tuple[list[dict], dict[str, dict], list[dict]]:
    """OpenRouter provider-attribution routes in design order with their arm records."""
    design_routes = f["design"]["routes"]
    order = {r["model"]: i for i, r in enumerate(design_routes)}
    by_model = {r["model"]: r for r in design_routes}
    rows = [r for r in (f.get("providers") or {}).get("routes", []) if r.get("attributed_calls")]
    rows.sort(key=lambda r: order.get(r["model"], len(order)))
    return rows, by_model, design_routes


def or_row_label(row: dict, by_model: dict[str, dict], design_routes: list[dict]) -> str:
    arm = by_model.get(row["model"])
    return f"{row.get('set') or row['model']} — {route_label(arm, design_routes) if arm else row['model']}"


def fig_providers(f: dict) -> None:
    """Share of each OpenRouter route's attributed turns served by each provider."""
    rows, by_model, design_routes = or_route_rows(f)
    totals: dict[str, int] = {}
    for row in rows:
        for p in row["providers"]:
            totals[p["provider"]] = totals.get(p["provider"], 0) + p["turns"]
    named = sorted(totals, key=lambda n: (-totals[n], n.casefold()))[:9]
    palette = ["#4E79A7", "#F28E2B", "#59A14F", "#E15759", "#B07AA1", "#76B7B2", "#EDC948", "#9C755F", "#FF9DA7"]
    colors = {name: palette[i % len(palette)] for i, name in enumerate(named)}
    other_color = "#c4c4c4"
    fig, ax = plt.subplots(figsize=(6.7, 0.42 * len(rows) + 1.75))
    for y, row in enumerate(rows):
        providers = sorted(row["providers"], key=lambda p: (-p["turns"], p["provider"].casefold()))
        x = 0.0
        other = sum(p["turn_share"] or 0 for p in providers if p["provider"] not in colors)
        for p in providers:
            if p["provider"] not in colors:
                continue
            share = p["turn_share"] or 0
            if share <= 0:
                continue
            color = colors[p["provider"]]
            ax.barh(y, share, left=x, height=0.72, color=color, edgecolor=SURFACE, linewidth=0.6, zorder=2)
            if share >= 0.165:
                ax.text(x + share / 2, y, f"{p['provider']} {share * 100:.0f}%", ha="center", va="center",
                        fontsize=6.0, color=text_on(tuple(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))),
                        zorder=4)
            x += share
        if other > 0:
            ax.barh(y, other, left=x, height=0.72, color=other_color, edgecolor=SURFACE, linewidth=0.6, zorder=2)
            if other >= 0.10:
                ax.text(x + other / 2, y, f"other {other * 100:.0f}%", ha="center", va="center", fontsize=6.0,
                        color=INK, zorder=4)
    ax.set_yticks(range(len(rows)), [or_row_label(r, by_model, design_routes) for r in rows], fontsize=6.5)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)
    ax.set_title("OpenRouter serving providers: share of recorded turns", fontsize=7.6)
    ax.set_xlabel(f"share of attributed assistant turns\n({sum(r['turns'] for r in rows):,} turns across "
                  f"{sum(r['attributed_calls'] for r in rows):,} calls; {len(totals)} providers)", fontsize=7.2)
    handles = [Patch(facecolor=colors[name], edgecolor="none", label=name) for name in named]
    if any(p["provider"] not in colors for row in rows for p in row["providers"]):
        handles.append(Patch(facecolor=other_color, edgecolor="none", label="other providers"))
    fig.tight_layout(rect=(0, 0.19, 1, 0.97))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.01), ncol=3, frameon=False,
               fontsize=6.2, handlelength=1.0, columnspacing=1.0, handletextpad=0.4)
    save(fig, "fig_providers.png")


def fig_endpoint_prices(f: dict) -> None:
    """Per OpenRouter route: what calls paid against the route headline and the listed endpoint
    prices for the same tokens, and against the serving provider's listed endpoint price."""
    rows, by_model, design_routes = or_route_rows(f)
    rows = [r for r in rows if r.get("noncached_turns")]
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(6.7, 0.42 * len(rows) + 1.8), sharey=True,
                                     gridspec_kw={"width_ratios": [1.25, 1.0]})
    left_vals, right_vals = [], []
    for y, row in enumerate(rows):
        lo = (row.get("endpoint_min_multiple") or {}).get("median")
        hi = (row.get("endpoint_max_multiple") or {}).get("median")
        med = (row.get("endpoint_median_multiple") or {}).get("median")
        paid = (row.get("paid_vs_headline") or {}).get("median")
        if lo and hi:
            ax_l.plot([lo, hi], [y, y], color="#9a9a9a", linewidth=2.4, alpha=0.42, solid_capstyle="round",
                      zorder=2)
            left_vals += [lo, hi]
        if med:
            ax_l.plot([med, med], [y - 0.21, y + 0.21], color=SIDE["openrouter"], linewidth=1.4, zorder=3)
        if paid:
            arm = by_model.get(row["model"], {"side": "openrouter", "route": "OpenRouter", "model": row["model"]})
            ax_l.scatter([paid], [y], s=28, zorder=4, **style(arm))
            left_vals.append(paid)
        d = row.get("paid_vs_endpoint_list") or {}
        if d.get("median") is not None:
            ax_r.plot([d["min"], d["max"]], [y, y], color=SIDE["openrouter"], linewidth=2.0, alpha=0.35,
                      solid_capstyle="round", zorder=2)
            ax_r.scatter([d["median"]], [y], s=26, zorder=4, **style(by_model.get(row["model"], {
                "side": "openrouter", "route": "OpenRouter", "model": row["model"]})))
            right_vals += [v for v in (d["min"], d["max"], d["median"]) if v is not None]
    labels = [or_row_label(r, by_model, design_routes) for r in rows]
    ax_l.set_yticks(range(len(rows)), labels, fontsize=6.5)
    ax_l.set_ylim(len(rows) - 0.4, -0.6)
    ax_l.tick_params(axis="y", length=0)
    ax_l.set_xscale("log")
    lo = min(left_vals + [1.0]) / 1.35
    hi = max(left_vals + [1.0]) * 1.35
    ax_l.set_xlim(lo, hi)
    ax_l.axvline(1, color=MUTED, linewidth=0.9, zorder=1)
    ax_l.grid(axis="x", color=GRID, linewidth=0.5, zorder=0)
    ax_l.set_axisbelow(True)
    log_ticks(ax_l, "x", lo, hi, (0.25, 0.5, 1, 2, 4, 8, 16))
    ax_l.set_xlabel("multiple of route headline price")
    ax_l.set_title("Paid vs headline and listed endpoints", fontsize=7.4)
    ax_r.axvline(1, color=MUTED, linewidth=0.9, zorder=1)
    ax_r.grid(axis="x", color=GRID, linewidth=0.5, zorder=0)
    ax_r.set_axisbelow(True)
    if right_vals:
        span = max(abs(min(right_vals) - 1), abs(max(right_vals) - 1), 0.005) * 1.25
        ax_r.set_xlim(1 - span, 1 + span)
        ticks = [1 - span, 1, 1 + span]
        ax_r.set_xticks(ticks, [f"{t:.3f}×" for t in ticks], fontsize=6.5)
    else:
        ax_r.set_xlim(0.995, 1.005)
        ax_r.set_xticks([0.995, 1.0, 1.005], ["0.995×", "1.000×", "1.005×"], fontsize=6.5)
    ax_r.set_xlabel("paid ÷ endpoint list price")
    matched = sum(r["matched_turns"] for r in rows)
    noncached = sum(r["noncached_turns"] for r in rows)
    ax_r.set_title(f"Paid vs serving endpoint list\nmatched on {matched:,} of {noncached:,} turns",
                   fontsize=7.2)
    fig.legend(handles=[
        Line2D([], [], color="#9a9a9a", linewidth=2.4, alpha=0.6, label="listed endpoint range"),
        Line2D([], [], color=SIDE["openrouter"], marker="|", linestyle="none", markersize=8, markeredgewidth=1.4,
               label="median listed endpoint"),
        Line2D([], [], linestyle="none", marker="o", markersize=5.5, color=SIDE["openrouter"],
               label="median call paid ÷ headline"),
    ], loc="lower center", bbox_to_anchor=(0.5, 0.005), ncol=3, frameon=False, fontsize=6.0, handletextpad=0.4,
        columnspacing=1.0)
    fig.tight_layout(rect=(0, 0.085, 1, 0.95), w_pad=2.2)
    save(fig, "fig_endpoint_prices.png")


def fig_intervals(f: dict) -> None:
    """Forest plot of every comparison's cost and model-time ratios with the round range and the
    nonparametric bootstrap 95% interval."""
    comps = [c for c in f["comparisons"] if c.get("cost_ratio") is not None and c.get("model_ratio") is not None]
    routes = f["design"]["routes"]
    by_model = {r["model"]: r for r in routes}
    band = f["noise_ratio"]
    fig, (ax_cost, ax_time) = plt.subplots(1, 2, figsize=(6.7, 0.36 * len(comps) + 1.75), sharey=True)
    cost_vals, time_vals = [], []
    for y, c in enumerate(comps):
        side_b = by_model[c["b"]]["side"]
        color = SIDE[side_b]
        for ax, field_ratio, rounds_key, ci_key, vals in (
            (ax_cost, "cost_ratio", "cost_rounds", "cost_ci", cost_vals),
            (ax_time, "model_ratio", "model_rounds", "model_ci", time_vals),
        ):
            ratio = c.get(field_ratio)
            if ratio is None:
                continue
            rounds = c.get(rounds_key)
            if rounds:
                ax.plot([rounds["min"], rounds["max"]], [y, y], color="#9a9a9a", linewidth=2.0, alpha=0.45,
                        solid_capstyle="round", zorder=2)
                vals += [rounds["min"], rounds["max"]]
            ci = c.get(ci_key)
            if ci and ci.get("low") is not None:
                ax.plot([ci["low"], ci["high"]], [y, y], color=INK, linewidth=1.25, zorder=3)
                vals += [ci["low"], ci["high"]]
            ax.scatter([ratio], [y], s=26, zorder=4, **style(by_model[c["b"]]))
            vals.append(ratio)
    labels = []
    for c in comps:
        group = c["group"]
        short = ("green vs OR" if "green route" in group else
                 "TEE vs OR TEE" if "OpenRouter TEE route" in group else
                 "TEE vs OR" if "Co-op TEE route" in group else
                 "co-op TEE vs green" if "Inside the co-op" in group else "OR TEE vs ordinary")
        labels.append(f"{c['label']} — {short}")
    ax_cost.set_yticks(range(len(comps)), labels, fontsize=6.4)
    ax_cost.set_ylim(len(comps) - 0.4, -0.6)
    ax_cost.tick_params(axis="y", length=0)
    for ax, vals, title in ((ax_cost, cost_vals, "Cost per call, B ÷ A"),
                            (ax_time, time_vals, "Model time, B ÷ A")):
        ax.set_xscale("log")
        lo = min(vals + [1 / band if ax is ax_time else 1.0]) / 1.35
        hi = max(vals + [band if ax is ax_time else 1.0]) * 1.35
        ax.set_xlim(lo, hi)
        ax.axvline(1, color=MUTED, linewidth=0.9, zorder=1)
        if ax is ax_time:
            ax.axvspan(1 / band, band, color=BAND, zorder=0, linewidth=0)
        ax.grid(axis="x", color=GRID, linewidth=0.5, zorder=0)
        ax.set_axisbelow(True)
        log_ticks(ax, "x", lo, hi, (0.5, 1, 2, 4) if ax is ax_cost else (0.25, 1, 4, 16))
        ax.set_xlabel("ratio B ÷ A")
        ax.set_title(title, fontsize=7.6)
    handles = [
        Line2D([], [], linestyle="none", marker="o", markersize=5.5, color=SIDE["co-op"], label="B is a co-op route"),
        Line2D([], [], linestyle="none", marker="o", markersize=5.5, color=SIDE["openrouter"],
               label="B is an OpenRouter route"),
        Line2D([], [], color=INK, linewidth=1.25, label="95% bootstrap interval over rounds"),
        Line2D([], [], color="#9a9a9a", linewidth=2.0, alpha=0.6, label="range over rounds"),
        Patch(facecolor=BAND, edgecolor=BASELINE, linewidth=0.5, label="model time within the noise band"),
    ]
    fig.tight_layout(rect=(0, 0.075, 1, 1), w_pad=1.4)
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.005), ncol=3, frameon=False,
               fontsize=6.1, handletextpad=0.4, columnspacing=1.0)
    save(fig, "fig_intervals.png")


# ---- the cover ------------------------------------------------------------------------------------

def run_dates(run: dict) -> str:
    days = sorted({s[k][:10] for s in run["segments"] for k in ("started", "finished")})
    return days[0] if len(days) == 1 else f"{days[0]} to {days[-1]}"


NEITHER = "#c4c4c4"  # a bar no route leads on: light enough to recede, dark enough to read on the tints
WHISKER = "#4a4a4a"
COVER_MEASURES = (  # (measure, column title, log axis): the title says which way is better
    ("cost", "Cheaper per call", True), ("time", "Faster model time", True),
    ("ttft", "Sooner first token", True), ("score", "Higher mean score", False))


def lead_value(c: dict, measure: str) -> tuple[float | None, tuple[float, float] | None]:
    """A comparison's value on the cover's axis, where right is always route A's side: the ratio B ÷ A
    for cost and time, and A's score less B's for the score; with its range across rounds."""
    field_, rounds_field, _ = LEAD_MEASURES[measure]
    rounds = c.get(rounds_field)
    if field_ is None:
        if c["score_a"] is None or c["score_b"] is None:
            return None, None
        return c["score_a"] - c["score_b"], (rounds and rounds["n"] > 1 and (-rounds["max"], -rounds["min"])) or None
    return c.get(field_), (rounds and rounds["n"] > 1 and (rounds["min"], rounds["max"])) or None


def magnitude_ticks(ax: plt.Axes, log: bool, reach: float) -> None:
    """Ticks that read the same on both sides of parity: how many times, or how much, one side is better."""
    if log:
        ticks = [t for t in (0.25, 1, 4) if 1 / reach <= t <= reach]
        ax.set_xticks(ticks, ["1×" if t == 1 else times_short(max(t, 1 / t)).replace("¼", "4").replace("½", "2")
                              if t >= 1 else times(1 / t) for t in ticks])
        ax.xaxis.set_minor_locator(NullLocator())
    else:
        step = 0.2 if reach > 0.25 else 0.1
        ticks = [k * step for k in range(-int(reach / step), int(reach / step) + 1)]
        ax.set_xticks(ticks, ["0" if abs(t) < 1e-9 else f"{abs(t):.1f}" for t in ticks])


def fig_cover(f: dict) -> None:
    """The cover: which service led, measure by measure, in every comparison of the study and its pilot.
    One row per comparison of two routes for the same model, four aligned columns (cost per call,
    model time, first-token time, mean score). Each bar runs from parity toward the route that did
    better, so a bar on the right means route A (OpenRouter, or the ordinary route) did better; it is
    colored by the provider of the route that leads (definition `def:lead`), gray where neither leads,
    with the range across rounds as a whisker. Above each column, a tally counts the leads among the
    comparisons of a co-op route with OpenRouter's, with the same function as the report's tokens."""
    pilot = json.loads((DATA / "pilot.json").read_text(encoding="utf-8"))
    routes = f["design"]["routes"]
    by_model = {r["model"]: r for r in routes}
    comps, band, run = f["comparisons"], f["noise_ratio"], f["run"]
    against = coop_against_openrouter(f)
    inside = [c for c in comps if c not in against]
    tally, cost_counts = coop_lead_counts(f), coop_cost_counts(f)

    # The pilot's comparisons: the co-op arm of each pair against the OpenRouter arm it was set beside.
    arms = {a["model"]: a for a in pilot["arms"]}
    pilot_rows = []
    for p in pilot["ratios"]:
        b = next(a["model"] for a in pilot["arms"] if a["pair"] == p["pair"] and a["side"] == "co-op")
        name = p["pair"].split(": ", 1)[-1]
        if name.endswith(" in a TEE"):
            name = name.removesuffix(" in a TEE") + ", TEE vs :tee"
        elif sum(1 for q in pilot["ratios"] if q["pair"] == p["pair"]) > 1:
            name += " (snapshot)" if snapshot({"model": p["a"]}) else " (plain id)"
        ttft = (arms[b]["ttft_ms"] / arms[p["a"]]["ttft_ms"]) if arms[b].get("ttft_ms") and arms[p["a"]].get("ttft_ms") else None
        pilot_rows.append({"label": name, "a": p["a"], "b": b, "cost_ratio": p["cost_ratio"], "ttft_ratio": ttft,
                           "model_ratio": None, "score_a": None, "score_b": None})
    pilot_calls = sum(a["runs"] for a in pilot["arms"])

    def name_of(c: dict) -> str:
        a = by_model.get(c["a"])
        snap = a is not None and twins(a, routes) and snapshot(a)
        return c["label"] + (" (snapshot)" if snap else "") + (" (thin)" if c.get("thin") else "")

    # Rows top to bottom: (kind, item, block). Blocks name what the two sides of a bar are.
    rows: list[tuple[str, object, str]] = []
    for g in dict.fromkeys(c["group"] for c in against):
        rows.append(("head", g, "services"))
        rows += [("comp", c, "services") for c in against if c["group"] == g]
    rows.append(("head", f"Pilot, {pilot['started'][:10]}: one prompt, {pilot['runs']} runs per route, "
                          "no rounds, so no lead", "services"))
    rows += [("pilot", p, "services") for p in pilot_rows]
    rows.append(("sides", "Inside one service", "inside"))
    for g in dict.fromkeys(c["group"] for c in inside):
        rows.append(("head", g, "inside"))
        rows += [("comp", c, "inside") for c in inside if c["group"] == g]
    n = len(rows)
    ys = {i: n - 1 - i for i in range(n)}

    fig = plt.figure(figsize=(6.4, 5.8))
    top, bottom = 0.735, 0.085
    gs = fig.add_gridspec(1, 4, width_ratios=(1.06, 0.98, 0.98, 1.0), left=0.262, right=0.988, top=top,
                          bottom=bottom, wspace=0.1)
    axes = [fig.add_subplot(gs[0, i]) for i in range(4)]

    # Axis reach: symmetric about parity, so each side of a column has the same width.
    def reach_of(measure: str, log: bool) -> float:
        vals = []
        for kind, c, _ in rows:
            if kind not in ("comp", "pilot"):
                continue
            v, rr = lead_value(c, measure)
            vals += [w for w in ([v] + list(rr or ())) if w is not None]
            if measure in ("time", "ttft"):
                vals.append(band)
        if log:
            return max(max(max(w, 1 / w) for w in vals) * 1.25, 2.2)
        return max(abs(w) for w in vals) * 1.15

    # Block extents: runs of rows that carry bars, for gridlines, parity lines, tints and the band.
    blocks, start = [], None
    for i, (kind, _, blk) in enumerate(rows + [("head", "", "")]):
        if kind in ("comp", "pilot") and start is None:
            start = i
        elif kind not in ("comp", "pilot") and start is not None:
            blocks.append((ys[i - 1] - 0.5, ys[start] + 0.5, rows[start][2]))
            start = None

    label_at = matplotlib.transforms.blended_transform_factory(axes[0].transAxes, axes[0].transData)
    head_at = matplotlib.transforms.blended_transform_factory(fig.transFigure, axes[0].transData)
    for ax, (measure, title, log) in zip(axes, COVER_MEASURES):
        reach = reach_of(measure, log)
        parity = 1.0 if log else 0.0
        lo, hi = (1 / reach, reach) if log else (-reach, reach)
        if log:
            ax.set_xscale("log")
        ax.set_xlim(lo, hi)
        ax.set_ylim(-0.6, n - 0.4)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.tick_params(labelsize=6.2, length=2.2, pad=1.5)
        magnitude_ticks(ax, log, reach)
        for y0, y1, blk in blocks:
            if blk == "services":  # the two sides of a column are the two services: tint them
                ax.fill_betweenx([y0, y1], lo, parity, color=SIDE["co-op"], alpha=0.07, linewidth=0, zorder=0)
                ax.fill_betweenx([y0, y1], parity, hi, color=SIDE["openrouter"], alpha=0.07, linewidth=0, zorder=0)
            if measure in ("time", "ttft"):
                ax.fill_betweenx([y0, y1], 1 / band, band, color=BAND, linewidth=0, zorder=0.5)
            ax.vlines([t for t in ax.get_xticks() if lo < t < hi], y0, y1, color=GRID, linewidth=0.5, zorder=0.6)
            ax.vlines(parity, y0, y1, color=MUTED, linewidth=0.8, zorder=1)
        for i, (kind, item, blk) in enumerate(rows):
            if kind in ("head", "sides") and i:
                ax.axhline(ys[i] + 0.5, color=BASELINE, linewidth=0.5, zorder=1)
        # Which service each half belongs to, named at its outer edge.
        k = {"fontsize": 6.0, "color": INK, "va": "bottom", "zorder": 6, "transform": ax.transAxes}
        ax.text(0.0, 1.006, "← co-op", ha="left", **k)
        ax.text(1.0, 1.006, "OpenRouter →", ha="right", **k)

        # The tally: of the co-op-against-OpenRouter comparisons, how many each service led.
        box = ax.get_position()
        tax = fig.add_axes((box.x0, top + 0.034, box.width, 0.026))
        t = tally[measure]
        total = t["total"]
        left = 0.0
        for count, face in ((t["co-op"], SIDE["co-op"]), (t["neither"], NEITHER), (t["openrouter"], SIDE["openrouter"])):
            if count:
                tax.barh(0, count, left=left, height=1, color=face, edgecolor=SURFACE, linewidth=1.0)
                tax.text(left + count / 2, 0, str(count), ha="center", va="center", fontsize=6.2,
                         color=text_on(matplotlib.colors.to_rgb(face)), fontweight="bold")
                left += count
        tax.set_xlim(0, total)
        tax.set_ylim(-0.5, 0.5)
        tax.axis("off")
        fig.text(box.x0, top + 0.068, title, ha="left", va="bottom", fontsize=7.0, fontweight="bold", color=INK)

    fig.text(0.012, top + 0.068, "Who led", ha="left", va="bottom", fontsize=7.0, color=INK, fontweight="bold")
    fig.text(0.012, top + 0.036, f"of the {tally['cost']['total']} comparisons with\nOpenRouter, counted as\n"
             "co-op · neither · OpenRouter", ha="left", va="center", fontsize=5.9, color=MUTED, linespacing=1.25)

    # Rows.
    for i, (kind, item, blk) in enumerate(rows):
        y = ys[i]
        if kind == "head":
            fig.text(0.012, y, textwrap.shorten(str(item), 112, placeholder="…"), transform=head_at, ha="left",
                     va="center", fontsize=6.5, fontweight="bold", color=INK, zorder=6)
            continue
        if kind == "sides":
            fig.text(0.012, y, str(item), transform=head_at, ha="left", va="center", fontsize=6.5,
                     fontweight="bold", color=INK, zorder=6)
            continue
        c = item
        axes[0].text(-0.025, y, name_of(c) if kind == "comp" else c["label"], transform=label_at, ha="right",
                     va="center", fontsize=6.3, color=INK)
        for ax, (measure, _, log) in zip(axes, COVER_MEASURES):
            v, rr = lead_value(c, measure)
            if v is None:
                continue
            parity = 1.0 if log else 0.0
            side = lead(c, measure, band) if kind == "comp" else None
            face = NEITHER if side is None else SIDE[by_model[c["a" if side == "A" else "b"]]["side"]]
            thin = bool(c.get("thin")) and measure != "score"  # a score covers every task, thin or not
            ax.barh(y, v - parity, left=parity, height=0.58, color=SURFACE if thin else face, edgecolor=face,
                    linewidth=1.0 if thin else 0, zorder=3)
            if rr:
                ax.plot(rr, [y, y], color=WHISKER, linewidth=0.7, zorder=4, solid_capstyle="butt")
                ax.plot(rr, [y, y], linestyle="none", marker="|", markersize=3.2, markeredgewidth=0.7, color=WHISKER,
                        zorder=4)
            if measure == "cost" and blk == "services":  # how many times dearer, at the bar's far end
                far = max([v, *(rr or ())])
                ax.text(far * 1.1, y, f"{max(v, 1 / v):.1f}×", ha="left", va="center", fontsize=5.6, color=MUTED,
                        zorder=5)

    # Directions inside one service, named on its own heading row.
    sides_y = next(ys[i] for i, (kind, _, _) in enumerate(rows) if kind == "sides")
    for ax, (measure, _, log) in zip(axes, COVER_MEASURES):
        parity = 1.0 if log else 0.0
        at = matplotlib.transforms.blended_transform_factory(ax.transAxes, ax.transData)
        k = {"fontsize": 6.0, "color": INK, "va": "center", "transform": at, "zorder": 6}
        ax.text(0.0, sides_y, "← enclave", ha="left", **k)
        ax.text(1.0, sides_y, "ordinary →", ha="right", **k)

    pilot_ys = [ys[i] for i, (kind, _, _) in enumerate(rows) if kind == "pilot"]
    for ax, note in ((axes[1], "not timed\nin the pilot"), (axes[3], "not scored\nin the pilot")):
        ax.text(0.5, sum(pilot_ys) / len(pilot_ys), note, transform=matplotlib.transforms.blended_transform_factory(
                ax.transAxes, ax.transData), ha="center", va="center", fontsize=6.0, color=MUTED, style="italic",
                zorder=6, bbox={"facecolor": SURFACE, "edgecolor": "none", "pad": 1.2, "alpha": 0.85})

    # Headline and subtitle, counted with the report's own functions.
    t = tally
    fig.text(0.012, 0.992, f"OpenRouter was cheaper per call in {cost_counts['dearer']} of {cost_counts['total']} "
             f"same-model comparisons, and in every round in {t['cost']['openrouter']}.\n"
             f"Its first token came sooner in {t['ttft']['openrouter']}; neither service led on model time in "
             f"{t['time']['neither']} or on mean score in {t['score']['neither']}.",
             ha="left", va="top", fontsize=7.6, fontweight="bold", color=INK, linespacing=1.3)
    fig.text(0.012, 0.945, textwrap.fill(
             f"Every comparison in the study ({run['calls']:,} calls, {run_dates(run)}: {len(routes)} routes, "
             f"{len(f['design']['sets'])} models, {len(f['design']['tasks'])} tasks, {run['rounds']} rounds) and "
             f"its pilot ({pilot_calls} calls). A bar runs from parity toward the route that did better; a route "
             "leads when it was better overall and in every round, with a time ratio beyond the noise band."
             + (f" The tallies count {', '.join(c['label'] for c in against if c.get('thin'))}, whose cost and "
                "time ratios rest on fewer than half the tasks both routes completed."
                if any(c.get("thin") for c in against) else ""), 140),
             ha="left", va="top", fontsize=6.3, color=MUTED, linespacing=1.35)

    handles = [Patch(facecolor=SIDE["co-op"], label="co-op route led"),
               Patch(facecolor=SIDE["openrouter"], label="OpenRouter route led"),
               Patch(facecolor=NEITHER, label="neither led"),
               Patch(facecolor=SURFACE, edgecolor=MUTED, linewidth=1.0, label="thin comparison"),
               Line2D([], [], color=WHISKER, linewidth=0.7, marker="|", markersize=4, markeredgewidth=0.7,
                      label="range across rounds"),
               Patch(facecolor=BAND, edgecolor=BASELINE, linewidth=0.5, label="noise band (time)")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.022), ncol=6, frameon=False,
               fontsize=6.0, handletextpad=0.35, columnspacing=0.9, handlelength=1.3)
    fig.text(0.5, 0.008, "Not measured: energy, emissions or enclave attestation.", ha="center", va="bottom",
             fontsize=6.0, color=MUTED, style="italic")
    save(fig, "cover_results.png", dpi=300)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for stale in [*OUT.glob("fig_*.png"), *OUT.glob("cover_*.png")]:
        stale.unlink()
    f = facts()
    fig_cover(f)
    fig_tradeoff(f)
    fig_task_cost(f)
    fig_prices(f)
    fig_paid_vs_list(f)
    fig_baskets(f)
    if (f.get("providers") or {}).get("routes"):
        fig_providers(f)
        fig_endpoint_prices(f)
        fig_intervals(f)
    print(f"figures written to {OUT}")


if __name__ == "__main__":
    main()
