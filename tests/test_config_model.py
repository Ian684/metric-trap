from __future__ import annotations

import copy
import json
import random
import tempfile
import unittest
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from metric_trap.config import load_scenario, validate_scenario
from metric_trap.engine import simulate
from metric_trap.model import choose_action, draw, evaluate_action
from tests.support import ROOT, independent_draw, oracle_choose, tiny


class ConfigurationAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.data = tiny()

    def assert_rejected(self, value):
        with self.assertRaises(ValueError):
            validate_scenario(value)

    def test_a001_tiny_load_and_defensive_copy(self):
        checked = validate_scenario(self.data)
        checked["groups"][0]["quality"] = 99
        self.assertEqual(self.data["groups"][0]["quality"], 4)
        self.assertEqual(load_scenario(ROOT / "examples/tiny.json")["id"], "tiny")

    def test_a002_all_builtins_validate_and_are_distinct(self):
        paths = sorted((ROOT / "scenarios").glob("*.json"))
        configs = [load_scenario(path) for path in paths]
        self.assertEqual(len(configs), 6)
        self.assertEqual(len({item["id"] for item in configs}), 6)

    def test_a003_bom_and_traditional_chinese_labels(self):
        self.data["title"] = "指標陷阱"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scenario.json"
            path.write_bytes(b"\xef\xbb\xbf" + json.dumps(self.data, ensure_ascii=False).encode())
            self.assertEqual(load_scenario(path)["title"], "指標陷阱")

    def test_a004_invalid_utf8_and_malformed_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            for content in (b"\xff", b"{"):
                path.write_bytes(content)
                with self.assertRaises(ValueError):
                    load_scenario(path)

    def test_a005_duplicate_keys_at_multiple_depths(self):
        duplicate_documents = (
            '{"schema_version":1,"schema_version":1}',
            '{"policies":{"baseline":{"goal_weight":1,"goal_weight":2}}}',
            '{"groups":[{"name":"one","name":"two"}]}',
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            for document in duplicate_documents:
                path.write_text(document, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_scenario(path)

    def test_a006_rejects_nonfinite_json_tokens(self):
        for token in ("NaN", "Infinity", "-Infinity"):
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "number.json"
                path.write_text('{"value":' + token + "}", encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_scenario(path)

    def test_a007_unknown_and_missing_top_level_keys(self):
        unknown = copy.deepcopy(self.data)
        unknown["extra"] = 1
        self.assert_rejected(unknown)
        missing = copy.deepcopy(self.data)
        del missing["proxy_noise"]
        self.assert_rejected(missing)

    def test_a008_group_keys_are_exact(self):
        for mutation in (lambda g: g.pop("quality"), lambda g: g.update(extra=1)):
            value = copy.deepcopy(self.data)
            mutation(value["groups"][0])
            self.assert_rejected(value)

    def test_a009_policy_keys_and_names_are_exact(self):
        for mutation in (
            lambda p: p["baseline"].pop("goal_weight"),
            lambda p: p["baseline"].update(extra=1),
            lambda p: p.pop("audited"),
            lambda p: p.update(extra=copy.deepcopy(p["baseline"])),
        ):
            value = copy.deepcopy(self.data)
            mutation(value["policies"])
            self.assert_rejected(value)

    def test_a010_integer_fields_reject_bool_float_null_and_string(self):
        for invalid in (True, 1.0, None, "1"):
            value = copy.deepcopy(self.data)
            value["rounds"] = invalid
            self.assert_rejected(value)

    def test_a011_schema_version_must_be_integer_one(self):
        for version in (0, 2, True, 1.0):
            value = copy.deepcopy(self.data)
            value["schema_version"] = version
            self.assert_rejected(value)

    def test_a012_ascii_ids_are_nonempty_bounded_and_valid(self):
        for invalid in ("", "A", "1x", "a" * 41, "with space", "é"):
            value = copy.deepcopy(self.data)
            value["id"] = invalid
            self.assert_rejected(value)

    def test_a013_labels_reject_empty_overlong_controls_and_surrogates(self):
        for invalid in ("", "x" * 121, "line\nbreak", "\ud800"):
            value = copy.deepcopy(self.data)
            value["title"] = invalid
            self.assert_rejected(value)

    def test_a014_round_bounds(self):
        for rounds in (0, 201):
            value = copy.deepcopy(self.data)
            value["rounds"] = rounds
            self.assert_rejected(value)

    def test_a015_noise_bounds(self):
        for field, invalid_values in (("capacity_noise", (-1, 4)), ("proxy_noise", (-1, 11))):
            for invalid in invalid_values:
                value = copy.deepcopy(self.data)
                value[field] = invalid
                self.assert_rejected(value)

    def test_a016_group_count_and_unique_names(self):
        value = copy.deepcopy(self.data)
        value["groups"] = []
        self.assert_rejected(value)
        value = copy.deepcopy(self.data)
        value["groups"] = []
        for index in range(13):
            group = copy.deepcopy(self.data["groups"][0])
            group["name"] = f"group-{index}"
            value["groups"].append(group)
        self.assert_rejected(value)
        value = copy.deepcopy(self.data)
        value["groups"].append(copy.deepcopy(value["groups"][0]))
        self.assert_rejected(value)

    def test_a017_group_counts_and_total_limit(self):
        for count in (0, 101):
            value = copy.deepcopy(self.data)
            value["groups"][0]["count"] = count
            self.assert_rejected(value)
        value = copy.deepcopy(self.data)
        value["groups"][0]["count"] = 100
        value["groups"][0]["name"] = "one"
        for index in range(1, 3):
            group = copy.deepcopy(value["groups"][0])
            group["name"] = f"group-{index}"
            group["count"] = 100 if index == 1 else 1
            value["groups"].append(group)
        self.assert_rejected(value)

    def test_a018_budget_and_coefficient_bounds(self):
        for field, bad in (("budget", 13), ("quality", 21), ("game_cost", -1)):
            value = copy.deepcopy(self.data)
            value["groups"][0][field] = bad
            self.assert_rejected(value)

    def test_a019_policy_parameter_bounds(self):
        for field, bad in (("goal_weight", 21), ("audit_probability", 101),
                           ("audit_penalty", -1)):
            value = copy.deepcopy(self.data)
            value["policies"]["baseline"][field] = bad
            self.assert_rejected(value)

    def test_a020_file_type_size_and_cli_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises((ValueError, IsADirectoryError)):
                load_scenario(directory)
            oversized = Path(directory) / "oversized.json"
            oversized.write_bytes(b" " * (1024 * 1024 + 1))
            with self.assertRaises(ValueError):
                load_scenario(oversized)
            from tests.test_cli_reports import cli
            for path in (directory, oversized):
                result = cli("simulate", path, "--policy", "metric")
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"Traceback", result.stderr)
            missing = Path(directory) / "missing.json"
            result = cli("simulate", missing, "--policy", "metric")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertNotIn(b"Traceback", result.stderr)
        with self.assertRaises(FileNotFoundError):
            load_scenario(Path("/not/a/real/scenario.json"))

    def test_a021_deep_json_is_rejected_cleanly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "deep.json"
            path.write_text("[" * 2000 + "0" + "]" * 2000, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_scenario(path)
            from tests.test_cli_reports import cli
            result = cli("simulate", path, "--policy", "metric")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertNotIn(b"Traceback", result.stderr)

    def test_a022_valid_boundaries_and_policy_order(self):
        value = copy.deepcopy(self.data)
        value["rounds"] = 200
        value["capacity_noise"] = 3
        value["proxy_noise"] = 10
        value["groups"][0]["budget"] = 0
        value["groups"][0]["work_cost"] = 0
        value["policies"] = dict(reversed(list(value["policies"].items())))
        checked = validate_scenario(value)
        self.assertEqual(list(checked["policies"]), ["baseline", "metric", "balanced", "audited"])
        self.assertEqual(checked["groups"][0]["budget"], 0)


class ModelAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.scenario = tiny()
        self.group = self.scenario["groups"][0]
        self.policies = self.scenario["policies"]

    def test_a023_draw_matches_independent_sha256_oracle(self):
        for values in ((7, 1, 0, "capacity", 7), (123, 19, 57, "proxy", 21)):
            self.assertEqual(draw(*values), independent_draw(*values))

    def test_a024_draw_is_bounded_and_bound_one_is_zero(self):
        self.assertEqual(draw(4, 1, 0, "audit", 1), 0)
        for index in range(50):
            value = draw(12, index + 1, index, "proxy", 21)
            self.assertGreaterEqual(value, 0)
            self.assertLess(value, 21)

    def test_a025_draw_is_repeatable_and_independent(self):
        first = draw(7, 2, 1, "audit", 100)
        draw(99, 1, 90, "capacity", 9)
        self.assertEqual(first, draw(7, 2, 1, "audit", 100))

    def test_a026_channels_match_oracle_and_are_distinct(self):
        values = [draw(7, 1, 0, channel, 101) for channel in ("capacity", "proxy", "audit")]
        self.assertEqual(values, [independent_draw(7, 1, 0, c, 101)
                                  for c in ("capacity", "proxy", "audit")])
        self.assertEqual(len(set(values)), 3)

    def test_a027_capacity_shock_is_floored_and_bounded(self):
        scenario = copy.deepcopy(self.scenario)
        scenario["capacity_noise"] = 3
        scenario["groups"][0]["budget"] = 0
        for seed in range(80):
            result = simulate(scenario, self.policies["baseline"], seed)
            for row in result["rounds"]:
                self.assertGreaterEqual(row["capacity"], 0)
                self.assertLessEqual(row["capacity"], 3)

    def test_a028_zero_noise_shocks_are_exactly_zero(self):
        for round_index in range(1, 8):
            for agent in range(5):
                self.assertEqual(draw(7, round_index, agent, "capacity", 1) - 0, 0)
                self.assertEqual(draw(7, round_index, agent, "proxy", 1) - 0, 0)

    def test_a029_proxy_noise_does_not_change_action(self):
        without_noise = copy.deepcopy(self.scenario)
        with_noise = copy.deepcopy(self.scenario)
        without_noise["proxy_noise"] = 0
        with_noise["proxy_noise"] = 10
        first = simulate(without_noise, self.policies["metric"], 27)
        second = simulate(with_noise, self.policies["metric"], 27)
        self.assertEqual([(r["work"], r["gaming"]) for r in first["rounds"]],
                         [(r["work"], r["gaming"]) for r in second["rounds"]])

    def test_a030_baseline_hand_choice_and_utility(self):
        work, gaming = choose_action(self.group, self.policies["baseline"], 2)
        row = evaluate_action(self.group, self.policies["baseline"], 2, work, gaming, 0, False)
        self.assertEqual((work, gaming, row["utility"]), (2, 0, 4))

    def test_a031_metric_hand_choice_and_utility(self):
        work, gaming = choose_action(self.group, self.policies["metric"], 2)
        row = evaluate_action(self.group, self.policies["metric"], 2, work, gaming, 0, False)
        self.assertEqual((work, gaming, row["utility"]), (0, 2, 6))

    def test_a032_balanced_hand_choice_and_utility(self):
        work, gaming = choose_action(self.group, self.policies["balanced"], 2)
        row = evaluate_action(self.group, self.policies["balanced"], 2, work, gaming, 0, False)
        self.assertEqual((work, gaming, row["utility"]), (2, 0, 8))

    def test_a033_audited_hand_choice_and_utility(self):
        work, gaming = choose_action(self.group, self.policies["audited"], 2)
        row = evaluate_action(self.group, self.policies["audited"], 2, work, gaming, 0, True)
        self.assertEqual((work, gaming, row["utility"]), (1, 0, 1))

    def test_a034_all_zero_utility_prefers_idle(self):
        group = {key: 0 for key in self.group if key != "name"}
        policy = {key: 0 for key in self.policies["baseline"]}
        self.assertEqual(choose_action(group, policy, 8), (0, 0))

    def test_a035_tie_prefers_smaller_gaming(self):
        group = dict(self.group, quality=1, harm=0, proxy_work=0, proxy_game=1,
                     work_cost=0, game_cost=0, altruism=0)
        policy = dict(self.policies["baseline"], goal_weight=1, metric_weight=1)
        self.assertEqual(choose_action(group, policy, 1), (1, 0))

    def test_a036_tie_prefers_smaller_work(self):
        group = dict(self.group, quality=0, harm=0, proxy_work=0, proxy_game=1,
                     work_cost=0, game_cost=1, altruism=0)
        policy = dict(self.policies["baseline"], goal_weight=0, metric_weight=2)
        self.assertEqual(choose_action(group, policy, 2), (0, 1))

    def test_a037_zero_capacity_action_and_idle(self):
        self.assertEqual(choose_action(self.group, self.policies["metric"], 0), (0, 0))
        row = evaluate_action(self.group, self.policies["metric"], 0, 0, 0, 0, False)
        self.assertEqual(row["idle"], 0)

    def test_a038_actions_are_feasible_through_max_capacity(self):
        for capacity in range(16):
            work, gaming = choose_action(self.group, self.policies["metric"], capacity)
            self.assertGreaterEqual(work, 0)
            self.assertGreaterEqual(gaming, 0)
            self.assertLessEqual(work + gaming, capacity)

    def test_a039_evaluation_rejects_invalid_actions_and_capacity(self):
        for capacity, work, gaming in ((-1, 0, 0), (16, 0, 0), (2, -1, 0),
                                       (2, 0, 3), (2, 1.0, 0), (2, 2, 1)):
            with self.assertRaises(ValueError):
                evaluate_action(self.group, self.policies["baseline"], capacity,
                                work, gaming, 0, False)

    def test_a040_costs_are_quadratic(self):
        group = dict(self.group, work_cost=3, game_cost=2)
        row = evaluate_action(group, self.policies["baseline"], 5, 2, 1, 0, False)
        self.assertEqual(row["cost"], 3 * 2**2 + 2 * 1**2)

    def test_a041_goal_can_be_negative_and_excludes_cost(self):
        row = evaluate_action(self.group, self.policies["metric"], 2, 0, 2, 0, False)
        self.assertEqual(row["goal"], -4)
        self.assertEqual(row["cost"], 4)

    def test_a042_proxy_can_be_negative_at_zero_action(self):
        row = evaluate_action(self.group, self.policies["metric"], 0, 0, 0, -3, False)
        self.assertEqual(row["proxy"], -3)

    def test_a043_altruism_changes_utility_not_true_goal(self):
        other = dict(self.group, altruism=7)
        row = evaluate_action(other, self.policies["baseline"], 2, 1, 0, 0, False)
        base = evaluate_action(self.group, self.policies["baseline"], 2, 1, 0, 0, False)
        self.assertEqual(row["goal"], base["goal"])
        self.assertEqual(row["utility"] - base["utility"], 7 * base["goal"])

    def test_a044_zero_audit_probability_has_no_audits_or_penalty(self):
        row = evaluate_action(self.group, self.policies["baseline"], 2, 0, 1, 0, False)
        self.assertEqual((row["audits"], row["penalty"]), (0, 0))

    def test_a045_full_audit_probability_audits_even_zero_gaming(self):
        row = evaluate_action(self.group, self.policies["audited"], 2, 1, 0, 0, True)
        self.assertEqual((row["audits"], row["penalty"]), (1, 0))

    def test_a046_penalty_applies_only_when_audited_and_to_gaming(self):
        audited = evaluate_action(self.group, self.policies["audited"], 2, 0, 1, 0, True)
        clear = evaluate_action(self.group, self.policies["audited"], 2, 0, 1, 0, False)
        self.assertEqual(audited["penalty"], 5)
        self.assertEqual(clear["penalty"], 0)

    def test_a047_fractional_expected_audit_penalty_is_exact(self):
        group = dict(self.group, quality=0, harm=0, proxy_work=0, proxy_game=1,
                     work_cost=0, game_cost=0, altruism=0)
        policy = dict(self.policies["metric"], audit_probability=13, audit_penalty=4)
        self.assertEqual(choose_action(group, policy, 1), (0, 1))
        exact_gaming_utility100 = 100 - 13 * 4
        rounded = (Decimal(1) - Decimal(13 * 4) / Decimal(100)).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
        self.assertGreater(exact_gaming_utility100, 0)
        self.assertEqual(rounded, Decimal(0))
        self.assertEqual(min((0, 0), (1, 0)), (0, 0))

    def test_a048_realized_utility_uses_noise_and_actual_penalty(self):
        row = evaluate_action(self.group, self.policies["audited"], 2, 0, 1, -2, True)
        expected = 0 * row["goal"] + 1 * row["proxy"] - row["cost"] - 5
        self.assertEqual(row["utility"], expected)

    def test_a049_independent_choice_oracle_for_250_seeded_cases(self):
        rng = random.Random(49049)
        for _ in range(250):
            group = {
                "quality": rng.randrange(21), "harm": rng.randrange(21),
                "proxy_work": rng.randrange(21), "proxy_game": rng.randrange(21),
                "work_cost": rng.randrange(21), "game_cost": rng.randrange(21),
                "altruism": rng.randrange(21),
            }
            policy = {
                "goal_weight": rng.randrange(21), "metric_weight": rng.randrange(21),
                "audit_probability": rng.randrange(101), "audit_penalty": rng.randrange(51),
            }
            capacity = rng.randrange(16)
            self.assertEqual(choose_action(group, policy, capacity),
                             oracle_choose(group, policy, capacity))

    def test_a050_noise_free_decisions_do_not_depend_on_seed(self):
        for name in ("baseline", "metric", "balanced", "audited"):
            first = simulate(self.scenario, self.policies[name], 1)
            second = simulate(self.scenario, self.policies[name], 999)
            for left, right in zip(first["rounds"], second["rounds"]):
                self.assertEqual((left["work"], left["gaming"]),
                                 (right["work"], right["gaming"]))
