#!/usr/bin/env python3
"""Register each placed figure with its caption and alt text for the template's checks.

Reads the hydrated sections in ``output/manuscript/`` and ``docs/manuscript/figure_alt.json``;
writes ``output/figures/figure_registry.json``. Fails on a figure file that is missing, a
figure without alt text, or alt text for a figure the manuscript does not place.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs" / "manuscript"
OUTPUT = ROOT / "output"
FIGURE = re.compile(r"^!\[(.+)\]\(([^)\s]+)\)\{#(fig:[\w:-]+)", re.MULTILINE)


def main() -> None:
    alternatives = json.loads((SOURCE / "figure_alt.json").read_text(encoding="utf-8"))
    figures = []
    for section in sorted(SOURCE.glob("[0-9]*.md")):
        rendered = (OUTPUT / "manuscript" / section.name).read_text(encoding="utf-8")
        for caption, target, label in FIGURE.findall(rendered):
            name = Path(target).name
            if not (OUTPUT / "figures" / name).is_file():
                raise FileNotFoundError(f"{label} places a missing figure: {name}")
            alt = alternatives.get(label)
            if not isinstance(alt, str) or not alt.strip():
                raise ValueError(f"{label} needs alt text in figure_alt.json")
            figures.append({"label": label, "filename": name, "caption": caption, "alt_text": alt.strip()})
    if not figures:
        raise ValueError("the manuscript places no figures")
    unused = alternatives.keys() - {f["label"] for f in figures}
    if unused:
        raise ValueError(f"figure_alt.json names figures the manuscript does not place: {sorted(unused)}")
    path = OUTPUT / "figures" / "figure_registry.json"
    path.write_text(json.dumps({"figures": figures}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{path}: {len(figures)} figures")


if __name__ == "__main__":
    main()
