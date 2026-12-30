"""Repository-standard contract tests for inference-coop-study.

Runs under the archive's standard-library unittest gate. It reads tracked
metadata and manuscript sources; it does not rebuild the PDF or call any
network service.
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from urllib.parse import unquote

from scripts.report.register import _placements

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT / "docs" / "manuscript"
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>")


def _yaml_block(text: str, key: str) -> str:
    """Return the indented body of a top-level YAML mapping key (no PyYAML needed)."""
    match = re.search(rf"^{re.escape(key)}:[ \t]*\n((?:[ \t]+.*\n|\n)*)", text, re.MULTILINE)
    return match.group(1) if match else ""


def _config_files(text: str) -> list[str]:
    return re.findall(r"^\s*-\s*(\S+)\s*$", _yaml_block(text, "files"), re.MULTILINE)


def _config_version(text: str, key: str) -> str | None:
    match = re.search(r"^\s+version:\s*\"?([^\"\s#]+)", _yaml_block(text, key), re.MULTILINE)
    return match.group(1) if match else None


class RepositoryStandardTests(unittest.TestCase):
    def test_required_standard_surfaces_exist(self) -> None:
        for rel in (
            "README.md",
            "LICENSE",
            "LICENSE-CC-BY-4.0.md",
            "CITATION.cff",
            "CHANGELOG.md",
            "AGENTS.md",
            "CONTRIBUTING.md",
            "pyproject.toml",
            "codemeta.json",
            "compliance_profile.yaml",
            "VERSION",
            "docs/README.md",
            "docs/documentation-index.md",
            "docs/repository-standard.md",
            "docs/verification.md",
            "docs/manuscript/README.md",
            "docs/manuscript/config.yaml",
            "docs/manuscript/references.bib",
            "docs/api/README.md",
            "docs/api/index.md",
            "output/pdf/inference-coop-study.pdf",
            "output/pdf/inference-coop-study.json",
        ):
            path = ROOT / rel
            self.assertTrue(path.is_file() and path.stat().st_size > 0, rel)
        self.assertGreaterEqual(len(sorted((ROOT / "docs" / "guides").glob("*.md"))), 2)
        self.assertTrue(any((ROOT / ".github" / "workflows").glob("*.yml")))

    def test_versions_agree_on_calver(self) -> None:
        expected = "2026.12.22"
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), expected)
        pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(pyproject["project"]["version"], expected)
        self.assertEqual(pyproject["project"]["name"], "inference-coop-study")
        init = (ROOT / "src" / "icoop" / "__init__.py").read_text(encoding="utf-8")
        self.assertIsNotNone(re.search(rf'^__version__\s*=\s*["\']{re.escape(expected)}["\']', init, re.MULTILINE))
        citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIsNotNone(re.search(rf'^version:\s*"?{re.escape(expected)}"?$', citation, re.MULTILINE))
        self.assertIsNotNone(re.search(r'^license:\s*"?CC-BY-4\.0"?$', citation, re.MULTILINE))
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        released = [
            m.group(1).strip()
            for m in re.finditer(r"^##\s+\[?([^\]\s]+)\]?", changelog, re.MULTILINE)
            if m.group(1).strip().lower() != "unreleased"
        ]
        self.assertEqual(released[0], expected)
        self.assertIn("## Unreleased", changelog)
        config_text = (MANUSCRIPT / "config.yaml").read_text(encoding="utf-8")
        self.assertEqual(_config_version(config_text, "paper"), expected)
        publication = _yaml_block(config_text, "publication")
        self.assertIsNotNone(
            re.search(rf'^\s+intended_version:\s*"?{re.escape(expected)}"?\s*$', publication, re.MULTILINE)
        )
        codemeta = json.loads((ROOT / "codemeta.json").read_text(encoding="utf-8"))
        self.assertEqual(codemeta["version"], expected)
        self.assertEqual(codemeta["codeRepository"], "https://github.com/docxology/inference-coop-study")

    def test_resolved_manuscript_sections_are_placeholder_free(self) -> None:
        config_text = (MANUSCRIPT / "config.yaml").read_text(encoding="utf-8")
        files = _config_files(config_text)
        self.assertEqual(len(files), 12)
        self.assertTrue(all(name.startswith("resolved/") for name in files))
        source_sections = sorted(
            p.name
            for p in MANUSCRIPT.glob("*.md")
            if p.name not in {"README.md", "AGENTS.md", "preamble.md"}
        )
        self.assertEqual(len(source_sections), 12)
        self.assertEqual(files, [f"resolved/{name}" for name in source_sections])
        for name in files:
            resolved = MANUSCRIPT / name
            self.assertTrue(resolved.is_file() and resolved.stat().st_size > 0, name)
            self.assertIsNone(PLACEHOLDER.search(resolved.read_text(encoding="utf-8")), name)
            source = MANUSCRIPT / Path(name).name
            self.assertTrue(source.is_file() and source.stat().st_size > 0, name)
        # Token-bearing source is preserved; hydrated copy has literals.
        source_abstract = (MANUSCRIPT / "00_abstract.md").read_text(encoding="utf-8")
        resolved_abstract = (MANUSCRIPT / "resolved" / "00_abstract.md").read_text(encoding="utf-8")
        self.assertIn("{{CALLS}}", source_abstract)
        self.assertNotIn("{{CALLS}}", resolved_abstract)
        self.assertIn("1,931 calls", resolved_abstract)
        bib = (MANUSCRIPT / "references.bib").read_text(encoding="utf-8")
        self.assertIn("@", bib)
        self.assertIn("Inference Cooperative", bib)

    def test_documentation_index_targets_exist(self) -> None:
        index = ROOT / "docs/documentation-index.md"
        for target in re.findall(r"\]\(([^)]+)\)", index.read_text(encoding="utf-8")):
            if "://" not in target:
                self.assertTrue((index.parent / target.split("#")[0]).exists(), target)

    def test_resolved_figures_point_to_the_archive_output(self) -> None:
        labels = json.loads((MANUSCRIPT / "figure_alt.json").read_text(encoding="utf-8"))
        pattern = r"\]\(([^)]+/fig_[\w-]+\.png)\)\{#(fig:[\w:-]+)"
        seen = []
        for name in _config_files((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8")):
            mirror = MANUSCRIPT / name
            source = MANUSCRIPT / mirror.name
            original = re.findall(pattern, source.read_text(encoding="utf-8"))
            copied = re.findall(pattern, mirror.read_text(encoding="utf-8"))
            expected = [(ROOT / "output/figures" / Path(link).name, label) for link, label in original]
            for section, links in ((source, original), (mirror, copied)):
                actual = [((section.parent / link).resolve(), label) for link, label in links]
                self.assertEqual(actual, expected, section.name)
            seen.extend(label for _, label in copied)
        self.assertCountEqual(seen, labels.keys())

    def test_registration_rejects_a_wrong_directory_even_with_a_valid_basename(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            figures = root / "output/figures"
            figures.mkdir(parents=True)
            section = root / "docs/manuscript/resolved/section.md"
            section.parent.mkdir(parents=True)
            text = "![Example](../../output/figures/fig_example.png){#fig:example}\n"
            section.write_text(text, encoding="utf-8")
            # Registration checks file locations. The PDF checker verifies embedding.
            figure = figures / "fig_example.png"
            figure.touch()
            with self.assertRaisesRegex(ValueError, "outside the generated figures"):
                _placements(section, figures)
            section.write_text(text.replace("](../../", "](../../../"), encoding="utf-8")
            self.assertEqual(_placements(section, figures), [("Example", figure.name, "fig:example")])
            figure.unlink()
            with self.assertRaises(FileNotFoundError):
                _placements(section, figures)

    def test_sync_rebases_only_local_figure_destinations(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "docs/manuscript"
            hydrated = root / "output/manuscript"
            source.mkdir(parents=True)
            hydrated.mkdir(parents=True)
            text = (
                "![Caption](../../output/figures/fig_example.png){#fig:example width=100%}\n"
                "Literal path ../../output/figures/fig_example.png\n"
                "![External](https://example.org/fig_example.png)\n"
            )
            (source / "section.md").write_text(text, encoding="utf-8")
            staged = hydrated / "section.md"
            staged.write_text(text, encoding="utf-8")
            command = [sys.executable, str(ROOT / "scripts/report/sync_resolved.py"), "--root", str(root)]
            for _ in range(2):
                subprocess.run(command, check=True, capture_output=True)
                mirror = source / "resolved/section.md"
                self.assertEqual(mirror.read_text(encoding="utf-8"),
                                 text.replace("](../../output/", "](../../../output/"))
                self.assertEqual(staged.read_text(encoding="utf-8"), text)

            previous = mirror.read_bytes()
            staged.write_text("changed", encoding="utf-8")
            (source / "subsequent.md").write_text("{{TOKEN}}", encoding="utf-8")
            (hydrated / "subsequent.md").write_text("{{TOKEN}}", encoding="utf-8")
            failed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(failed.returncode, 1)
            self.assertIn("unresolved placeholder", failed.stderr)
            self.assertEqual(mirror.read_bytes(), previous)

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "standard renderer requires PyYAML")
    def test_combined_markdown_rebases_figures_for_its_destination(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "nested" / "preview"
            subprocess.run([
                sys.executable, str(ROOT / "scripts/render_manuscript.py"), "--root", str(ROOT),
                "--output-dir", str(out), "--formats", "md",
            ], check=True, capture_output=True)
            combined = (out / "_combined_manuscript.md").read_text(encoding="utf-8")
            targets = re.findall(r"\]\(([^)]+/fig_[\w-]+\.png)\)", combined)
            labels = json.loads((MANUSCRIPT / "figure_alt.json").read_text(encoding="utf-8"))
            self.assertEqual(len(targets), len(labels))
            for target in targets:
                self.assertEqual((out / unquote(target)).resolve(), ROOT / "output/figures" / Path(target).name)

    def test_license_citation_and_readme_surface(self) -> None:
        self.assertIn("MIT License", (ROOT / "LICENSE").read_text(encoding="utf-8"))
        self.assertIn(
            "Attribution 4.0 International",
            (ROOT / "LICENSE-CC-BY-4.0.md").read_text(encoding="utf-8"),
        )
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        for token in ("docs/", "test", "license", "citation"):
            self.assertIn(token, readme, token)
        self.assertIn("10.5281/zenodo.25554775", (ROOT / "CITATION.cff").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
