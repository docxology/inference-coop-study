"""Bind hydrated numbers to the exact resolved lines checked by Template Stage 04.

Run after scripts/report/hydrate.py in a disposable checkout of the stamped
archive. Nothing in the manuscript, input inventory, PDF or stamp is rewritten.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from icoop import manuscript
from report.hydrate import escape_dollars
from report.sync_resolved import rebase_figure_links

VARIABLES = Path("output/data/manuscript_variables.json")
LEDGER = Path("output/data/resolved-claim-ledger.json")
# Match Template's displayed numbers within token values only. Do not learn
# quantities from prose, the resolved copies or the validator's diagnostics.
NUMBER = re.compile(r"(?<![A-Za-z0-9_@.-])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?(?!(?:[A-Za-z0-9_-]|\.\d))")


def digest(line: str) -> str:
    return hashlib.sha256(line.strip().encode()).hexdigest()


def project_section(text: str, tokens: dict[str, str]) -> tuple[str, Counter]:
    """Rebuild the section and locate each numeric insertion, including multiline tables."""
    pieces = []
    counts = Counter()
    line = start = 0
    for match in manuscript.TOKEN_RE.finditer(text):
        literal = text[start:match.start()]
        key = match[1]
        value = escape_dollars(tokens[key])
        line += literal.count("\n")
        for offset, row in enumerate(value.split("\n")):
            for number in NUMBER.findall(row.replace("−", "-")):
                counts[key, number.replace(",", ""), line + offset] += 1
        pieces.extend((literal, value))
        line += value.count("\n")
        start = match.end()
    return "".join(pieces) + text[start:], counts


def claims(root: Path) -> list[dict]:
    errors = manuscript.check(root)
    if errors:
        raise ValueError("\n".join(errors))
    tokens = manuscript.tokens(root)
    expected = json.dumps(tokens, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if (root / VARIABLES).read_bytes() != expected.encode():
        raise ValueError("hydrated variables differ from the archived aggregates")

    resolved = root / manuscript.MANUSCRIPT / "resolved"
    sections = manuscript.sections(root)
    if {p.name for p in sections} != {p.name for p in resolved.glob("*.md")}:
        raise ValueError("resolved section roster differs from the sources")
    locations = defaultdict(Counter)
    for section in sections:
        text, counts = project_section(section.read_text(encoding="utf-8"), tokens)
        mirror = resolved / section.name
        adjusted = rebase_figure_links(text, root, resolved)
        for copy, expected_text in ((mirror, adjusted), (root / "output/manuscript" / section.name, text)):
            if copy.read_bytes() != expected_text.encode():
                raise ValueError(f"{copy} differs from the section hydrated from archived data")
        lines = adjusted.splitlines()
        for (key, value, line), count in counts.items():
            locations[key, value][mirror.relative_to(root).as_posix(), digest(lines[line])] += count

    rows = []
    for (key, value), occurrences in sorted(locations.items()):
        rows.append({
            "claim_id": f"token:{key}:{value}", "kind": "number", "value": value,
            "artifact_path": VARIABLES.as_posix(), "source": f"bin/icoop manuscript --tokens: {key}",
            "manuscript_occurrences": [
                {"path": path, "line_sha256": line_hash, "count": count}
                for (path, line_hash), count in sorted(occurrences.items())
            ],
        })

    # The archived model name and reciprocal exponent are literals. Project
    # only the already reviewed, unique source lines that survived unchanged.
    originals = json.loads((root / "docs/study/stage-04-claim-ledger.json").read_bytes())
    for original in originals["claims"]:
        if original["kind"] != "number":
            continue
        copies = []
        for binding in original["manuscript_occurrences"]:
            section = root / binding["path"]
            if section not in sections:
                raise ValueError(f"unknown source section {section}")
            mirror = resolved / section.name
            count = binding.get("count", 1)
            if type(count) is not int or count <= 0:
                raise ValueError("expected a positive occurrence count")
            for path in (section, mirror):
                matches = [line for line in path.read_text(encoding="utf-8").splitlines()
                           if digest(line) == binding["line_sha256"]]
                if len(matches) != 1 or NUMBER.findall(matches[0]).count(original["value"]) != count:
                    raise ValueError(f"missing or ambiguous occurrence in {path}")
            copies.append({**binding, "path": mirror.relative_to(root).as_posix()})
        if not copies:
            raise ValueError("expected scoped literal occurrences")
        rows.append({**original, "claim_id": "resolved:" + original["claim_id"],
                     "manuscript_occurrences": copies})
    return rows


if __name__ == "__main__":
    target = ROOT / LEDGER
    target.unlink(missing_ok=True)
    payload = {"claims": claims(ROOT)}
    target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(target)
