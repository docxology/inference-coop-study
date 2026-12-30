#!/usr/bin/env python3
"""Register each placed figure with its caption and alt text for the template's checks.

Checks the links from the hydrated sections and the tracked resolved mirror against
the generated figures, then registers their captions and alt text in
``output/figures/figure_registry.json``.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs" / "manuscript"
OUTPUT = ROOT / "output"
FIGURE = re.compile(r"^!\[(.+)\]\(([^)\s]+)\)\{#(fig:[\w:-]+)", re.MULTILINE)


def _placements(section: Path, figures_dir: Path) -> list[tuple[str, str, str]]:
    """Resolve each URL from the directory where readers open the section."""
    placements = []
    for caption, target, label in FIGURE.findall(section.read_text(encoding="utf-8")):
        figure = figures_dir / Path(target).name
        if Path(target).is_absolute() or (section.parent / target).resolve() != figure.resolve():
            raise ValueError(f"{section}: {label} points outside the generated figures: {target}")
        if not figure.is_file():
            raise FileNotFoundError(f"{label} places a missing figure: {figure.name}")
        placements.append((caption, figure.name, label))
    return placements


def main() -> None:
    alternatives = json.loads((SOURCE / "figure_alt.json").read_text(encoding="utf-8"))
    figures = []
    for section in sorted(SOURCE.glob("[0-9]*.md")):
        hydrated = _placements(OUTPUT / "manuscript" / section.name, OUTPUT / "figures")
        resolved = _placements(SOURCE / "resolved" / section.name, OUTPUT / "figures")
        if hydrated != resolved:
            raise ValueError(f"resolved figure placements differ from hydration in {section.name}")
        for caption, name, label in hydrated:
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
