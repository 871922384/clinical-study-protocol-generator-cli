"""Unit tests for the clinical protocol generator."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from clinical_protocol_cli import (
    BOUNDARY_EN,
    BOUNDARY_ZH,
    CHECKLIST_SITE,
    DESIGN_KEYS,
    DESIGN_QUERIES,
    DESIGNS,
    EUROPEPMC_QUERIES,
    build_plan,
    build_queries,
    design_site_url,
    diagnostic_accuracy,
    estimate,
    get_design,
    pooled_precision,
    prediction_epv,
    render,
    render_designs_json,
    render_designs_markdown,
    render_designs_tex,
    render_query_markdown,
    render_query_tex,
    single_proportion,
    survival_events,
    term_from_slug,
    two_means,
    two_proportions,
    validate_slug,
)
from clinical_protocol_cli.cli import main

#: Red-line terms that must never appear in any generated artifact.
BANNED_TERMS = (
    "impact factor",
    "影响因子",
    "JCR",
    "中科院分区",
    "CiteScore",
    "Clarivate",
    "SCI 分区",
    "guaranteed cure",
    "包治",
)

TOPICS = {
    "rct": "Remote blood-pressure monitoring",
    "meta-analysis": "Statins for primary prevention",
    "systematic-review": "Nurse-led heart-failure education",
    "cohort": "Night-shift work and cardiometabolic risk",
    "case-control": "Prior statin use and severe infection",
    "cross-sectional": "Burnout prevalence among nurses",
    "diagnostic": "Point-of-care troponin for acute MI",
    "survival": "Immunotherapy and overall survival",
    "prediction-model": "ICU readmission risk model",
    "case-report": "Rare immune reaction after a first dose",
}


def make_plan(design: str, lang: str = "zh", fmt: str = "md", **kwargs) -> str:
    plan = build_plan(
        design,
        TOPICS[design],
        "Adults in the target population",
        "Index exposure or intervention",
        "Comparator or reference",
        "Primary outcome",
        lang=lang,
        mesh_slug="d001281-atrial-fibrillation",
        **kwargs,
    )
    return render(plan, fmt)


class TestCatalogue(unittest.TestCase):
    def test_ten_designs_exact_keys(self):
        self.assertEqual(
            DESIGN_KEYS,
            (
                "rct",
                "meta-analysis",
                "systematic-review",
                "cohort",
                "case-control",
                "cross-sectional",
                "diagnostic",
                "survival",
                "prediction-model",
                "case-report",
            ),
        )

    def test_every_design_has_standard(self):
        for key, design in DESIGNS.items():
            self.assertTrue(design.standards, key)
            self.assertIn(design.standards[0], {"CONSORT", "PRISMA", "STROBE", "STARD", "TRIPOD", "CARE"})

    def test_standard_mapping(self):
        self.assertEqual(get_design("rct").standards, ("CONSORT", "SPIRIT"))
        self.assertEqual(get_design("meta-analysis").standards, ("PRISMA", "PRISMA-P"))
        self.assertEqual(get_design("diagnostic").standards, ("STARD",))
        self.assertEqual(get_design("prediction-model").standards, ("TRIPOD",))
        self.assertEqual(get_design("cross-sectional").standards, ("STROBE",))
        self.assertEqual(get_design("systematic-review").standards, ("PRISMA", "PRISMA-P"))
        self.assertEqual(get_design("case-report").standards, ("CARE",))

    def test_new_designs_have_renderable_metadata(self) -> None:
        for key in ("systematic-review", "case-report"):
            with self.subTest(design=key):
                design = get_design(key)
                self.assertTrue(design.pubmed)
                self.assertTrue(design.europepmc)
                self.assertTrue(design.primary_analysis_en)
                self.assertTrue(design.notes_en)

    def test_case_report_sample_size_is_descriptive(self) -> None:
        result = estimate("case_report")
        self.assertEqual(result.method, "case_report")
        self.assertEqual(result.value, 1)
        self.assertIn("no power calculation", result.detail_en)

    def test_unknown_design_raises(self):
        with self.assertRaises(KeyError):
            get_design("case-series")

    def test_query_fragments_cover_all_designs(self):
        self.assertEqual(set(DESIGN_QUERIES), set(DESIGN_KEYS))
        self.assertEqual(set(EUROPEPMC_QUERIES), set(DESIGN_KEYS))
        for key in DESIGN_KEYS:
            fragment = DESIGN_QUERIES[key]
            self.assertTrue(any(tag in fragment for tag in ("[MeSH Terms]", "[ptyp]", "[tiab]")), key)
            self.assertTrue(fragment.strip())
            self.assertTrue(EUROPEPMC_QUERIES[key].strip())

    def test_design_as_dict_is_json_serialisable(self):
        for design in DESIGNS.values():
            json.dumps(design.as_dict())


class TestQueries(unittest.TestCase):
    def test_pubmed_query_shape(self):
        q = build_queries("rct", "Atrial Fibrillation")
        self.assertTrue(q.pubmed_query.startswith('("Atrial Fibrillation"[MeSH Terms]) AND ('))
        self.assertIn("Randomized Controlled Trial[ptyp]", q.pubmed_query)
        self.assertTrue(q.pubmed_query.endswith(")"))

    def test_pubmed_url_is_encoded(self):
        q = build_queries("cohort", "Diabetes Mellitus")
        self.assertIn("https://pubmed.ncbi.nlm.nih.gov/?term=", q.pubmed_url)
        self.assertNotIn(" ", q.pubmed_url)
        self.assertIn("%5BMeSH%20Terms%5D", q.pubmed_url)

    def test_europepmc_query_shape(self):
        q = build_queries("diagnostic", "Heart Failure")
        self.assertTrue(q.europepmc_query.startswith('MESH:"Heart Failure" AND ('))
        self.assertIn("TITLE_ABS", q.europepmc_query)

    def test_quotes_are_stripped_from_term(self):
        q = build_queries("rct", 'Atrial "Fibrillation"')
        self.assertNotIn('""', q.pubmed_query)

    def test_empty_term_rejected(self):
        with self.assertRaises(ValueError):
            build_queries("rct", "   ")

    def test_slug_validation(self):
        self.assertEqual(validate_slug("d001281-atrial-fibrillation"), "d001281-atrial-fibrillation")
        for bad in ("", "Upper-Case", "trailing-", "-leading", "sp ace"):
            with self.assertRaises(ValueError):
                validate_slug(bad)

    def test_term_from_slug(self):
        self.assertEqual(term_from_slug("d003920-diabetes-mellitus"), "Diabetes Mellitus")
        self.assertEqual(term_from_slug("atrial-fibrillation"), "Atrial Fibrillation")

    def test_site_url_localised(self):
        self.assertEqual(
            design_site_url("rct", "d001281-atrial-fibrillation", "en"),
            "https://global.jikeyan.cn/en/mesh/d001281-atrial-fibrillation/design/rct/",
        )
        self.assertEqual(
            design_site_url("rct", "d001281-atrial-fibrillation", "zh"),
            "https://global.jikeyan.cn/mesh/d001281-atrial-fibrillation/design/rct/",
        )

    def test_query_includes_site_link_only_with_slug(self):
        with_slug = build_queries("cohort", "Diabetes", slug="d003920-diabetes-mellitus")
        without = build_queries("cohort", "Diabetes")
        self.assertIsNotNone(with_slug.site_url)
        self.assertIsNone(without.site_url)


class TestSampleSize(unittest.TestCase):
    def test_two_proportions_positive(self):
        result = two_proportions(0.30, 0.45)
        self.assertGreater(result.value, 0)
        self.assertEqual(result.method, "two_proportions")

    def test_two_proportions_dropout_inflates(self):
        base = two_proportions(0.30, 0.45)
        inflated = two_proportions(0.30, 0.45, dropout=0.2)
        self.assertGreater(inflated.value, base.value)

    def test_two_proportions_rejects_equal_rates(self):
        with self.assertRaises(ValueError):
            two_proportions(0.3, 0.3)

    def test_two_means_scales_with_sd(self):
        small = two_means(0.5, 1.0)
        large = two_means(0.5, 2.0)
        self.assertGreater(large.value, small.value)

    def test_two_means_rejects_nonpositive(self):
        with self.assertRaises(ValueError):
            two_means(0.0, 1.0)

    def test_single_proportion_margin_effect(self):
        wide = single_proportion(0.2, 0.05)
        narrow = single_proportion(0.2, 0.02)
        self.assertGreater(narrow.value, wide.value)

    def test_diagnostic_accuracy_positive(self):
        self.assertGreater(diagnostic_accuracy(0.9, 0.05).value, 0)

    def test_survival_events_increases_as_hr_nears_one(self):
        strong = survival_events(0.5)
        weak = survival_events(0.9)
        self.assertGreater(weak.value, strong.value)

    def test_survival_rejects_hr_one(self):
        with self.assertRaises(ValueError):
            survival_events(1.0)

    def test_prediction_epv_formula(self):
        result = prediction_epv(predictors=10, prevalence=0.2, epv=10)
        self.assertEqual(result.value, 500)

    def test_pooled_precision_needs_two_studies(self):
        with self.assertRaises(ValueError):
            pooled_precision(1)

    def test_estimate_covers_every_design(self):
        for design in DESIGNS.values():
            result = estimate(design.sample_size_method)
            self.assertGreater(result.value, 0, design.key)

    def test_estimate_unknown_method(self):
        with self.assertRaises(ValueError):
            estimate("magic")


class TestRender(unittest.TestCase):
    def test_rct_zh_markdown(self):
        text = make_plan("rct", "zh", "md")
        self.assertIn("# ", text)
        self.assertIn("随机对照试验", text)
        self.assertIn("CONSORT", text)
        self.assertIn("PubMed", text)

    def test_rct_en_markdown(self):
        text = make_plan("rct", "en", "md")
        self.assertIn("Randomized controlled trial", text)
        self.assertIn("Boundary:", text)

    def test_meta_analysis_json(self):
        payload = json.loads(make_plan("meta-analysis", "en", "json"))
        self.assertEqual(payload["design"]["key"], "meta-analysis")
        self.assertIn("PRISMA", payload["design"]["standards"])
        self.assertEqual(payload["schema"], "clinical-protocol/v1")

    def test_cohort_tex_escapes_underscores(self):
        text = make_plan("cohort", "en", "tex")
        self.assertIn(r"\documentclass", text)
        self.assertIn(r"\end{document}", text)

    def test_case_control_markdown_has_strobe(self):
        self.assertIn("STROBE", make_plan("case-control", "zh", "md"))

    def test_cross_sectional_json_pico(self):
        payload = json.loads(make_plan("cross-sectional", "zh", "json"))
        letters = [row["letter"] for row in payload["pico"]]
        self.assertEqual(letters, ["P", "E", "C", "O"])

    def test_diagnostic_pico_has_reference_standard(self):
        payload = json.loads(make_plan("diagnostic", "en", "json"))
        labels = [row["label_en"] for row in payload["pico"]]
        self.assertIn("Reference standard", labels)

    def test_survival_tex_contains_km(self):
        text = make_plan("survival", "en", "tex")
        self.assertIn("Kaplan", text)

    def test_prediction_model_pico_maps_outcome(self):
        payload = json.loads(make_plan("prediction-model", "en", "json"))
        mapping = {row["letter"]: row["value"] for row in payload["pico"]}
        self.assertEqual(mapping["O"], "Primary outcome")
        self.assertEqual(mapping["P"], "Adults in the target population")

    def test_meta_analysis_adds_design_row(self):
        payload = json.loads(make_plan("meta-analysis", "en", "json"))
        self.assertEqual(len(payload["pico"]), 5)

    def test_all_designs_all_languages_all_formats(self):
        for design in DESIGN_KEYS:
            for lang in ("zh", "en"):
                for fmt in ("md", "json", "tex"):
                    text = make_plan(design, lang, fmt)
                    self.assertGreater(len(text), 100, f"{design}/{lang}/{fmt}")
                    if fmt == "json":
                        json.loads(text)

    def test_every_artifact_has_boundary(self):
        for design in DESIGN_KEYS:
            zh = make_plan(design, "zh", "md")
            en = make_plan(design, "en", "md")
            self.assertIn("边界声明", zh)
            self.assertIn("Boundary:", en)

    def test_every_artifact_has_checklist_link(self):
        for design in DESIGN_KEYS:
            self.assertIn(CHECKLIST_SITE, make_plan(design, "en", "md"))

    def test_site_link_rendered(self):
        text = make_plan("rct", "en", "md")
        self.assertIn("https://global.jikeyan.cn/en/mesh/d001281-atrial-fibrillation/design/rct/", text)

    def test_unknown_format_rejected(self):
        plan = build_plan("rct", "T", "", "", "", "")
        with self.assertRaises(ValueError):
            render(plan, "docx")

    def test_designs_listing_all_formats(self):
        self.assertIn("rct", render_designs_markdown("zh"))
        self.assertEqual(len(json.loads(render_designs_json())["designs"]), 10)
        self.assertIn("longtable", render_designs_tex("en"))

    def test_query_listing_all_formats(self):
        q = build_queries("survival", "Neoplasms")
        self.assertIn("PubMed", render_query_markdown(q, "en"))
        self.assertIn("documentclass", render_query_tex(q, "zh"))


class TestCompliance(unittest.TestCase):
    def test_generated_artifacts_have_no_banned_terms(self):
        for design in DESIGN_KEYS:
            for lang in ("zh", "en"):
                for fmt in ("md", "json", "tex"):
                    text = make_plan(design, lang, fmt).lower()
                    for term in BANNED_TERMS:
                        self.assertNotIn(term.lower(), text, f"{term} in {design}/{lang}/{fmt}")

    def test_boundary_states_no_phi(self):
        self.assertIn("PHI", BOUNDARY_ZH)
        self.assertIn("PHI", BOUNDARY_EN)
        self.assertIn("IRB", BOUNDARY_ZH)

    def test_repository_text_has_no_banned_terms(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("README.md", "pyproject.toml"):
            text = (root / name).read_text(encoding="utf-8").lower()
            for term in BANNED_TERMS:
                self.assertNotIn(term.lower(), text, f"{term} in {name}")


class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_generate_exit_zero(self):
        code, out, _ = self.run_cli(
            ["generate", "--design", "rct", "--topic", "T", "--lang", "en"]
        )
        self.assertEqual(code, 0)
        self.assertIn("Randomized controlled trial", out)

    def test_generate_json_stdout(self):
        code, out, _ = self.run_cli(
            ["generate", "--design", "cohort", "--topic", "T", "--format", "json"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["design"]["key"], "cohort")

    def test_generate_unknown_design_exits_two(self):
        with self.assertRaises(SystemExit) as ctx:
            self.run_cli(["generate", "--design", "case-series", "--topic", "T"])
        self.assertEqual(ctx.exception.code, 2)

    def test_generate_missing_topic_exits_two(self):
        with self.assertRaises(SystemExit) as ctx:
            self.run_cli(["generate", "--design", "rct"])
        self.assertEqual(ctx.exception.code, 2)

    def test_pubmed_query_requires_term_or_slug(self):
        code, _, err = self.run_cli(["pubmed-query", "--design", "rct"])
        self.assertEqual(code, 2)
        self.assertIn("--term", err)

    def test_pubmed_query_with_slug(self):
        code, out, _ = self.run_cli(
            ["pubmed-query", "--design", "cohort", "--mesh-slug", "d003920-diabetes-mellitus", "--format", "json"]
        )
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertIn("Diabetes Mellitus", payload["term"])
        self.assertIsNotNone(payload["site_url"])

    def test_designs_command(self):
        code, out, _ = self.run_cli(["designs", "--lang", "en"])
        self.assertEqual(code, 0)
        self.assertIn("prediction-model", out)

    def test_out_file_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "nested" / "protocol.md"
            code, out, _ = self.run_cli(
                ["generate", "--design", "survival", "--topic", "T", "--out", str(target)]
            )
            self.assertEqual(code, 0)
            self.assertEqual(out, "")
            self.assertTrue(target.exists())
            self.assertIn("生存分析", target.read_text(encoding="utf-8"))

    def test_version_flag(self):
        with self.assertRaises(SystemExit) as ctx:
            self.run_cli(["--version"])
        self.assertEqual(ctx.exception.code, 0)

    def test_invalid_lang_exits_two(self):
        with self.assertRaises(SystemExit) as ctx:
            self.run_cli(["designs", "--lang", "fr"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
