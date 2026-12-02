# Metric Trap v0.1.0 implementation report

**Status:** implementation PR; development version, not released. This report records
checks run in the hosted checkout. Coefficients and all experiment scores are fictional;
they are not empirical findings or causal evidence.

## Verification snapshot

- Local runtime: CPython 3.12.3 on Linux.
- `python3 -m unittest discover -q`: **112 tests passed**.
- `python3 -m compileall -q metric_trap tests`: passed.
- `git diff --cached --check`: passed after staging the implementation.
- Tiny comparison at seed 7: parsed JSON exactly equals `examples/expected.json`;
  rendered CSV bytes exactly equal `examples/expected.csv`.
- All six built-ins completed `compare` and a short `sweep` at seed 7, with
  work + gaming + idle = capacity for every round.
- Observed metric-vs-baseline comparison at seed 7, one replicate per supplied
  scenario (synthetic points; not generalized):

  | Scenario | Goal delta | Proxy delta | Paired traps / 1 |
  |---|---:|---:|---:|
  | `ai-evaluation` | -2136 | 2652 | 1 |
  | `aligned-control` | 0 | 0 | 0 |
  | `education` | -1292 | 1644 | 1 |
  | `research` | -1601 | 1652 | 1 |
  | `security` | -1704 | 1860 | 1 |
  | `software` | -1742 | 2332 | 1 |
- Tiny hand case: metric vs baseline paired result is goal delta -24, proxy delta +12,
  trap count 1; audited vs baseline is goal delta -8, proxy delta -4, trap count 0.
- Aligned control (`seed=7`, four replicates): metric trap count 0. This is a result
  for the supplied synthetic coefficients and those seeds, not a general claim.
- Counterexamples are tested: a stronger metric weight can improve goal in a valid
  configuration; an audit can reduce gaming while lowering goal relative to baseline.
- Standalone HTML was generated and its structure/content inspected by tests and a
  direct integration check. **No browser rendering test was run.**
