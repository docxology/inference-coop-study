"""Offline tests for the report's checks: tokens, the typed-number scan, the stamp.

No network, no TeX, no template. Each guard is shown failing on a planted case in a
scratch copy of the report's sources, and passing on the real ones.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from icoop import design, manuscript

ROOT = Path(__file__).resolve().parents[1]


class ScratchReport(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for rel in ("docs/manuscript", "docs/study/data", "scripts/report"):
            shutil.copytree(ROOT / rel, self.root / rel, ignore=shutil.ignore_patterns("__pycache__"))
        for rel in ("VERSION", "src/icoop/manuscript.py", "src/icoop/design.py"):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, self.root / rel)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def section(self, text: str) -> Path:
        path = self.root / "docs/manuscript/50_planted.md"
        path.write_text(text, encoding="utf-8")
        return path


class TestScan(ScratchReport):
    def test_real_sources_are_clean(self) -> None:
        self.assertEqual(manuscript.check(ROOT, rendered=False), [])

    def test_typed_digit_fails(self) -> None:
        self.section("# Planted\n\nThe co-op cost 3.02 times as much.\n")
        failures = manuscript.scan(self.root)
        self.assertEqual(len(failures), 1)
        self.assertIn("50_planted.md:3", failures[0])

    def test_names_tokens_code_and_citations_pass(self) -> None:
        name = next(s for s in design.SETS if any(c.isdigit() for c in s))
        self.section(f"# Planted {{#sec:planted}}\n\n{name} made {{{{CALLS_OK}}}} calls (`omp -p`, "
                     "[@openrouter-docs]; [@fig:cost-ratios]).\n")
        self.assertEqual(manuscript.scan(self.root), [])

    def test_typed_digit_in_alt_text_fails(self) -> None:
        alt = self.root / "docs/manuscript/figure_alt.json"
        figures = json.loads(alt.read_text(encoding="utf-8"))
        label = next(iter(figures))
        figures[label] += " The co-op cost 3.02 times as much."
        alt.write_text(json.dumps(figures), encoding="utf-8")
        found = [f for f in manuscript.scan(self.root) if "alt text" in f]
        self.assertEqual(len(found), 1)
        self.assertIn(f"alt text of {label}:", found[0])
        config = self.root / "docs/manuscript/config.yaml"
        config.write_text(re.sub(r'(alt: ")', r"\1Twelve rows, 12 of them. ", config.read_text(encoding="utf-8")),
                          encoding="utf-8")
        self.assertTrue(any("alt text of cover" in f for f in manuscript.scan(self.root)))

    def test_number_typed_into_math_fails(self) -> None:
        self.section("# Planted\n\n$$\nr = \\theta \\cdot 1.2\n$$ {#eq:planted}\n")
        failures = manuscript.scan(self.root)
        self.assertEqual(len(failures), 1)
        self.assertIn("typed number in math", failures[0])
        self.section("# Planted\n\nWithin $r \\le 12$ of parity.\n")
        self.assertIn("typed number in math", manuscript.scan(self.root)[0])

    def test_notation_and_tokens_in_math_pass(self) -> None:
        self.section("# Planted\n\n$$\nr_{1} = \\tfrac{1}{2}\\,\\theta, \\quad \\theta = {{NOISE_THETA}}\n$$ "
                     "{#eq:planted}\n\nFor $x_i > 0$.\n")
        self.assertEqual(manuscript.scan(self.root), [])

    def test_designations_come_from_the_study_module(self) -> None:
        names = manuscript.designations()
        self.assertTrue(names)
        self.assertTrue(all(any(c.isdigit() for c in n) for n in names))
        self.assertTrue(set(names) & set(design.SETS))

    def test_unknown_token_fails(self) -> None:
        self.section("# Planted\n\n{{NO_SUCH_TOKEN}} calls.\n")
        self.assertEqual(len(manuscript.unknown_tokens(self.root)), 1)

    def test_tokens_are_strings(self) -> None:
        tokens = manuscript.tokens(ROOT)
        self.assertTrue(tokens)
        self.assertTrue(all(isinstance(k, str) and isinstance(v, str) for k, v in tokens.items()))

    def test_release_needs_a_changelog_entry_for_this_version(self) -> None:
        def changelog_problems() -> list[str]:
            return [p for p in manuscript.release_problems(self.root) if "changelog" in p.lower() or "CHANGELOG" in p]
        self.assertEqual(len(changelog_problems()), 1)  # none yet
        log = self.root / "docs/release/CHANGELOG.md"
        log.parent.mkdir(parents=True)
        log.write_text("# Changelog\n\n## 1999.01.01\n\nOlder.\n", encoding="utf-8")
        self.assertEqual(len(changelog_problems()), 1)
        version = (self.root / "VERSION").read_text(encoding="utf-8").strip()
        log.write_text(f"# Changelog\n\n## {version}\n\nThis one.\n", encoding="utf-8")
        self.assertEqual(changelog_problems(), [])

    def test_the_abstract_hydrates_without_tokens_or_citations(self) -> None:
        paras = manuscript.hydrated_abstract(ROOT)
        self.assertTrue(paras)
        joined = " ".join(paras)
        self.assertIsNone(manuscript.TOKEN_RE.search(joined))
        self.assertNotIn("[@", joined)
        self.assertNotIn("#", joined)

    def test_config_version_must_match(self) -> None:
        (self.root / "VERSION").write_text("1999.01.01\n", encoding="utf-8")
        self.assertEqual(len(manuscript.config_version(self.root)), 3)  # version, intended_version, date

    def test_the_title_page_date_is_the_release_date(self) -> None:
        self.assertEqual(manuscript.config_version(self.root), [])
        config = self.root / "docs/manuscript/config.yaml"
        config.write_text(re.sub(r'(\n  date: )"[^"]*"', r'\1""', config.read_text(encoding="utf-8")), encoding="utf-8")
        self.assertEqual(len(manuscript.config_version(self.root)), 1)


class TestStamp(ScratchReport):
    def stamped(self) -> None:
        (self.root / manuscript.PDF).parent.mkdir(parents=True, exist_ok=True)
        (self.root / manuscript.PDF).write_bytes(b"%PDF-1.7 planted\n")
        manuscript.stamp(self.root, "0" * 40)

    def test_fresh_stamp_passes(self) -> None:
        self.stamped()
        self.assertEqual(manuscript.check_stamp(self.root), [])

    def test_source_edit_makes_the_pdf_stale(self) -> None:
        self.stamped()
        self.section("# Planted\n\nA new paragraph.\n")
        self.assertIn("older than its sources", " ".join(manuscript.check_stamp(self.root)))

    def test_design_edit_makes_the_pdf_stale(self) -> None:
        # The study design builds the route headers in the PDF, so its bytes are part of the stamp.
        self.stamped()
        path = self.root / "src/icoop/design.py"
        text = path.read_text(encoding="utf-8")
        self.assertIn('"co-op green"', text)
        path.write_text(text.replace('"co-op green"', '"co-op greenX"', 1), encoding="utf-8")
        self.assertIn("older than its sources", " ".join(manuscript.check_stamp(self.root)))

    def test_source_inventory_includes_the_design_module(self) -> None:
        names = {p.relative_to(self.root).as_posix() for p in manuscript.source_files(self.root)}
        self.assertIn("src/icoop/design.py", names)

    def test_replaced_pdf_fails(self) -> None:
        self.stamped()
        (self.root / manuscript.PDF).write_bytes(b"%PDF-1.7 another\n")
        self.assertIn("is not the PDF the stamp records", " ".join(manuscript.check_stamp(self.root)))

    def test_missing_pdf_fails(self) -> None:
        self.assertEqual(len(manuscript.check_stamp(self.root)), 1)


def _check_render():
    spec = importlib.util.spec_from_file_location("check_render", ROOT / "scripts/report/check_render.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestLeakCheck(unittest.TestCase):
    """The render check's leak classes, each planted in text it must refuse."""

    def setUp(self) -> None:
        self.cr = _check_render()

    def assertLeaks(self, text: str, fragment: str) -> None:
        found = " ".join(self.cr.leaks(text, ""))
        self.assertIn(fragment, found)

    def test_clean_text_passes(self) -> None:
        self.assertEqual(self.cr.leaks("Co-op routes cost more per call; see the method section.", ""), [])

    def test_host_path(self) -> None:
        self.assertLeaks("written to /" + "Users/someone/report.pdf", "absolute host path")

    def test_email(self) -> None:
        self.assertLeaks("contact member" + "@" + "example.org for access", "email address")

    def test_credential(self) -> None:
        self.assertLeaks("key " + "sk-" + "A" * 24, "credential")

    def test_private_repository_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            metadata = root / ".docxology"
            metadata.mkdir()
            (metadata / "manifest.toml").write_text(
                'owner = "archive"\nrepo_name = "private-study"\n', encoding="utf-8"
            )
            self.assertEqual(self.cr.private_names(root), ["archive/private-study", "private-study"])
            found = self.cr.leaks("see private-study", "github.com/archive/private-study", root=root)
            self.assertTrue(any("'private-study' in the PDF text" in msg for msg in found))
            self.assertTrue(any("'archive/private-study' in the PDF bytes" in msg for msg in found))

    def test_only_the_minimal_public_archive_can_omit_the_owner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            metadata = root / ".docxology"
            metadata.mkdir()
            manifest = metadata / "manifest.toml"
            lock = metadata / ".sidecar-lock.toml"
            manifest.write_text(
                'schema_version = 1\nrepo_id = "inference-coop-study"\nrepo_name = "inference-coop-study"\n'
                'owner = ""\norcid = ""\ntags = []\nlicense_note = ""\n', encoding="utf-8"
            )
            lock.write_text(
                'schema_version = 2\nmode = "plain"\nrecipients = []\n[sealed_files]\n[recipient_meta]\n',
                encoding="utf-8",
            )
            self.assertEqual(self.cr.leaks("inference-coop-study", "", root=root), [])
            original = manifest.read_text(encoding="utf-8")
            for altered in (original.replace("inference-coop-study", "unknown"), original + 'extra = 1\n',
                            original.replace("schema_version = 1", "schema_version = true")):
                manifest.write_text(altered, encoding="utf-8")
                with self.assertRaises(SystemExit):
                    self.cr.private_names(root)
            manifest.write_text(original, encoding="utf-8")
            lock.write_text('mode = "sealed"\n', encoding="utf-8")
            with self.assertRaises(SystemExit):
                self.cr.private_names(root)
            lock.unlink()
            with self.assertRaises(SystemExit):
                self.cr.private_names(root)

    def test_a_public_copy_guards_no_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.cr.private_names(Path(tmp)), [])

    def test_model_output_sentence(self) -> None:
        sentence = "This planted answer sentence is long enough to count as quoted model output."
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "records.jsonl").write_text(json.dumps({"text": sentence}) + "\n", encoding="utf-8")
            old = os.environ.get("ICOOP_STUDY_RUN")
            os.environ["ICOOP_STUDY_RUN"] = tmp
            try:
                self.assertLeaks(f"The report says: {sentence}", "model output")
                self.assertEqual(self.cr.leaks("The report quotes nothing.", ""), [])
            finally:
                if old is None:
                    os.environ.pop("ICOOP_STUDY_RUN")
                else:
                    os.environ["ICOOP_STUDY_RUN"] = old


