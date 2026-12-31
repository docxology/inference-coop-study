#!/usr/bin/env python3
"""Read the render contract, and the leak check, back out of the rendered PDF.

The template's render stage reports success when a PDF exists; this checks that the
PDF says what the sources say and nothing it must not:

1. the PDF's title is the title in ``docs/manuscript/config.yaml``;
2. no token, citation key, cross-reference label or ``??`` survived into the text;
3. every image the manuscript places, and the cover ``config.yaml`` names, is embedded,
   and each exists under ``output/``;
4. the numbered sections run 1, 2, 3, ... in the table of contents, in file order;
5. LaTeX reported no missing glyph and no undefined citation or reference, and BibTeX
   no warning;
6. every bibliography entry is printed;
7. leaks, by class, in the PDF's text and in its raw bytes: an absolute host path, an
   email address, a credential (the classes in ``icoop.redact``), the name of a private
   repository this checkout belongs to (read from its ``.docxology/manifest.toml``; the
   public archive may name itself), and, when ``ICOOP_STUDY_RUN`` names the
   run directory, any sentence of a model's answer (the report quotes no model output).

Needs poppler's ``pdfinfo``, ``pdftotext`` and ``pdfimages`` on PATH. Exit codes: 0 the
contract holds; 1 it does not (every failure is printed).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from icoop import manuscript, redact  # noqa: E402

PDF = ROOT / "output" / "pdf" / "inference-coop-study.pdf"
LOG = ROOT / "output" / "pdf" / "_combined_manuscript.log"
BLG = ROOT / "output" / "pdf" / "_combined_manuscript.blg"
MANUSCRIPT = ROOT / "docs" / "manuscript"
FIGURES = ROOT / "output" / "figures"
NOT_SECTIONS = {"README.md", "AGENTS.md", "preamble.md"}
HOST_PATH = re.compile(r"(?<![\w.])/(?:Volumes|Users|home|private|var/folders|tmp)/[\w.-]+")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")


def run(*command: str) -> str:
    if shutil.which(command[0]) is None:
        raise SystemExit(f"{command[0]} is not on PATH (install poppler)")
    completed = subprocess.run(list(command), capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise SystemExit(f"{' '.join(command)} failed:\n{completed.stderr}")
    return completed.stdout


def sections() -> list[Path]:
    return sorted(p for p in MANUSCRIPT.glob("*.md") if p.name not in NOT_SECTIONS)


def cover_image() -> str | None:
    """The cover image config.yaml names, relative to ``output/``, or None when it names none."""
    try:
        return manuscript.config_field(ROOT, "image") or None
    except KeyError:
        return None


def private_names(root: Path = ROOT) -> list[str]:
    """Guard private names, allowing the archive's own minimal public metadata."""
    directory = root / ".docxology"
    if directory.is_symlink():
        raise SystemExit("cannot check linked repository metadata")
    if not directory.exists():
        return []
    manifest = directory / "manifest.toml"
    if manifest.is_symlink() or not manifest.is_file():
        raise SystemExit("expected a repository manifest")
    fields = tomllib.loads(manifest.read_text(encoding="utf-8"))
    owner, name = fields.get("owner"), fields.get("repo_name")
    if isinstance(owner, str) and owner.strip() and isinstance(name, str) and name.strip():
        return [f"{owner}/{name}", name]

    # A blank owner alone must never disable private-name checks.
    public = {
        "schema_version": 1, "repo_id": "inference-coop-study", "repo_name": "inference-coop-study",
        "owner": "", "orcid": "", "tags": [], "license_note": "",
    }
    lock = directory / ".sidecar-lock.toml"
    if (fields == public and type(fields["schema_version"]) is int
            and set(directory.iterdir()) == {manifest, lock} and not lock.is_symlink() and lock.is_file()):
        policy = tomllib.loads(lock.read_text(encoding="utf-8"))
        if policy == {"schema_version": 2, "mode": "plain", "recipients": [],
                      "sealed_files": {}, "recipient_meta": {}} and type(policy["schema_version"]) is int:
            return []
    raise SystemExit("unrecognized public metadata or missing private owner and repository name")


def answer_sentences(run_dir: Path) -> set[str]:
    out: set[str] = set()
    with (run_dir / "records.jsonl").open(encoding="utf-8") as fh:
        for line in fh:
            text = json.loads(line).get("text") or ""
            for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
                flat = re.sub(r"\s+", " ", sentence).strip()
                if len(flat) >= 40:
                    out.add(flat)
    return out


def leaks(text: str, raw: str, *, root: Path = ROOT) -> list[str]:
    found = []
    for where, body in (("text", text), ("bytes", raw)):
        for m in HOST_PATH.finditer(body):
            found.append(f"an absolute host path in the PDF {where}: {m.group(0)}")
        for name, pattern in redact.SECRET_PATTERNS:
            if pattern.search(body):
                found.append(f"a credential ({name}) in the PDF {where}")
    for m in EMAIL.finditer(text):
        found.append(f"an email address in the PDF text: {m.group(0)}")
    for name in private_names(root):
        for where, body in (("text", text), ("bytes", raw)):
            if name in body:
                found.append(f"the repository's name {name!r} in the PDF {where}; the repository is private")
    run_dir = os.environ.get("ICOOP_STUDY_RUN")
    if run_dir:
        flat = re.sub(r"\s+", " ", text)
        quoted = [s for s in answer_sentences(Path(run_dir)) if s in flat]
        found += [f"a sentence of model output in the PDF text: {s[:80]}" for s in quoted]
    return found


