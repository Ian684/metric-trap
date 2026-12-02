from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from metric_trap.analysis import aggregate_runs, ratio
from metric_trap.config import ADDITIVE_FIELDS, load_scenario
from metric_trap.engine import simulate
from metric_trap.experiments import (
    MAX_CANDIDATE_EVALUATIONS,
    run_experiment,
    validate_workload,
    workload,
)
from metric_trap.model import draw
from tests.support import ROOT, independent_draw, tiny


class EngineAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.scenario = tiny()
        self.policy = self.scenario["policies"]["metric"]

    def test_a051_run_and_row_schemas_are_exact_and_ordered(self):
        result = simulate(self.scenario, self.policy, 7)
        self.assertEqual(list(result), ["seed", "summary", "rounds", "groups"])
        self.assertEqual(list(result["summary"]), [
            *ADDITIVE_FIELDS, "gap", "gaming_share", "goal_per_decision", "proxy_per_decision"
        ])
        self.assertEqual(list(result["rounds"][0]), ["round", *ADDITIVE_FIELDS])
        self.assertEqual(list(result["groups"][0]), ["group", *ADDITIVE_FIELDS])

    def test_a052_decision_counts_match_agents_and_rounds(self):
        result = simulate(self.scenario, self.policy, 7)
        self.assertTrue(all(row["decisions"] == 1 for row in result["rounds"]))
        self.assertEqual(result["summary"]["decisions"], 2)

    def test_a053_resource_accounting_holds_everywhere(self):
        result = simulate(load_scenario(ROOT / "scenarios/software.json"), self.policy, 12)
        for row in [result["summary"], *result["rounds"], *result["groups"]]:
            self.assertEqual(row["work"] + row["gaming"] + row["idle"], row["capacity"])

    def test_a054_round_sums_equal_run_totals_including_negative_values(self):
        result = simulate(self.scenario, self.policy, 7)
        for field in ADDITIVE_FIELDS:
            self.assertEqual(sum(row[field] for row in result["rounds"]),
                             result["summary"][field])
        self.assertLess(result["summary"]["goal"], 0)

    def test_a055_group_sums_equal_run_totals(self):
        result = simulate(load_scenario(ROOT / "scenarios/education.json"), self.policy, 7)
        for field in ADDITIVE_FIELDS:
            self.assertEqual(sum(row[field] for row in result["groups"]),
                             result["summary"][field])

    def test_a056_group_and_round_order_is_preserved(self):
        scenario = load_scenario(ROOT / "scenarios/software.json")
        result = simulate(scenario, self.policy, 7)
        self.assertEqual([row["group"] for row in result["groups"]],
                         [group["name"] for group in scenario["groups"]])
        self.assertEqual([row["round"] for row in result["rounds"]],
                         list(range(1, scenario["rounds"] + 1)))

    def test_a057_global_agent_index_advances_across_groups(self):
        scenario = copy.deepcopy(self.scenario)
        scenario["groups"][0]["count"] = 1
        second = copy.deepcopy(scenario["groups"][0])
        second["name"] = "two"
        scenario["groups"].append(second)
        scenario["capacity_noise"] = 3
        run = simulate(scenario, scenario["policies"]["baseline"], 42)
        for agent, group_row in enumerate(run["groups"]):
            expected = sum(
                max(0, 2 + independent_draw(42, round_number, agent, "capacity", 7) - 3)
                for round_number in (1, 2)
            )
            self.assertEqual(group_row["capacity"], expected)

    def test_a058_inputs_and_previous_runs_are_not_mutated(self):
        scenario = copy.deepcopy(self.scenario)
        policy = copy.deepcopy(self.policy)
        snapshot = copy.deepcopy(scenario)
        first = simulate(scenario, policy, 7)
        first_snapshot = copy.deepcopy(first)
        simulate(scenario, policy, 8)
        self.assertEqual(scenario, snapshot)
        self.assertEqual(policy, self.policy)
        self.assertEqual(first, first_snapshot)

    def test_a059_same_inputs_are_reproducible(self):
        self.assertEqual(simulate(self.scenario, self.policy, 71),
                         simulate(self.scenario, self.policy, 71))

    def test_a060_seed_changes_noise_on_selected_fixture(self):
        scenario = load_scenario(ROOT / "scenarios/software.json")
        first = simulate(scenario, scenario["policies"]["metric"], 1)
        second = simulate(scenario, scenario["policies"]["metric"], 2)
        self.assertNotEqual(first, second)
        self.assertEqual(second, simulate(scenario, scenario["policies"]["metric"], 2))

    def test_a061_zero_capacity_has_null_gaming_share(self):
        scenario = copy.deepcopy(self.scenario)
        scenario["groups"][0]["budget"] = 0
        scenario["capacity_noise"] = 0
        scenario["proxy_noise"] = 0
        run = simulate(scenario, scenario["policies"]["baseline"], 7)
        self.assertIsNone(run["summary"]["gaming_share"])

    def test_a062_ratio_format_has_four_decimals_and_signs(self):
        self.assertEqual(ratio(1, 8), "0.1250")
        self.assertEqual(ratio(-1, 8), "-0.1250")
        self.assertEqual(ratio(0, 9), "0.0000")

    def test_a063_ratio_half_way_rounding_is_away_from_zero(self):
        self.assertEqual(ratio(1, 20_000), "0.0001")
        self.assertEqual(ratio(-1, 20_000), "-0.0001")
        self.assertEqual(ratio(1, 2), "0.5000")

    def test_a064_gap_is_proxy_minus_goal_even_when_negative(self):
        summary = simulate(self.scenario, self.scenario["policies"]["baseline"], 7)["summary"]
        self.assertEqual(summary["gap"], summary["proxy"] - summary["goal"])
        self.assertLess(summary["gap"], 0)

    def test_a065_pooled_ratios_are_recomputed_from_additive_sums(self):
        first = {field: 0 for field in ADDITIVE_FIELDS}
        second = {field: 0 for field in ADDITIVE_FIELDS}
        first.update(decisions=1, capacity=3, gaming=1, goal=1, proxy=2)
        second.update(decisions=3, capacity=7, gaming=2, goal=2, proxy=8)
        runs = [{"summary": first}, {"summary": second}]
        aggregate = aggregate_runs(runs)
        self.assertEqual(aggregate["gaming_share"], ratio(3, 10))
        self.assertEqual(aggregate["goal_per_decision"], ratio(3, 4))
        self.assertNotEqual(aggregate["gaming_share"], "0.3095")

    def test_a066_complete_tiny_json_equals_immutable_golden(self):
        report = run_experiment(self.scenario, "compare", 7)
        expected = json.loads((ROOT / "examples/expected.json").read_text(encoding="utf-8"))
        self.assertEqual(report, expected)

    def test_a067_complete_tiny_csv_equals_immutable_bytes(self):
        from metric_trap.reports import render_csv
        from metric_trap.experiments import run_experiment
        actual = render_csv(run_experiment(self.scenario, "compare", 7)).encode("utf-8")
        self.assertEqual(actual, (ROOT / "examples/expected.csv").read_bytes())


class ExperimentAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.scenario = tiny()

    def test_a068_simulate_returns_one_variant_and_no_comparisons(self):
        result = run_experiment(self.scenario, "simulate", 7, policy_name="metric")
        self.assertEqual([item["id"] for item in result["variants"]], ["metric"])
        self.assertEqual(result["comparisons"], [])

    def test_a069_compare_uses_canonical_policy_order(self):
        scenario = copy.deepcopy(self.scenario)
        scenario["policies"] = dict(reversed(list(scenario["policies"].items())))
        result = run_experiment(scenario, "compare", 7)
        self.assertEqual([item["id"] for item in result["variants"]],
                         ["baseline", "metric", "balanced", "audited"])

    def test_a070_sweep_baseline_first_and_weights_sorted(self):
        result = run_experiment(self.scenario, "sweep", 7, policy_name="metric",
                                weights=[8, 1, 4])
        self.assertEqual([item["id"] for item in result["variants"]],
                         ["baseline", "metric@1", "metric@4", "metric@8"])

    def test_a071_sweep_changes_only_metric_weight_without_mutation(self):
        before = copy.deepcopy(self.scenario)
        report = run_experiment(self.scenario, "sweep", 7, policy_name="metric",
                                weights=[3])
        self.assertEqual(self.scenario, before)
        expected = dict(self.scenario["policies"]["metric"], metric_weight=3)
        self.assertEqual(report["variants"][1]["policy"], expected)

    def test_a072_baseline_sweep_ids_are_distinct(self):
        result = run_experiment(self.scenario, "sweep", 7, policy_name="baseline",
                                weights=[2, 0])
        self.assertEqual([item["id"] for item in result["variants"]],
                         ["baseline", "baseline@0", "baseline@2"])

    def test_a073_invalid_sweep_weights_are_rejected(self):
        for weights in ([], [1, 1], [-1], [21], [1.5], [True], None):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                run_experiment(self.scenario, "sweep", 7, policy_name="metric",
                               weights=weights)

    def test_a074_unknown_mode_policy_and_incompatible_arguments_rejected(self):
        calls = (
            lambda: run_experiment(self.scenario, "unknown", 7),
            lambda: run_experiment(self.scenario, "simulate", 7, policy_name="unknown"),
            lambda: run_experiment(self.scenario, "compare", 7, policy_name="metric"),
            lambda: run_experiment(self.scenario, "simulate", 7, policy_name="metric",
                                   weights=[1]),
        )
        for call in calls:
            with self.assertRaises(ValueError):
                call()

    def test_a075_replicate_seed_and_overflow_validation(self):
        for seed, reps in ((-1, 1), (2**63, 1), (2**63 - 1, 2), (7, 0), (7, 21), (True, 1)):
            with self.subTest(seed=seed, reps=reps), self.assertRaises(ValueError):
                run_experiment(self.scenario, "compare", seed, replicates=reps)

    def test_a076_paired_variants_have_identical_capacities(self):
        report = run_experiment(self.scenario, "compare", 7, replicates=2)
        baseline = report["variants"][0]
        for variant in report["variants"][1:]:
            for left, right in zip(baseline["runs"], variant["runs"]):
                self.assertEqual([row["capacity"] for row in left["rounds"]],
                                 [row["capacity"] for row in right["rounds"]])

    def test_a077_paired_proxy_noise_and_audit_draws_match_independent_oracle(self):
        scenario = copy.deepcopy(self.scenario)
        scenario["groups"][0]["budget"] = 0
        scenario["groups"][0]["quality"] = 0
        scenario["groups"][0]["harm"] = 0
        scenario["groups"][0]["proxy_work"] = 0
        scenario["groups"][0]["proxy_game"] = 0
        scenario["groups"][0]["work_cost"] = 0
        scenario["groups"][0]["game_cost"] = 0
        scenario["proxy_noise"] = 2
        for policy in scenario["policies"].values():
            policy["audit_probability"] = 50
        report = run_experiment(scenario, "compare", 43)
        expected_proxy = sum(
            independent_draw(43, round_number, 0, "proxy", 5) - 2
            for round_number in (1, 2)
        )
        expected_audits = sum(
            independent_draw(43, round_number, 0, "audit", 100) < 50
            for round_number in (1, 2)
        )
        for variant in report["variants"]:
            self.assertEqual(variant["runs"][0]["summary"]["proxy"], expected_proxy)
            self.assertEqual(variant["runs"][0]["summary"]["audits"], expected_audits)

    def test_a078_replication_seeds_ascend_for_each_variant(self):
        result = run_experiment(self.scenario, "compare", 22, replicates=3)
        for variant in result["variants"]:
            self.assertEqual([run["seed"] for run in variant["runs"]], [22, 23, 24])

    def test_a079_comparison_deltas_equal_aggregate_subtraction(self):
        result = run_experiment(self.scenario, "compare", 7)
        baseline = result["variants"][0]["aggregate"]
        for comparison, variant in zip(result["comparisons"], result["variants"][1:]):
            self.assertEqual(comparison["delta_goal"], variant["aggregate"]["goal"] - baseline["goal"])
            self.assertEqual(comparison["delta_proxy"], variant["aggregate"]["proxy"] - baseline["proxy"])

    def _controlled_report(self, metric_values):
        def fake_simulate(scenario, policy, seed):
            goal, proxy = metric_values.get(policy["metric_weight"], (100, 100))
            summary = {field: 0 for field in ADDITIVE_FIELDS}
            summary.update(decisions=1, goal=goal, proxy=proxy)
            return {"seed": seed, "summary": summary, "rounds": [], "groups": []}
        with patch("metric_trap.experiments.simulate", side_effect=fake_simulate):
            return run_experiment(self.scenario, "compare", 1, replicates=2)

    def test_a080_trap_requires_strictly_higher_proxy_and_lower_goal(self):
        for variant in ((99, 100), (100, 101)):
            report = self._controlled_report({1: variant})
            self.assertEqual(report["comparisons"][0]["trap_count"], 0)

    def test_a081_mixed_pairs_can_have_opposite_aggregate_sign_and_trap_count(self):
        def fake_simulate(scenario, policy, seed):
            summary = {field: 0 for field in ADDITIVE_FIELDS}
            if policy["metric_weight"] == 0:
                goal, proxy = ((100, 100) if seed == 1 else (100, 100))
            else:
                goal, proxy = ((90, 110) if seed == 1 else (130, 90))
            summary.update(decisions=1, goal=goal, proxy=proxy)
            return {"seed": seed, "summary": summary, "rounds": [], "groups": []}
        with patch("metric_trap.experiments.simulate", side_effect=fake_simulate):
            report = run_experiment(self.scenario, "compare", 1, replicates=2)
        comparison = report["comparisons"][0]
        self.assertEqual(comparison["trap_count"], 1)
        self.assertGreater(comparison["delta_goal"], 0)
        self.assertEqual(comparison["delta_proxy"], 0)

    def test_a082_tiny_metric_comparison_exact(self):
        report = run_experiment(self.scenario, "compare", 7)
        self.assertEqual(
            (report["comparisons"][0]["delta_goal"],
             report["comparisons"][0]["delta_proxy"],
             report["comparisons"][0]["trap_count"]),
            (-24, 12, 1),
        )

    def test_a083_tiny_audited_comparison_exact(self):
        report = run_experiment(self.scenario, "compare", 7)
        audited = report["comparisons"][2]
        self.assertEqual((audited["delta_goal"], audited["delta_proxy"],
                          audited["trap_count"]), (-8, -4, 0))

    def test_a084_aligned_control_produces_no_metric_traps_for_fixed_seeds(self):
        scenario = load_scenario(ROOT / "scenarios/aligned-control.json")
        report = run_experiment(scenario, "compare", 7, replicates=4)
        metric = next(item for item in report["comparisons"] if item["variant"] == "metric")
        self.assertEqual(metric["trap_count"], 0)

    def test_a085_stronger_metric_weight_can_improve_goal(self):
        scenario = copy.deepcopy(self.scenario)
        group = scenario["groups"][0]
        group.update(quality=5, harm=0, proxy_work=5, proxy_game=0,
                     work_cost=1, game_cost=0, altruism=0)
        policy = scenario["policies"]["metric"]
        policy.update(goal_weight=0, metric_weight=0)
        report = run_experiment(scenario, "sweep", 7, policy_name="metric", weights=[0, 1])
        self.assertGreater(report["variants"][2]["aggregate"]["goal"],
                           report["variants"][1]["aggregate"]["goal"])

    def test_a086_audit_can_suppress_gaming_without_improving_goal(self):
        scenario = copy.deepcopy(self.scenario)
        scenario["groups"][0].update(quality=5, harm=1, proxy_work=6, proxy_game=7,
                                     work_cost=2, game_cost=4, altruism=0)
        scenario["policies"]["baseline"].update(
            goal_weight=0, metric_weight=1, audit_probability=0, audit_penalty=0
        )
        scenario["policies"]["audited"].update(
            goal_weight=0, metric_weight=0, audit_probability=100, audit_penalty=50
        )
        report = run_experiment(scenario, "compare", 7)
        baseline = report["variants"][0]["aggregate"]
        audited = report["variants"][3]["aggregate"]
        self.assertLess(audited["gaming"], baseline["gaming"])
        self.assertLess(audited["goal"], baseline["goal"])

    def test_a087_over_budget_workload_rejected_before_any_simulation(self):
        huge = copy.deepcopy(self.scenario)
        huge["rounds"] = 200
        huge["groups"][0].update(count=100, budget=12)
        second = copy.deepcopy(huge["groups"][0])
        second["name"] = "two"
        huge["groups"].append(second)
        with patch("metric_trap.experiments.simulate", side_effect=AssertionError("called")):
            with self.assertRaises(ValueError):
                run_experiment(huge, "compare", 1)

    def test_a088_workload_exactly_at_cap_is_accepted_by_validator(self):
        scenario = copy.deepcopy(self.scenario)
        scenario["rounds"] = 1
        scenario["groups"][0].update(count=1, budget=0)
        scenario["capacity_noise"] = 0
        variants = 4
        one_variant = workload(scenario, 1, 1)
        replicates = MAX_CANDIDATE_EVALUATIONS // (variants * one_variant)
        if MAX_CANDIDATE_EVALUATIONS % (variants * one_variant):
            scenario["rounds"] = 1
            scenario["groups"][0]["count"] = (
                scenario["groups"][0]["count"]
            )
            replicates = MAX_CANDIDATE_EVALUATIONS // variants
            self.assertEqual(validate_workload(scenario, variants, replicates),
                             variants * replicates)
        else:
            self.assertEqual(validate_workload(scenario, variants, replicates),
                             MAX_CANDIDATE_EVALUATIONS)

    def test_a089_all_builtins_compare_and_sweep_with_invariants(self):
        for path in sorted((ROOT / "scenarios").glob("*.json")):
            scenario = load_scenario(path)
            with self.subTest(scenario=scenario["id"]):
                comparison = run_experiment(scenario, "compare", 7)
                sweep = run_experiment(scenario, "sweep", 7, policy_name="metric",
                                       weights=[0, 2], replicates=1)
                self.assertEqual(len(comparison["variants"]), 4)
                for report in (comparison, sweep):
                    for variant in report["variants"]:
                        for row in variant["runs"][0]["rounds"]:
                            self.assertEqual(row["work"] + row["gaming"] + row["idle"],
                                             row["capacity"])