class TestHydrate(unittest.TestCase):
    def setUp(self) -> None:
        spec = importlib.util.spec_from_file_location("hydrate", ROOT / "scripts/report/hydrate.py")
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)

    def test_dollars_are_escaped_outside_code_spans(self) -> None:
        self.assertEqual(self.mod.escape_dollars("$0.39 and `a$b` then $1"), "\\$0.39 and `a$b` then \\$1")
        self.assertEqual(self.mod.escape_dollars("no amount"), "no amount")


class TestFacts(unittest.TestCase):
    """The tracked facts files agree with themselves and with the study's design, and every table
    token is a well-formed pipe table. These read only docs/study/data/, as the report does."""

    def setUp(self) -> None:
        self.facts = manuscript.facts(ROOT)
        self.tokens = manuscript.tokens(ROOT)

    def test_groups_summarize_their_comparisons(self) -> None:
        for g in self.facts["groups"]:
            used = [c for c in self.facts["comparisons"]
                    if c["group"] == g["group"] and not c["thin"] and c["cost_ratio"] is not None]
            self.assertEqual(g["cost_n"], len(used), g["group"])
            self.assertAlmostEqual(g["cost_min"], min(c["cost_ratio"] for c in used), places=5)
            self.assertAlmostEqual(g["cost_max"], max(c["cost_ratio"] for c in used), places=5)

    def test_sensitivity_and_attribution_tokens_are_present(self) -> None:
        tokens = self.tokens
        for name in ("NEAR_PARITY_SENTENCE", "OR_PROV_CALLS", "OR_PROV_ATTRIBUTED", "OR_PROV_DISTINCT",
                     "OR_PROV_MATCHED_PCT", "OR_PROV_ENDPOINT_MEDIAN", "OR_PROV_ENDPOINT_RANGE",
                     "TABLE_PROVIDER_MIX", "TABLE_PROVIDER_PRICES", "ZDR_ROUTE_MODEL"):
            self.assertIn(name, tokens)
        self.assertLessEqual(int(tokens["SCORE_TASK_TIES"]), int(tokens["SCORE_TASK_PAIRS"]))
        self.assertLessEqual(int(tokens["OR_PAID_BELOW_MEDIAN"]), int(tokens["OR_MULTI_ROUTES"]))

    def test_every_group_has_a_token_slug(self) -> None:
        groups = {c["group"] for c in self.facts["comparisons"]}
        self.assertEqual(groups, set(manuscript.GROUP_SLUG))

    def test_the_report_reads_only_its_allow_listed_facts(self) -> None:
        # Held findings stay out because the report never receives them: facts() hands it the
        # allow-listed blocks and nothing else, and the one per-route block it shares with the
        # study's own notes carries the reasoning counts alone. Widening either list is a
        # deliberate change to this test too.
        self.assertEqual(set(manuscript.facts(ROOT)), set(manuscript.REPORT_FACTS))
        reasoning = {"set", "route", "side", "model", "off", "off_reasoned", "on", "on_reasoned"}
        for row in self.facts["reasoned"]:
            self.assertEqual(set(row), reasoning, row)
        for key in self.tokens:
            if key.startswith("REASONED_"):
                self.assertTrue(key.endswith(("_OFF", "_ON", "_OFF_REASONED", "_ON_REASONED")), key)

    def test_the_billing_claim_stops_when_the_held_facts_change(self) -> None:
        # 04_results.md says each co-op call compared paid its listed price and that a held call
        # is left out. Facts that break either half must stop the hydration, not print a false line.
        full = json.loads((ROOT / manuscript.DATA / "facts.json").read_text(encoding="utf-8"))
        coop = next(r["model"] for r in full["design"]["routes"]
                    if r["side"] == "co-op" and r["model"] in full["paid_vs_list"])
        self.assertEqual(self.tokens["COOP_PAID_HELD"].split()[-1].rstrip("s"), "call")
        for change, message in ((lambda f: f["paid_vs_list"][coop].update(below=1),
                                 "every co-op call compared paid list price"),
                                (lambda f: f["paid_vs_list"][coop].update(above=1),
                                 "every co-op call compared paid list price")):
            f = copy.deepcopy(full)
            change(f)
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / manuscript.DATA).mkdir(parents=True)
                (root / manuscript.DATA / "facts.json").write_text(json.dumps(f), encoding="utf-8")
                shutil.copy(ROOT / manuscript.DATA / "pilot.json", root / manuscript.DATA / "pilot.json")
                shutil.copy(ROOT / "VERSION", root / "VERSION")
                (root / manuscript.MANUSCRIPT).mkdir(parents=True)
                shutil.copy(ROOT / manuscript.MANUSCRIPT / "config.yaml", root / manuscript.MANUSCRIPT / "config.yaml")
                with self.assertRaisesRegex(ValueError, "every co-op call compared paid list price"):
                    manuscript.tokens(root)

    def test_public_paid_rows_carry_no_per_route_count(self) -> None:
        # Set against the cached-call counts, a per-route count of calls compared would show
        # which route a held call was left out of; the facts give totals per side instead.
        for model, row in self.facts["paid_vs_list"].items():
            self.assertNotIn("n", row, model)
        self.assertEqual(set(self.facts["paid_calls"]), {"co-op", "openrouter"})

    def test_small_counts_read_as_words(self) -> None:
        self.assertEqual(manuscript.count_words(1, "call"), "one call")
        self.assertEqual(manuscript.count_words(2, "call"), "two calls")
        self.assertEqual(manuscript.count_words(1200, "call"), "1,200 calls")

    def test_endpoint_multiple_tokens_use_distribution_extremes(self) -> None:
        low = float(self.tokens["OR_PROV_ENDPOINT_MULT_MIN"].rstrip("×"))
        median = float(self.tokens["OR_PROV_ENDPOINT_MULT_MEDIAN"].rstrip("×"))
        high = float(self.tokens["OR_PROV_ENDPOINT_MULT_MAX"].rstrip("×"))
        self.assertLess(low, median)
        self.assertLess(median, high)

    def test_deepseek_paid_tokens_match_archived_medians(self) -> None:
        paid = self.facts["paid_vs_list"]
        plain = paid["openrouter/deepseek/deepseek-v4.1-flash"]["median"]
        snapshot = paid["openrouter/deepseek/deepseek-v4.1-flash-1017"]["median"]
        self.assertEqual(self.tokens["OR_PAID_DEEPSEEK_PLAIN"], f"{plain:.2f}×")
        self.assertEqual(self.tokens["OR_PAID_DEEPSEEK_SNAPSHOT"], f"{snapshot:.2f}×")
        self.assertGreater(snapshot, 1)
        self.assertLess(plain, 1)

    def test_single_endpoint_and_tee_claims_match_archived_routes(self) -> None:
        self.assertEqual(self.tokens["OR_SINGLE_ENDPOINT_ROUTES"], "3")
        self.assertEqual(self.tokens["OR_SINGLE_ENDPOINT_AT_LIST"], "2")
        self.assertEqual(self.tokens["OR_SINGLE_ENDPOINT_TEE_MODELS"], "DeepSeek V4.1 Flash and GLM 5.3 Flash")
        self.assertEqual(self.tokens["OR_SINGLE_ENDPOINT_OTHER_MODELS"], "Qwen3.5 122B")
        self.assertEqual(self.tokens["OR_TEE_MULTI_MODEL"], "Gemma 4 31B")
        self.assertEqual(self.tokens["OR_TEE_MULTI_ENDPOINTS"], "3")

    def test_introduction_does_not_claim_a_relative_pilot_date(self) -> None:
        intro = (ROOT / "docs/manuscript/01_introduction.md").read_text(encoding="utf-8")
        self.assertNotIn("day before", intro)
        self.assertIn("{{PILOT_DATE}}", intro)

    def test_facts_missing_a_block_fail_loudly(self) -> None:
        with self.assertRaises(KeyError):
            manuscript.report_facts({"design": {}})

    def tokens_with(self, change) -> dict[str, str]:
        full = json.loads((ROOT / manuscript.DATA / "facts.json").read_text(encoding="utf-8"))
        change(full)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "docs", root / "docs", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copy(ROOT / "VERSION", root / "VERSION")
            (root / manuscript.DATA / "facts.json").write_text(json.dumps(full), encoding="utf-8")
            return manuscript.tokens(root)

    def test_reasoned_tokens_do_not_collide_across_routes(self) -> None:
        # Two DeepSeek OpenRouter ids share a set and route; distinct counts must not overwrite.
        def change(full: dict) -> None:
            rows = [r for r in full["reasoned"]
                    if r["set"] == "DeepSeek V4.1 Flash" and r["route"] == "OpenRouter"]
            self.assertEqual(len(rows), 2)
            rows[0].update(off=70, off_reasoned=1, on=11, on_reasoned=2)
            rows[1].update(off=60, off_reasoned=3, on=10, on_reasoned=4)
        tokens = self.tokens_with(change)
        plain = "REASONED_DEEPSEEK_V4_1_FLASH_OPENROUTER_DEEPSEEK_V4_1_FLASH"
        snapshot = "REASONED_DEEPSEEK_V4_1_FLASH_OPENROUTER_DEEPSEEK_V4_1_FLASH_1017"
        self.assertEqual(tokens[f"{plain}_OFF_REASONED"], "1")
        self.assertEqual(tokens[f"{plain}_ON_REASONED"], "2")
        self.assertEqual(tokens[f"{snapshot}_OFF_REASONED"], "3")
        self.assertEqual(tokens[f"{snapshot}_ON_REASONED"], "4")

    def test_cache_discount_claim_follows_gemma_cached_counts(self) -> None:
        def zero(full: dict) -> None:
            for c in full["cached"]:
                if c["set"] == "Gemma 4 31B":
                    c["cached"] = 0
        note = self.tokens_with(zero)["CACHE_DISCOUNT_NOTE"]
        self.assertIn("not affected by a cache discount", note)
        self.assertNotIn("may partly reflect", note)

        def nonzero(full: dict) -> None:
            next(c for c in full["cached"] if c["set"] == "Gemma 4 31B"
                 and c["route"] == design.OR_TEE).update(cached=74)
        self.assertIn("may partly reflect the discount", self.tokens_with(nonzero)["CACHE_DISCOUNT_NOTE"])

    def test_a_wrapped_name_is_not_a_typed_number(self) -> None:
        name = next(s for s in design.SETS if " " in s and any(c.isdigit() for c in s))
        first, rest = name.split(" ", 1)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / manuscript.MANUSCRIPT).mkdir(parents=True)
            (root / manuscript.MANUSCRIPT / "50_wrap.md").write_text(f"# Wrap\n\nOn {first}\n{rest} it ran.\n",
                                                                    encoding="utf-8")
            self.assertEqual(manuscript.scan(root), [])

    def test_design_matches_the_study_module(self) -> None:
        self.assertEqual(self.facts["design"]["sets"], list(design.SETS))
        self.assertEqual([r["model"] for r in self.facts["design"]["routes"]], [a.model for a in design.ARMS])
        self.assertEqual([t["id"] for t in self.facts["design"]["tasks"]], [t.id for t in design.TASKS])

    def test_run_counts_add_up(self) -> None:
        run = self.facts["run"]
        self.assertEqual(run["calls"] - run["ok"], sum(x.get("count", 1) for x in run["failures"]))
        self.assertEqual(len(run["meter_segments"]), len(run["segments"]))

    def test_tables_are_well_formed(self) -> None:
        tables = {k: v for k, v in self.tokens.items() if k.startswith("TABLE_")}
        self.assertTrue(tables)
        for name, text in tables.items():
            rows = text.splitlines()
            widths = {r.count("|") for r in rows}
            self.assertEqual(len(widths), 1, name)
            self.assertGreater(len(rows), 2, name)

    def test_task_cost_cells_are_keyed_by_route_pair(self) -> None:
        # A model can have two OpenRouter ids; a display label does not identify a comparison,
        # the route pair does.
        pairs = [(c["a"], c["b"]) for c in self.facts["comparisons"]]
        self.assertEqual(len(pairs), len(set(pairs)))
        for key in ("TABLE_TASK_COST_A", "TABLE_TASK_COST_B"):
            rows = self.tokens[key].splitlines()[2:]
            self.assertEqual(len(rows), len(pairs))
        self.assertLessEqual(int(self.tokens["TASK_CELLS_DEARER"]), int(self.tokens["TASK_CELLS"]))
        self.assertLessEqual(int(self.tokens["LIST_ABOVE_IN"]), int(self.tokens["LIST_PAIRS"]))

    def test_pilot_ratios_name_real_arms(self) -> None:
        pilot = json.loads((ROOT / manuscript.DATA / "pilot.json").read_text(encoding="utf-8"))
        models = {a["model"] for a in pilot["arms"]}
        self.assertTrue(pilot["ratios"])
        for r in pilot["ratios"]:
            self.assertIn(r["a"], models)
            self.assertGreater(r["cost_ratio"], 0)

    def test_facts_hold_no_text_paths_or_addresses(self) -> None:
        for name in ("facts.json", "pilot.json"):
            text = (ROOT / manuscript.DATA / name).read_text(encoding="utf-8")
            self.assertNotIn('"text"', text, name)
            self.assertIsNone(re.search(r"/(Users|Volumes|home|private)/", text), name)
            self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text), name)



