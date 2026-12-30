"""Regression checks for supplemental proof of hydrated quantities, entirely offline."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from icoop import manuscript
from scripts import prepare_stage04_evidence as evidence


class Stage04Evidence(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        inputs = manuscript.source_files(evidence.ROOT)
        inputs += [evidence.ROOT / name for name in (manuscript.PDF, manuscript.STAMP, "CITATION.cff",
                                                     "docs/study/stage-04-claim-ledger.json")]
        for source in inputs:
            dest = self.root / source.relative_to(evidence.ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
        self.variables = self.root / evidence.VARIABLES
        self.variables.parent.mkdir()
        tokens = manuscript.tokens(self.root)
        self.variables.write_text(json.dumps(tokens, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                                  encoding="utf-8")
        hydrated = self.root / "output/manuscript"
        hydrated.mkdir()
        for section in (self.root / "docs/manuscript/resolved").glob("*.md"):
            text = evidence.rebase_figure_links(section.read_text(encoding="utf-8"), self.root, hydrated)
            (hydrated / section.name).write_text(text, encoding="utf-8")

    def test_multiline_counts_and_no_literal_registration(self) -> None:
        text, counts = evidence.project_section("77 {{TABLE}} + {{RATE}}", {
            "TABLE": "1,234\n−4.5 −4.5", "RATE": "8%",
        })
        self.assertEqual(text, "77 1,234\n−4.5 −4.5 + 8%")
        self.assertEqual(counts, Counter({("TABLE", "1234", 0): 1, ("TABLE", "-4.5", 1): 2,
                                         ("RATE", "8%", 1): 1}))

    def test_public_data_yields_only_specific_mirror_bindings(self) -> None:
        rows = evidence.claims(self.root)
        self.assertTrue(any(r["claim_id"].startswith("token:") for r in rows))
        self.assertTrue(any(r["claim_id"] == "resolved:glm-model-name-token" for r in rows))
        for row in rows:
            self.assertTrue(row["manuscript_occurrences"])
            for occurrence in row["manuscript_occurrences"]:
                self.assertTrue(occurrence["path"].startswith("docs/manuscript/resolved/"))
                self.assertRegex(occurrence["line_sha256"], "^[a-f0-9]{64}$")
                self.assertGreater(occurrence.get("count", 1), 0)

    def test_stale_variables(self) -> None:
        self.variables.write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "hydrated variables"):
            evidence.claims(self.root)

    def test_stale_hydration(self) -> None:
        section = self.root / "output/manuscript/04_results.md"
        section.write_bytes(section.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "differs from the section"):
            evidence.claims(self.root)

    def test_mirror_image_paths_are_wrong_in_hydrated_output(self) -> None:
        shutil.copyfile(self.root / "docs/manuscript/resolved/02_routes.md",
                        self.root / "output/manuscript/02_routes.md")
        with self.assertRaisesRegex(ValueError, "differs from the section"):
            evidence.claims(self.root)

    def test_stale_archive(self) -> None:
        data = self.root / "docs/study/data/facts.json"
        data.write_bytes(data.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "older than its sources"):
            evidence.claims(self.root)

    def test_unverified_literal_cannot_authorize_another_value(self) -> None:
        path = self.root / "docs/study/stage-04-claim-ledger.json"
        ledger = json.loads(path.read_bytes())
        row = next(row for row in ledger["claims"] if row["kind"] == "number")
        row["value"] = "999.99"
        path.write_text(json.dumps(ledger), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "occurrence"):
            evidence.claims(self.root)
