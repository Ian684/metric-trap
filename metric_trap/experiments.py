"""Paired experiments, sensitivity sweeps, and bounded workload validation."""

from __future__ import annotations

import copy
from typing import Any, Sequence

from .analysis import aggregate_runs
from .config import POLICY_ORDER, validate_scenario
from .engine import simulate
from .model import MAX_SEED

MAX_CANDIDATE_EVALUATIONS = 10_000_000


def workload(scenario: dict[str, Any], variants: int, replicates: int) -> int:
    """Return the exact worst-case candidate-enumeration count."""
    candidate_count = sum(
        group["count"]
        * (group["budget"] + scenario["capacity_noise"] + 1)
        * (group["budget"] + scenario["capacity_noise"] + 2)
        // 2
        for group in scenario["groups"]
    )
    return variants * replicates * scenario["rounds"] * candidate_count


def validate_workload(scenario: dict[str, Any], variants: int, replicates: int) -> int:
    count = workload(scenario, variants, replicates)
    if count > MAX_CANDIDATE_EVALUATIONS:
        raise ValueError(
            f"experiment workload {count} exceeds {MAX_CANDIDATE_EVALUATIONS} candidate evaluations"
        )
    return count


def _validate_replicates_seed(seed: int, replicates: int) -> None:
    if type(seed) is not int or not 0 <= seed <= MAX_SEED:
        raise ValueError("seed must be an unsigned integer no greater than 2^63-1")
    if type(replicates) is not int or not 1 <= replicates <= 20:
        raise ValueError("replicates must be an integer from 1 to 20")
    if seed + replicates - 1 > MAX_SEED:
        raise ValueError("seed plus replicates exceeds 2^63-1")


def _validate_weights(weights: Sequence[int] | None) -> list[int]:
    if not isinstance(weights, (list, tuple)) or not 1 <= len(weights) <= 21:
        raise ValueError("sweep weights must contain 1 to 21 values")
    if any(type(weight) is not int or not 0 <= weight <= 20 for weight in weights):
        raise ValueError("sweep weights must be integers from 0 to 20")
    if len(set(weights)) != len(weights):
        raise ValueError("sweep weights must be unique")
    return sorted(weights)


def run_experiment(scenario: dict[str, Any], mode: str, seed: int,
                   replicates: int = 1, policy_name: str | None = None,
                   weights: Sequence[int] | None = None) -> dict[str, Any]:
    config = validate_scenario(scenario)
    _validate_replicates_seed(seed, replicates)
    if mode == "simulate":
        if policy_name not in POLICY_ORDER or weights is not None:
            raise ValueError("simulate requires a valid policy_name and no weights")
        variant_specs = [(policy_name, copy.deepcopy(config["policies"][policy_name]))]
    elif mode == "compare":
        if policy_name is not None or weights is not None:
            raise ValueError("compare does not accept policy_name or weights")
        variant_specs = [(name, copy.deepcopy(config["policies"][name])) for name in POLICY_ORDER]
    elif mode == "sweep":
        if policy_name not in POLICY_ORDER:
            raise ValueError("sweep requires a valid policy_name")
        if weights is None:
            raise ValueError("sweep requires weights")
        parsed_weights = _validate_weights(weights)
        variant_specs = [("baseline", copy.deepcopy(config["policies"]["baseline"]))]
        for weight in parsed_weights:
            variant_policy = copy.deepcopy(config["policies"][policy_name])
            variant_policy["metric_weight"] = weight
            variant_specs.append((f"{policy_name}@{weight}", variant_policy))
    else:
        raise ValueError("mode must be simulate, compare, or sweep")

    validate_workload(config, len(variant_specs), replicates)
    variants = []
    for variant_id, policy in variant_specs:
        runs = [
            simulate(config, policy, seed + replicate)
            for replicate in range(replicates)
        ]
        variants.append({
            "id": variant_id,
            "policy": policy,
            "runs": runs,
            "aggregate": aggregate_runs(runs),
        })

    comparisons = []
    if mode != "simulate":
        baseline = variants[0]
        for variant in variants[1:]:
            trap_count = sum(
                paired["summary"]["proxy"] > base["summary"]["proxy"]
                and paired["summary"]["goal"] < base["summary"]["goal"]
                for paired, base in zip(variant["runs"], baseline["runs"])
            )
            comparisons.append({
                "variant": variant["id"],
                "baseline": baseline["id"],
                "delta_goal": variant["aggregate"]["goal"] - baseline["aggregate"]["goal"],
                "delta_proxy": variant["aggregate"]["proxy"] - baseline["aggregate"]["proxy"],
                "trap_count": trap_count,
                "replicates": replicates,
            })
    return {
        "schema_version": 1,
        "mode": mode,
        "scenario": config["id"],
        "seed": seed,
        "replicates": replicates,
        "variants": variants,
        "comparisons": comparisons,
    }