def main() -> int:
    failures: list[str] = []
    if not PDF.is_file():
        print(f"missing {PDF}", file=sys.stderr)
        return 1
    info = run("pdfinfo", str(PDF))
    config = (MANUSCRIPT / "config.yaml").read_text(encoding="utf-8")
    title = re.search(r'^\s*title:\s*"([^"]+)"', config, re.M).group(1)
    pdf_title = (re.search(r"^Title:\s*(.*)$", info, re.M) or [None, ""])[1].strip()
    if pdf_title != title:
        failures.append(f"PDF title {pdf_title!r} is not the configured {title!r}")
    pages = int(re.search(r"^Pages:\s*(\d+)", info, re.M).group(1))

    text = run("pdftotext", "-layout", str(PDF), "-")
    flat = re.sub(r"\s+", " ", text)
    for pattern, what in (
        (r"\{\{", "an unresolved {{TOKEN}}"),
        (r"\?\?", "an unresolved reference (??)"),
        (r"\[@", "an unprocessed citation [@...]"),
        (r"\{#", "a leaked label {#...}"),
        (r"@(fig|sec|tbl|eq|def|prop):", "a raw cross-reference key"),
    ):
        for m in re.finditer(pattern, flat):
            failures.append(f"{what} in the PDF text: ...{flat[max(0, m.start() - 40):m.end() + 40]}...")

    placed: list[str] = []
    for section in sections():
        for line in section.read_text(encoding="utf-8").splitlines():
            if line.startswith("!["):
                placed += re.findall(r"\]\(([^)\s]+)\)\{#fig:[^}]*\}\s*$", line)
    for target in placed:
        if not (FIGURES / Path(target).name).is_file():
            failures.append(f"figure {target} is placed but {FIGURES / Path(target).name} does not exist")
    cover = cover_image()
    if cover is not None and not (ROOT / "output" / cover).is_file():
        failures.append(f"config.yaml names the cover {cover}, but {ROOT / 'output' / cover} does not exist")
    expected = len(placed) + (cover is not None)
    listing = run("pdfimages", "-list", str(PDF)).splitlines()[2:]
    embedded = [line for line in listing if line.split()[2] == "image"]
    if len(embedded) != expected:
        failures.append(f"{len(embedded)} images are embedded; the manuscript places {len(placed)}"
                        + (" and the cover is one more" if cover else ""))
    # The cover belongs on the title page; a cover too tall for it floats to the next page.
    if cover is not None and not any(line.split()[0] == "1" for line in embedded):
        failures.append("config.yaml names a cover, but page 1 carries no image: the cover did not fit the title page")

    numbered = [int(m.group(1)) for m in
                re.finditer(r"^\s*(\d+)\s+[A-Z][^\n]*?\s+\d+\s*$", text.split("References")[0], re.M)]
    titles = []
    for section in sections():
        heading = re.search(r"^#\s+(.+?)\s*(\{[^}]*\})?\s*$", section.read_text(encoding="utf-8"), re.M)
        if heading and ".unnumbered" not in (heading.group(2) or "") and section.name != "99_references.md":
            titles.append(heading.group(1))
    if numbered[: len(titles)] != list(range(1, len(titles) + 1)):
        failures.append(f"table of contents numbers {numbered[:len(titles)]}, expected 1..{len(titles)} for {titles}")

    log = LOG.read_text(encoding="utf-8", errors="replace") if LOG.is_file() else ""
    if not log:
        failures.append(f"missing {LOG}")
    for pattern in (r"Missing character", r"Citation `[^']*' .*undefined", r"Reference `[^']*' .*undefined",
                    r"There were undefined references"):
        for m in re.finditer(pattern, log):
            failures.append(f"LaTeX log: {log[m.start():m.start() + 120].splitlines()[0]}")
    blg = BLG.read_text(encoding="utf-8", errors="replace") if BLG.is_file() else ""
    failures += [f"BibTeX: {line}" for line in blg.splitlines() if line.startswith("Warning--")]

    bib = (MANUSCRIPT / "references.bib").read_text(encoding="utf-8")
    references = flat.split("References")[-1]
    for key, authors in re.findall(r"@\w+\{([^,\s]+),[^@]*?author\s*=\s*\{(.+?)\},?\s*\n", bib, re.S):
        first = authors.split(" and ")[0].strip("{} ")
        family = first.split(",")[0].strip("{} ") if "," in first else first.split()[-1]
        if family not in references:
            failures.append(f"bibliography entry {key} ({family}) is not printed in the References")

    raw = PDF.read_bytes().decode("latin-1")
    failures += leaks(text, raw)

    for failure in failures:
        print(f"FAIL  {failure}", file=sys.stderr)
    if failures:
        return 1
    scope = "with" if os.environ.get("ICOOP_STUDY_RUN") else "without"
    print(f"ok    {PDF.name}: {pages} pages, {len(embedded)} images, {len(titles)} numbered sections, "
          f"title {title!r}, no leaks ({scope} the model-output check)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