class TestCrossReferences(unittest.TestCase):
    """The numbered parts of the report: every reference has a target, and every figure the
    sections place is drawn by the figure script and described in the alt-text file."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.text = "\n".join(p.read_text(encoding="utf-8") for p in manuscript.sections(ROOT))

    def labels(self, kind: str) -> set[str]:
        return set(re.findall(r"\{#(" + kind + r":[\w-]+)", self.text)) | set(
            re.findall(r"#(" + kind + r":[\w-]+)\b", self.text))

    def test_every_reference_has_a_target(self) -> None:
        for kind in ("def", "eq", "fig", "tbl", "sec"):
            cited = set(re.findall(r"@(" + kind + r":[\w-]+)", self.text))
            self.assertTrue(cited, kind)
            self.assertEqual(cited - self.labels(kind), set(), kind)

    def test_every_definition_and_equation_is_cited(self) -> None:
        # Every equation sits in a definition, and every definition is cited, directly or through
        # one of its own equations, so no formalism stands unread.
        cited = set(re.findall(r"@((?:def|eq):[\w-]+)", self.text))
        blocks = re.findall(r"^::: \{\.definition #(def:[\w-]+)[^}]*\}\n(.*?)^:::$", self.text, re.M | re.S)
        self.assertEqual({d for d, _ in blocks}, self.labels("def"))
        inside = set()
        for label, body in blocks:
            own = set(re.findall(r"\{#(eq:[\w-]+)\}", body))
            inside |= own
            self.assertTrue(label in cited or own & cited, label)
        self.assertEqual(self.labels("eq") - inside, set())

    def test_the_reproduction_section_points_to_the_configured_archive_and_doi(self) -> None:
        tokens = manuscript.tokens(ROOT)
        self.assertEqual(tokens["ARCHIVE_URL"], manuscript.config_field(ROOT, "repository_url"))
        self.assertEqual(tokens["DOI"], manuscript.config_field(ROOT, "doi"))
        self.assertTrue(tokens["ARCHIVE_URL"].startswith("https://github.com/"))
        section = (ROOT / "docs/manuscript/08_reproduction.md").read_text(encoding="utf-8")
        self.assertIn("{{ARCHIVE_URL}}", section)
        self.assertIn("{{DOI}}", section)

    def test_the_cover_counts_with_the_reports_own_functions(self) -> None:
        # The cover's headline, its tallies and its bar colors use the rule and counts the tokens and the
        # table of leads use; the figure script types no threshold of its own.
        script = (ROOT / "scripts/report/figures.py").read_text(encoding="utf-8")
        imported = re.search(r"from icoop\.manuscript import \([^\n]*\n(.*?)\)", script, re.S)
        self.assertIsNotNone(imported)
        for name in ("coop_cost_counts", "coop_lead_counts", "lead", "LEAD_MEASURES"):
            self.assertRegex(imported.group(1), rf"\b{name}\b")
        self.assertIn("coop_lead_counts(f)", script)
        self.assertIn("coop_cost_counts(f)", script)
        self.assertIn('f["noise_ratio"]', script)
        self.assertRegex(script, r"lead\(c, measure, band\)")
        f = manuscript.facts(ROOT)
        leads = manuscript.coop_lead_counts(f)
        tokens = manuscript.tokens(ROOT)
        for measure, key in (("cost", "COST"), ("time", "TIME"), ("ttft", "TTFT"), ("score", "SCORE")):
            t = leads[measure]
            self.assertEqual(t["openrouter"] + t["co-op"] + t["neither"], t["total"])
            for side, suffix in (("openrouter", "OR"), ("co-op", "COOP"), ("neither", "NEITHER")):
                self.assertEqual(tokens[f"LEAD_{key}_{suffix}"], manuscript.count_or_none(t[side]))
        # OpenRouter's cost lead is the co-op being dearer overall and in every round.
        self.assertEqual(leads["cost"]["openrouter"], manuscript.coop_cost_counts(f)["every_round"])
        counts = manuscript.coop_cost_counts(f)
        tokens = manuscript.tokens(ROOT)
        self.assertEqual(tokens["COOP_VS_OR"], manuscript.num(counts["total"]))
        self.assertEqual(tokens["COOP_DEARER"], manuscript.num(counts["dearer"]))
        self.assertEqual(tokens["COOP_DEARER_EVERY_ROUND"], manuscript.num(counts["every_round"]))
        self.assertLessEqual(counts["every_round"], counts["dearer"])
        self.assertLessEqual(counts["dearer"], counts["total"])

    def test_figures_alt_text_and_script_agree(self) -> None:
        placed = dict(re.findall(r"\]\(\.\./\.\./output/figures/(fig_[\w]+\.png)\)\{#(fig:[\w-]+)", self.text))
        alt = json.loads((ROOT / "docs/manuscript/figure_alt.json").read_text(encoding="utf-8"))
        self.assertEqual(set(placed.values()), set(alt))
        script = (ROOT / "scripts/report/figures.py").read_text(encoding="utf-8")
        drawn = set(re.findall(r'save\(fig, "(fig_\w+\.png)"\)', script))
        self.assertEqual(set(placed), drawn)
        for name in drawn:  # each figure function is called from main()
            self.assertIn(name.removesuffix(".png") + "(f)", script)

    def test_the_cover_is_drawn_and_described(self) -> None:
        image = manuscript.config_field(ROOT, "image")
        script = (ROOT / "scripts/report/figures.py").read_text(encoding="utf-8")
        self.assertIn(f'save(fig, "{Path(image).name}"', script)
        self.assertIn("fig_cover(f)", script)
        self.assertTrue(manuscript.alt_texts(ROOT)["cover"].strip())
        self.assertEqual(Path(image).parent, Path("figures"))  # the renderer finds it under output/

    def test_no_sentence_opens_with_a_reference(self) -> None:
        # pandoc-crossref writes "fig.", "tbl.", "sec." and "eq." in lower case.
        prose = re.sub(r"```.*?```", "", self.text, flags=re.S)
        self.assertIsNone(re.search(r"(\A|\n\s*\n|[.!?]\s+)\[?@(fig|tbl|sec|eq):", prose))


if __name__ == "__main__":
    unittest.main()
