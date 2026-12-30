#!/usr/bin/env python3
"""Copy the hydrated manuscript sections into the tracked ``docs/manuscript/resolved/`` tree.

The token-bearing sources live directly in ``docs/manuscript/*.md`` and are
hydrated by ``scripts/report/hydrate.py`` into ``output/manuscript/`` using the
token map from ``bin/icoop manuscript --tokens``. The standard manuscript
checker requires the files listed in ``config.yaml`` to be placeholder-free, so
this script rebases local figure links when copying the sections to
``docs/manuscript/resolved/`` and rejects any remaining placeholders.

Usage:
    python3 scripts/report/sync_resolved.py [--root PATH]
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote

NOT_SECTIONS = {"README.md", "AGENTS.md", "preamble.md"}
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")
FIGURE_LINK = re.compile(
    r"^([ \t]*!\[[^\n]*?\]\()(?:\.\./){2,3}output/figures/(?=[\w.-]+\.png\))",
    re.MULTILINE,
)


def rebase_figure_links(text: str, root: Path, destination: Path) -> str:
    """Point local manuscript images at the archive's output from their new directory."""
    relative_root = Path(os.path.relpath(root, destination)).as_posix()
    prefix = quote(relative_root) + "/output/figures/"
    return FIGURE_LINK.sub(lambda match: match[1] + prefix, text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(argv)
    root = args.root.resolve()
    source = root / "docs" / "manuscript"
    hydrated = root / "output" / "manuscript"
    target = source / "resolved"
    sections = sorted(
        p.name for p in source.glob("*.md") if p.name not in NOT_SECTIONS and p.is_file()
    )
    if not sections:
        print("no manuscript sections found", file=sys.stderr)
        return 1
    missing = [name for name in sections if not (hydrated / name).is_file()]
    if missing:
        print(
            "missing hydrated sections in output/manuscript: "
            + ", ".join(missing)
            + "; run scripts/report/hydrate.py first (see docs/manuscript/README.md)",
            file=sys.stderr,
        )
        return 1
    # Validate the full set before replacing any of the tracked sections.
    prepared = {}
    for name in sections:
        text = (hydrated / name).read_bytes().decode("utf-8")
        if PLACEHOLDER.search(text):
            print(f"unresolved placeholder in hydrated {name}", file=sys.stderr)
            return 1
        prepared[name] = rebase_figure_links(text, root, target)

    target.mkdir(parents=True, exist_ok=True)
    for stale in sorted(target.glob("*.md")):
        if stale.name not in sections:
            stale.unlink()
    for name, resolved in prepared.items():
        (target / name).write_bytes(resolved.encode("utf-8"))
        print(f"copied resolved/{name}")
    print(f"synced {len(sections)} resolved manuscript section(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
