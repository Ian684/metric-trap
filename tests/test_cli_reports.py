from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from metric_trap.experiments import run_experiment
from metric_trap.reports import render_csv, render_html, render_json, render_text
from tests.support import ROOT, tiny


def cli(*arguments, cwd=None):
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT) + os.pathsep + environment.get("PYTHONPATH", "")
    return subprocess.run(
        [sys.executable, "-m", "metric_trap", *map(str, arguments)],
        cwd=cwd or ROOT,
        env=environment,
        capture_output=True,
        timeout=30,
        check=False,
    )


class CliAcceptanceTests(unittest.TestCase):
    def test_a090_list_is_sorted_and_works_from_arbitrary_cwd(self):
        with tempfile.TemporaryDirectory() as directory:
            result = cli("list", cwd=directory)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.decode("utf-8").splitlines(), [
            "ai-evaluation", "aligned-control", "education", "research", "security", "software"
        ])
        self.assertEqual(result.stderr, b"")

    def test_a091_cli_defaults_to_seed_seven_one_rep_and_text(self):
        result = cli("simulate", ROOT / "examples/tiny.json", "--policy", "metric")
        text = result.stdout.decode("utf-8")
        self.assertEqual(result.returncode, 0)
        self.assertIn("mode=simulate | seed=7 | replicates=1", text)
        self.assertTrue(text.startswith("Metric Trap |"))
        self.assertFalse(text.lstrip().startswith("{"))

    def test_a092_compare_json_matches_golden_without_error(self):
        result = cli("compare", ROOT / "examples/tiny.json", "--seed", "7", "--format", "json")
        expected = json.loads((ROOT / "examples/expected.json").read_text(encoding="utf-8"))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(json.loads(result.stdout.decode("utf-8")), expected)

    def test_a093_compare_csv_matches_golden_bytes(self):
        result = cli("compare", ROOT / "examples/tiny.json", "--seed", "7", "--format", "csv")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, (ROOT / "examples/expected.csv").read_bytes())

    def test_a094_simulate_and_sweep_cli_schemas(self):
        simulated = cli("simulate", ROOT / "examples/tiny.json", "--policy", "metric",
                        "--format", "json")
        swept = cli("sweep", ROOT / "examples/tiny.json", "--policy", "metric",
                    "--weights", "3,1", "--format", "json")
        self.assertEqual(json.loads(simulated.stdout)["variants"][0]["id"], "metric")
        self.assertEqual([item["id"] for item in json.loads(swept.stdout)["variants"]],
                         ["baseline", "metric@1", "metric@3"])

    def test_a095_invalid_format_command_and_required_flags(self):
        for result in (
            cli("simulate", ROOT / "examples/tiny.json", "--policy", "metric", "--format", "xml"),
            cli("unknown"),
            cli("simulate", ROOT / "examples/tiny.json"),
            cli("sweep", ROOT / "examples/tiny.json", "--policy", "metric"),
        ):
            with self.subTest(stderr=result.stderr):
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"Traceback", result.stderr)

    def test_a096_mode_incompatible_flags_and_list_extras_fail(self):
        for result in (
            cli("compare", ROOT / "examples/tiny.json", "--policy", "metric"),
            cli("compare", ROOT / "examples/tiny.json", "--weights", "1"),
            cli("list", "--seed", "7"),
        ):
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")

    def test_a097_help_exits_zero_without_running_simulation(self):
        result = cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn(b"usage:", result.stdout)
        self.assertEqual(result.stderr, b"")

    def test_a098_seed_replicate_and_weight_errors_exit_two(self):
        for args in (
            ("compare", ROOT / "examples/tiny.json", "--seed", "-1"),
            ("compare", ROOT / "examples/tiny.json", "--replicates", "21"),
            ("sweep", ROOT / "examples/tiny.json", "--policy", "metric", "--weights", "1,,2"),
            ("sweep", ROOT / "examples/tiny.json", "--policy", "metric", "--weights", "-1"),
        ):
            result = cli(*args)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertNotIn(b"Traceback", result.stderr)


class ReportAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.report = run_experiment(tiny(), "compare", 7)

    def test_a099_all_renderers_are_stable_with_one_final_lf(self):
        renderers = (render_json, render_csv, render_text, render_html)
        for render in renderers:
            first = render(self.report)
            self.assertEqual(first, render(self.report))
            self.assertTrue(first.endswith("\n"))
            self.assertFalse(first.endswith("\n\n"))
            self.assertNotIn("\r", first)

    def test_a100_json_schema_unicode_and_no_paths_or_timestamps(self):
        report = copy.deepcopy(self.report)
        report["scenario"] = "指標"
        encoded = render_json(report)
        decoded = json.loads(encoded)
        self.assertEqual(list(decoded), [
            "schema_version", "mode", "scenario", "seed", "replicates", "variants", "comparisons"
        ])
        self.assertIn("指標", encoded)
        self.assertNotIn(str(ROOT), encoded)
        self.assertNotIn("timestamp", encoded.lower())

    def test_a101_csv_null_is_empty_and_rows_are_variant_seed_ordered(self):
        report = copy.deepcopy(self.report)
        report["variants"][0]["runs"][0]["summary"]["gaming_share"] = None
        csv_text = render_csv(report)
        rows = csv_text.splitlines()
        self.assertEqual(rows[1].split(",")[1:3], ["baseline", "7"])
        self.assertEqual(rows[-1].split(",")[1:3], ["audited", "7"])
        self.assertTrue(rows[1].endswith(",-8,,8.0000,4.0000"))

    def test_a102_text_has_aggregates_comparisons_and_disclaimer(self):
        text = render_text(self.report)
        self.assertIn("Aggregate:", text)
        for field in ("goal:", "gaming_share:", "proxy_per_decision:", "delta_goal:", "trap_count:"):
            self.assertIn(field, text)
        self.assertIn("Synthetic model only", text)
        self.assertIn("strictly higher proxy", text)

    def test_a103_html_contains_all_aggregate_policy_comparison_run_data(self):
        document = render_html(self.report)
        for field in ("decisions", "capacity", "work", "gaming", "idle", "goal", "proxy",
                      "cost", "audits", "penalty", "utility", "gap", "gaming_share",
                      "goal_per_decision", "proxy_per_decision"):
            self.assertIn(f">{field}<", document)
        for key in ("goal_weight", "metric_weight", "audit_probability", "audit_penalty"):
            self.assertIn(key, document)
        self.assertIn("trap_count", document)
        self.assertIn("Run seed 7", document)
        self.assertIn("Rounds", document)
        self.assertIn("Groups", document)

    def test_a104_html_has_labeled_charts_negative_scores_and_na(self):
        scenario = tiny()
        scenario["groups"][0]["budget"] = 0
        scenario["groups"][0]["proxy_work"] = 0
        scenario["groups"][0]["proxy_game"] = 0
        scenario["groups"][0]["quality"] = 0
        scenario["groups"][0]["harm"] = 1
        scenario["proxy_noise"] = 1
        report = run_experiment(scenario, "simulate", 7, policy_name="metric")
        document = render_html(report)
        self.assertGreaterEqual(document.count("<svg "), 1)
        self.assertIn("Gaming share", document)
        self.assertIn('class="share-chart"', document)
        self.assertIn('class="track"', document)
        self.assertIn("negative point totals extend left", document)
        self.assertIn("N/A when capacity is zero", document)
        self.assertIn(">N/A<", document)
        self.assertIn('fill="#8a5a17"', document)
        self.assertIn(">-2</text>", document)
        self.assertIn(">-2</text>", document)

    def test_a105_html_escapes_untrusted_values_and_has_no_injection_points(self):
        report = copy.deepcopy(self.report)
        report["scenario"] = 'x"><img src=x onerror=alert(1)>'
        report["variants"][0]["id"] = "<script>alert(1)</script>"
        report["variants"][0]["policy"]["goal_weight"] = '"><svg onload=alert(1)>'
        document = render_html(report)
        self.assertNotIn("<script>", document)
        self.assertNotIn("<img src=x", document)
        self.assertNotIn("<svg onload", document)
        tags = re.findall(r"<[A-Za-z][^>]*>", document)
        self.assertFalse(any(re.search(r"\son[a-z]+\s*=", tag, re.IGNORECASE)
                             for tag in tags))
        self.assertNotRegex(document, r"""(?:src|href)\s*=\s*["']https?:""")
        self.assertIn("&lt;script&gt;", document)
        self.assertIn("&quot;&gt;&lt;img", document)

    def test_a106_html_uses_native_disclosures_and_accessible_utf8(self):
        document = render_html(self.report)
        self.assertIn('<meta charset="utf-8">', document)
        self.assertIn("<details", document)
        self.assertIn("<summary>", document)
        self.assertIn('role="img"', document)
        self.assertIn('aria-label=', document)
        self.assertNotIn("<script", document)

    def test_a107_renderers_do_not_mutate_report_or_write_files(self):
        before = copy.deepcopy(self.report)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            for renderer in (render_json, render_csv, render_text, render_html):
                renderer(self.report)
            self.assertEqual(list(path.iterdir()), [])
        self.assertEqual(self.report, before)

    def test_a108_cli_unicode_bytes_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "指標.json"
            result = cli("simulate", path, "--policy", "metric", "--format", "json")
        self.assertEqual(result.returncode, 2)
        self.assertIn("指標.json", result.stderr.decode("utf-8"))

    def test_a109_untrusted_scenario_text_is_not_executed_or_fetched(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "marker"
            scenario = tiny()
            scenario["title"] = (
                "__import__('pathlib').Path(%r).write_text('executed')" % str(marker)
            )
            path = Path(directory) / "scenario.json"
            path.write_text(json.dumps(scenario), encoding="utf-8")
            result = cli("simulate", path, "--policy", "metric", "--format", "json")
            self.assertEqual(result.returncode, 0)
            self.assertFalse(marker.exists())
            self.assertNotIn(b"executed", result.stdout)

    def test_a110_cli_io_and_parse_errors_are_clean(self):
        with tempfile.TemporaryDirectory() as directory:
            malformed = Path(directory) / "invalid.json"
            malformed.write_bytes(b"\xff")
            directory_result = cli("simulate", directory, "--policy", "metric")
            malformed_result = cli("simulate", malformed, "--policy", "metric")
        for result in (directory_result, malformed_result):
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertNotIn(b"Traceback", result.stderr)

    def test_a111_public_imports_are_silent_and_side_effect_free(self):
        with tempfile.TemporaryDirectory() as directory:
            before = list(Path(directory).iterdir())
            result = subprocess.run(
                [sys.executable, "-c",
                 "import metric_trap, metric_trap.config, metric_trap.model, "
                 "metric_trap.engine, metric_trap.analysis, metric_trap.experiments, "
                 "metric_trap.reports, metric_trap.cli, metric_trap.__main__"],
                cwd=ROOT, capture_output=True, timeout=30,
            )
            self.assertEqual(list(Path(directory).iterdir()), before)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr, b"")

    def test_a112_original_golden_and_spec_fixtures_are_unchanged(self):
        expected_hashes = {
            "docs/SPEC.md": "91f44caf7c024dc3448a016119c48a24ecc63e040322274b7680d55fb4becd56",
            "docs/ACCEPTANCE.md": "5001a9492ea53db90ba64a63c8d65bca9de4f59ca65469fbfe03d1a14e04fa9d",
            "examples/expected.json": "d7fdb4f62bf073c22ff338ad92fb8b1f94f397d610a1b2454974f976dd703c3a",
            "examples/expected.csv": "f3b2de0ecb2f49b06c770fd6e46eff1a7a3b29e672e35c5a169ef0753932f1ce",
            "examples/tiny.json": "dda289232cd412eb70e5b9ce6b97acda2e8ee527406d111ed30c903c410745e0",
        }
        for name, expected in expected_hashes.items():
            actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            self.assertEqual(actual, expected, name)
        self.assertEqual(json.loads(render_json(self.report))["scenario"], "tiny")
