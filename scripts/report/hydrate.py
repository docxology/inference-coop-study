#!/usr/bin/env python3
"""Resolve the manuscript's tokens and write the hydrated tree to ``output/manuscript/``.

The template's render stage looks for exactly this path when it hydrates a project's
manuscript. The tokens come from ``bin/icoop manuscript --tokens``, the same map the
checks use; the substitution is the template's own ``write_resolved_manuscript_tree``.
The template only warns about a token that survives hydration, so this fails on one.

Run it with the template checkout's interpreter and ``TEMPLATE_REPO_ROOT`` set
(``scripts/report/build.py`` does both). Exit codes: 0 hydrated, no token left;
1 the token map or the template import failed, or a token survived.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
TOKEN_RE = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")
CODE_SPAN_RE = re.compile(r"`[^`\n]*`")

if os.environ.get("TEMPLATE_REPO_ROOT"):
    sys.path.insert(0, os.environ["TEMPLATE_REPO_ROOT"])


def escape_dollars(value: str) -> str:
    """Escape each dollar sign outside code spans. An injected amount beside inline math could
    otherwise open or close a math span; inside a code span the backslash would print."""
    out, last = [], 0
    for m in CODE_SPAN_RE.finditer(value):
        out.append(value[last:m.start()].replace("$", "\\$"))
        out.append(m.group(0))
        last = m.end()
    out.append(value[last:].replace("$", "\\$"))
    return "".join(out)


def main() -> int:
    try:
        from infrastructure.rendering.manuscript_injection import write_resolved_manuscript_tree
    except ImportError as exc:
        print(f"cannot import the template's rendering infrastructure ({exc}); run with the template "
              "interpreter and TEMPLATE_REPO_ROOT set", file=sys.stderr)
        return 1
    completed = subprocess.run([sys.executable, "-I", str(PROJECT / "bin" / "icoop"), "manuscript", "--tokens"],
                               capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        print(f"bin/icoop manuscript --tokens failed:\n{completed.stderr}", file=sys.stderr)
        return 1
    tokens = json.loads(completed.stdout)
    out = PROJECT / "output" / "data" / "manuscript_variables.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(tokens, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    resolved = Path(write_resolved_manuscript_tree(PROJECT, {k: escape_dollars(v) for k, v in tokens.items()}))
    print(out)
    print(resolved)
    left = {}
    for section in sorted(resolved.glob("*.md")):
        found = sorted(set(TOKEN_RE.findall(CODE_SPAN_RE.sub("", section.read_text(encoding="utf-8")))))
        if found:
            left[section.name] = found
    for name, keys in left.items():
        print(f"unresolved token in {name}: {', '.join(keys)}", file=sys.stderr)
    return 1 if left else 0


if __name__ == "__main__":
    raise SystemExit(main())