- Hosted Actions run [46876682851](https://github.com/Ian684/metric-trap/actions/runs/46876682851)
  completed successfully on implementation commit `770fd8e0e37fcca3fa3cb2ce2f918049ac1163e4`.
  All six configured jobs passed: Python 3.10 and 3.13 on Ubuntu, Windows, and macOS.

## Repository settings

- The existing description already matches the requested value.
- The authorized GitHub integration returned HTTP 403 (`Resource not accessible by
  integration`) for the metadata edit. Verification shows no topics and
  `delete_branch_on_merge=false`; those two requested settings remain blocked. No
  additional permissions were requested. An owner/admin can add the requested topics
  and enable automatic head-branch deletion in repository settings.
- The project pull request is [#1](https://github.com/Ian684/metric-trap/pull/1);
  it remains open and unmerged as requested.

## Immutable input hashes

SHA-256 values were recorded before implementation and rechecked after it:

| Input | SHA-256 |
|---|---|
| `docs/SPEC.md` | `91f44caf7c024dc3448a016119c48a24ecc63e040322274b7680d55fb4becd56` |
| `docs/ACCEPTANCE.md` | `5001a9492ea53db90ba64a63c8d65bca9de4f59ca65469fbfe03d1a14e04fa9d` |
| `examples/expected.json` | `d7fdb4f62bf073c22ff338ad92fb8b1f94f397d610a1b2454974f976dd703c3a` |
| `examples/expected.csv` | `f3b2de0ecb2f49b06c770fd6e46eff1a7a3b29e672e35c5a169ef0753932f1ce` |
| `examples/tiny.json` | `dda289232cd412eb70e5b9ce6b97acda2e8ee527406d111ed30c903c410745e0` |
| `scenarios/ai-evaluation.json` | `bcdfd90177db386fd4648306f3e5ad6e98b0b578d54fe5ade769441860a65edf` |
| `scenarios/aligned-control.json` | `1d49ca94da0bbd1db6f81d77ef36ba5bf78c72a0e0a6518a4f28ad4d0bec185a` |
| `scenarios/education.json` | `734e4286c9201279141512f7ea9e93488076f26022a557f772cf6be29cfd4507` |
| `scenarios/research.json` | `861679c2b77caab630fd86f1e1ba305d3507bb9895a9f4fe09e48b65993c1d51` |
| `scenarios/security.json` | `b968b720e620f3d17f30bba25d9dbf9c95e8aa2752d2b2d2a23448af4a2c024f` |
| `scenarios/software.json` | `a964aed6785dbfc5e59f961e91b85a66e44156bc74fc05bd9ca6fc396f67bb59` |

## Acceptance ID to test mapping

Every acceptance ID has its own named unittest method. Paths below are relative to the
repository root; the test class is included where the same file has multiple classes.

| ID | Test method |
|---|---|
| A001 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a001_tiny_load_and_defensive_copy` |
| A002 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a002_all_builtins_validate_and_are_distinct` |
| A003 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a003_bom_and_traditional_chinese_labels` |
| A004 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a004_invalid_utf8_and_malformed_json` |
| A005 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a005_duplicate_keys_at_multiple_depths` |
| A006 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a006_rejects_nonfinite_json_tokens` |
| A007 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a007_unknown_and_missing_top_level_keys` |
| A008 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a008_group_keys_are_exact` |
| A009 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a009_policy_keys_and_names_are_exact` |
| A010 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a010_integer_fields_reject_bool_float_null_and_string` |
| A011 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a011_schema_version_must_be_integer_one` |
| A012 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a012_ascii_ids_are_nonempty_bounded_and_valid` |
| A013 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a013_labels_reject_empty_overlong_controls_and_surrogates` |
| A014 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a014_round_bounds` |
| A015 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a015_noise_bounds` |
| A016 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a016_group_count_and_unique_names` |
| A017 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a017_group_counts_and_total_limit` |
| A018 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a018_budget_and_coefficient_bounds` |
| A019 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a019_policy_parameter_bounds` |
| A020 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a020_file_type_size_and_cli_errors` |
| A021 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a021_deep_json_is_rejected_cleanly` |
| A022 | `tests/test_config_model.py::ConfigurationAcceptanceTests.test_a022_valid_boundaries_and_policy_order` |
| A023 | `tests/test_config_model.py::ModelAcceptanceTests.test_a023_draw_matches_independent_sha256_oracle` |
| A024 | `tests/test_config_model.py::ModelAcceptanceTests.test_a024_draw_is_bounded_and_bound_one_is_zero` |
| A025 | `tests/test_config_model.py::ModelAcceptanceTests.test_a025_draw_is_repeatable_and_independent` |
| A026 | `tests/test_config_model.py::ModelAcceptanceTests.test_a026_channels_match_oracle_and_are_distinct` |
| A027 | `tests/test_config_model.py::ModelAcceptanceTests.test_a027_capacity_shock_is_floored_and_bounded` |
| A028 | `tests/test_config_model.py::ModelAcceptanceTests.test_a028_zero_noise_shocks_are_exactly_zero` |
| A029 | `tests/test_config_model.py::ModelAcceptanceTests.test_a029_proxy_noise_does_not_change_action` |
| A030 | `tests/test_config_model.py::ModelAcceptanceTests.test_a030_baseline_hand_choice_and_utility` |
| A031 | `tests/test_config_model.py::ModelAcceptanceTests.test_a031_metric_hand_choice_and_utility` |
| A032 | `tests/test_config_model.py::ModelAcceptanceTests.test_a032_balanced_hand_choice_and_utility` |
| A033 | `tests/test_config_model.py::ModelAcceptanceTests.test_a033_audited_hand_choice_and_utility` |
| A034 | `tests/test_config_model.py::ModelAcceptanceTests.test_a034_all_zero_utility_prefers_idle` |
| A035 | `tests/test_config_model.py::ModelAcceptanceTests.test_a035_tie_prefers_smaller_gaming` |
| A036 | `tests/test_config_model.py::ModelAcceptanceTests.test_a036_tie_prefers_smaller_work` |
| A037 | `tests/test_config_model.py::ModelAcceptanceTests.test_a037_zero_capacity_action_and_idle` |
| A038 | `tests/test_config_model.py::ModelAcceptanceTests.test_a038_actions_are_feasible_through_max_capacity` |
| A039 | `tests/test_config_model.py::ModelAcceptanceTests.test_a039_evaluation_rejects_invalid_actions_and_capacity` |
| A040 | `tests/test_config_model.py::ModelAcceptanceTests.test_a040_costs_are_quadratic` |
| A041 | `tests/test_config_model.py::ModelAcceptanceTests.test_a041_goal_can_be_negative_and_excludes_cost` |
| A042 | `tests/test_config_model.py::ModelAcceptanceTests.test_a042_proxy_can_be_negative_at_zero_action` |
| A043 | `tests/test_config_model.py::ModelAcceptanceTests.test_a043_altruism_changes_utility_not_true_goal` |
| A044 | `tests/test_config_model.py::ModelAcceptanceTests.test_a044_zero_audit_probability_has_no_audits_or_penalty` |
| A045 | `tests/test_config_model.py::ModelAcceptanceTests.test_a045_full_audit_probability_audits_even_zero_gaming` |
| A046 | `tests/test_config_model.py::ModelAcceptanceTests.test_a046_penalty_applies_only_when_audited_and_to_gaming` |
| A047 | `tests/test_config_model.py::ModelAcceptanceTests.test_a047_fractional_expected_audit_penalty_is_exact` |
| A048 | `tests/test_config_model.py::ModelAcceptanceTests.test_a048_realized_utility_uses_noise_and_actual_penalty` |
| A049 | `tests/test_config_model.py::ModelAcceptanceTests.test_a049_independent_choice_oracle_for_250_seeded_cases` |
| A050 | `tests/test_config_model.py::ModelAcceptanceTests.test_a050_noise_free_decisions_do_not_depend_on_seed` |
| A051 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a051_run_and_row_schemas_are_exact_and_ordered` |
| A052 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a052_decision_counts_match_agents_and_rounds` |
| A053 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a053_resource_accounting_holds_everywhere` |
| A054 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a054_round_sums_equal_run_totals_including_negative_values` |
| A055 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a055_group_sums_equal_run_totals` |
| A056 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a056_group_and_round_order_is_preserved` |
| A057 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a057_global_agent_index_advances_across_groups` |
| A058 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a058_inputs_and_previous_runs_are_not_mutated` |
| A059 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a059_same_inputs_are_reproducible` |
| A060 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a060_seed_changes_noise_on_selected_fixture` |
| A061 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a061_zero_capacity_has_null_gaming_share` |
| A062 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a062_ratio_format_has_four_decimals_and_signs` |
| A063 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a063_ratio_half_way_rounding_is_away_from_zero` |
| A064 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a064_gap_is_proxy_minus_goal_even_when_negative` |
| A065 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a065_pooled_ratios_are_recomputed_from_additive_sums` |
| A066 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a066_complete_tiny_json_equals_immutable_golden` |
| A067 | `tests/test_engine_experiments.py::EngineAcceptanceTests.test_a067_complete_tiny_csv_equals_immutable_bytes` |
| A068 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a068_simulate_returns_one_variant_and_no_comparisons` |
| A069 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a069_compare_uses_canonical_policy_order` |
| A070 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a070_sweep_baseline_first_and_weights_sorted` |
| A071 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a071_sweep_changes_only_metric_weight_without_mutation` |
| A072 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a072_baseline_sweep_ids_are_distinct` |
| A073 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a073_invalid_sweep_weights_are_rejected` |
| A074 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a074_unknown_mode_policy_and_incompatible_arguments_rejected` |
| A075 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a075_replicate_seed_and_overflow_validation` |
| A076 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a076_paired_variants_have_identical_capacities` |
| A077 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a077_paired_proxy_noise_and_audit_draws_match_independent_oracle` |
| A078 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a078_replication_seeds_ascend_for_each_variant` |
| A079 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a079_comparison_deltas_equal_aggregate_subtraction` |
| A080 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a080_trap_requires_strictly_higher_proxy_and_lower_goal` |
| A081 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a081_mixed_pairs_can_have_opposite_aggregate_sign_and_trap_count` |
| A082 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a082_tiny_metric_comparison_exact` |
| A083 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a083_tiny_audited_comparison_exact` |
| A084 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a084_aligned_control_produces_no_metric_traps_for_fixed_seeds` |
| A085 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a085_stronger_metric_weight_can_improve_goal` |
| A086 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a086_audit_can_suppress_gaming_without_improving_goal` |
| A087 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a087_over_budget_workload_rejected_before_any_simulation` |
| A088 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a088_workload_exactly_at_cap_is_accepted_by_validator` |
| A089 | `tests/test_engine_experiments.py::ExperimentAcceptanceTests.test_a089_all_builtins_compare_and_sweep_with_invariants` |
| A090 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a090_list_is_sorted_and_works_from_arbitrary_cwd` |
| A091 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a091_cli_defaults_to_seed_seven_one_rep_and_text` |
| A092 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a092_compare_json_matches_golden_without_error` |
| A093 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a093_compare_csv_matches_golden_bytes` |
| A094 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a094_simulate_and_sweep_cli_schemas` |
| A095 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a095_invalid_format_command_and_required_flags` |
| A096 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a096_mode_incompatible_flags_and_list_extras_fail` |
| A097 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a097_help_exits_zero_without_running_simulation` |
| A098 | `tests/test_cli_reports.py::CliAcceptanceTests.test_a098_seed_replicate_and_weight_errors_exit_two` |
| A099 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a099_all_renderers_are_stable_with_one_final_lf` |
| A100 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a100_json_schema_unicode_and_no_paths_or_timestamps` |
| A101 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a101_csv_null_is_empty_and_rows_are_variant_seed_ordered` |
| A102 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a102_text_has_aggregates_comparisons_and_disclaimer` |
| A103 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a103_html_contains_all_aggregate_policy_comparison_run_data` |
| A104 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a104_html_has_labeled_charts_negative_scores_and_na` |
| A105 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a105_html_escapes_untrusted_values_and_has_no_injection_points` |
| A106 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a106_html_uses_native_disclosures_and_accessible_utf8` |
| A107 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a107_renderers_do_not_mutate_report_or_write_files` |
| A108 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a108_cli_unicode_bytes_round_trip` |
| A109 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a109_untrusted_scenario_text_is_not_executed_or_fetched` |
| A110 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a110_cli_io_and_parse_errors_are_clean` |
| A111 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a111_public_imports_are_silent_and_side_effect_free` |
| A112 | `tests/test_cli_reports.py::ReportAcceptanceTests.test_a112_original_golden_and_spec_fixtures_are_unchanged` |
