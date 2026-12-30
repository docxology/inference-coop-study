#!/usr/bin/env python3
"""Render the report in docs/manuscript/ to a PDF through docxology/template.

    python3 scripts/report/build.py --template-root PATH

The template checkout is ``--template-root``, else ``$TEMPLATE_ROOT``; this repository
names no host path. The steps, in order:

0. print the environment: this interpreter, the template's, matplotlib, and the
   template commit, so the log records what produced the PDF;
1. ``bin/icoop manuscript --check-sources``: no typed digit, every token known,
   config.yaml's version equal to VERSION;
2. ``scripts/report/figures.py``: the figures, drawn from ``docs/study/data/``;
3. ``scripts/report/hydrate.py``: the tokens from ``bin/icoop manuscript --tokens``,
   hydrated into ``output/manuscript/`` by the template's own
   ``write_resolved_manuscript_tree``, then sync the tracked resolved sections
   with figure paths relative to their directory.
4. ``scripts/report/register.py``: the figure registry with each figure's alt text;
5. the template's ``scripts/pipeline/stage_03_render.py --skip-manuscript-hydration``;
6. the PDF is copied to its tracked name, ``output/pdf/inference-coop-study.pdf``;
7. ``scripts/report/check_render.py``: the render contract and the leak check;
8. ``bin/icoop manuscript --stamp``: the PDF's digest beside its sources' digest.

Steps 2 to 5 and 7 run on the template checkout's interpreter (it has matplotlib and
the rendering infrastructure); this script and ``bin/icoop`` need only the standard
library. The template's ``projects/working/<lane>`` must be a symlink to this
checkout, where ``<lane>`` is this checkout's directory name (the template ignores
everything under ``projects/``). The template's working tree must read the same
before and after the render. Run it outside the sandbox: the template fingerprints
its own tree, including files the sandbox will not let it read.

Exit codes: 0 every step passed; 2 a step failed or the setup is wrong.
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
LANE = PROJECT.name
PDF = PROJECT / "output" / "pdf" / "inference-coop-study.pdf"


def template_root(explicit: str | None) -> Path:
    configured = explicit or os.environ.get("TEMPLATE_ROOT")
    if not configured:
        raise FileNotFoundError("name the docxology/template checkout with --template-root or $TEMPLATE_ROOT")
    candidate = Path(configured).expanduser()
    python = candidate / ".venv" / "bin" / "python"
    stage = candidate / "scripts" / "pipeline" / "stage_03_render.py"
    if not python.is_file() or not stage.is_file():
        raise FileNotFoundError(
            f"no usable docxology/template checkout at {candidate}: it needs .venv/bin/python and "
            "scripts/pipeline/stage_03_render.py"
        )
    return candidate.resolve()


def run(step: str, command: list[str], *, cwd: Path, env: dict[str, str] | None = None) -> None:
    print(f"== {step} ==", flush=True)
    completed = subprocess.run(command, cwd=cwd, env=env, check=False)
    if completed.returncode != 0:
        print(f"step failed ({completed.returncode}): {step}", file=sys.stderr)
        raise SystemExit(2)


def git(template: Path, *args: str) -> str:
    completed = subprocess.run(["git", "-C", str(template), *args], capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        print(f"git {' '.join(args)} failed in {template}:\n{completed.stderr}", file=sys.stderr)
        raise SystemExit(2)
    return completed.stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--template-root", help="the docxology/template checkout")
    args = parser.parse_args(argv)
    try:
        template = template_root(args.template_root)
    except FileNotFoundError as error:
        parser.error(str(error))
    lane = template / "projects" / "working" / LANE
    if not lane.is_symlink() or lane.resolve() != PROJECT:
        parser.error(f"{lane} must be a symlink to {PROJECT}. Create it with:\n  ln -s {PROJECT} {lane}")
    tpython = str(template / ".venv" / "bin" / "python")
    icoop = [sys.executable, "-I", str(PROJECT / "bin" / "icoop"), "manuscript"]
    env = dict(os.environ, MPLCONFIGDIR=str(PROJECT / "output" / ".cache" / "matplotlib"),
               TEMPLATE_REPO_ROOT=str(template))
    Path(env["MPLCONFIGDIR"]).mkdir(parents=True, exist_ok=True)

    print("== 0. environment ==")
    commit = git(template, "rev-parse", "HEAD").strip()
    before = git(template, "status", "--porcelain")
    versions = subprocess.run(
        [tpython, "-c", "import sys, matplotlib; print(sys.version.split()[0], matplotlib.__version__)"],
        capture_output=True, text=True, check=False,
    )
    if versions.returncode != 0:
        print(f"the template interpreter cannot import matplotlib:\n{versions.stderr}", file=sys.stderr)
        return 2
    tver, mver = versions.stdout.split()
    print(f"python   {platform.python_version()}  {sys.executable}")
    print(f"template {template} at {commit[:12]}, python {tver}, matplotlib {mver}, lane {LANE}")
    for tool in ("pandoc", "xelatex", "pdftotext"):
        print(f"{tool:8} {shutil.which(tool) or 'missing'}")

    report = PROJECT / "scripts" / "report"
    run("1. sources", [*icoop, "--check-sources"], cwd=PROJECT)
    run("2. figures", [tpython, str(report / "figures.py")], cwd=PROJECT, env=env)
    run("3. tokens and hydration", [tpython, str(report / "hydrate.py")], cwd=template, env=env)
    run("3b. resolved sections", [tpython, str(report / "sync_resolved.py")], cwd=PROJECT, env=env)
    run("4. figure registry", [tpython, str(report / "register.py")], cwd=PROJECT, env=env)
    run("5. the PDF", [tpython, "scripts/pipeline/stage_03_render.py", "--project", f"working/{LANE}",
                       "--skip-manuscript-hydration"], cwd=template, env=env)
    rendered = PROJECT / "output" / "pdf" / f"{LANE}_combined.pdf"
    print("== 6. tracked copy ==")
    if not rendered.is_file():
        print(f"the render left no {rendered}", file=sys.stderr)
        return 2
    shutil.copyfile(rendered, PDF)
    print(PDF)
    run("7. the render contract", [tpython, str(report / "check_render.py")], cwd=PROJECT, env=env)

    after = git(template, "status", "--porcelain")
    if after != before:
        print(f"the render changed the template's working tree:\nbefore:\n{before}\nafter:\n{after}", file=sys.stderr)
        return 2
    run("8. stamp", [*icoop, "--stamp", commit], cwd=PROJECT)
    print(f"rendered: {PDF}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
