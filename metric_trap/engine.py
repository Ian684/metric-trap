"""Deterministic agent-based simulation engine."""

from __future__ import annotations

from typing import Any

from .analysis import sum_rows, with_derived
from .config import ADDITIVE_FIELDS, validate_scenario
from .model import MAX_SEED, choose_action, draw, evaluate_action


def _sum_into(target: dict[str, int], row: dict[str, int]) -> None:
    for field in ADDITIVE_FIELDS:
        target[field] += row[field]


def simulate(scenario: dict[str, Any], policy: dict[str, Any], seed: int) -> dict[str, Any]:
    """Run one independent scenario replication with policy-independent draws."""
    config = validate_scenario(scenario)
    if type(seed) is not int or not 0 <= seed <= MAX_SEED:
        raise ValueError("seed must be an unsigned integer no greater than 2^63-1")
    if set(policy) != {"goal_weight", "metric_weight", "audit_probability", "audit_penalty"}:
        raise ValueError("policy must contain exactly the four policy parameters")
    policy_copy = dict(policy)
    total_agents = sum(group["count"] for group in config["groups"])
    round_totals = [
        {"round": round_number, **{field: 0 for field in ADDITIVE_FIELDS}}
        for round_number in range(1, config["rounds"] + 1)
    ]
    group_totals = [
        {"group": group["name"], **{field: 0 for field in ADDITIVE_FIELDS}}
        for group in config["groups"]
    ]
    run_total = {field: 0 for field in ADDITIVE_FIELDS}

    for group_index, group in enumerate(config["groups"]):
        group_total = group_totals[group_index]
        for local_index in range(group["count"]):
            agent_index = sum(item["count"] for item in config["groups"][:group_index]) + local_index
            for round_number, round_row in enumerate(round_totals, start=1):
                capacity_shock = draw(
                    seed, round_number, agent_index, "capacity",
                    2 * config["capacity_noise"] + 1,
                ) - config["capacity_noise"]
                capacity = max(0, group["budget"] + capacity_shock)
                proxy_noise = draw(
                    seed, round_number, agent_index, "proxy",
                    2 * config["proxy_noise"] + 1,
                ) - config["proxy_noise"]
                audited = draw(seed, round_number, agent_index, "audit", 100) < policy_copy["audit_probability"]
                work, gaming = choose_action(group, policy_copy, capacity)
                row = evaluate_action(
                    group, policy_copy, capacity, work, gaming, proxy_noise, audited
                )
                _sum_into(round_row, row)
                _sum_into(group_total, row)
                _sum_into(run_total, row)
    if any(row["decisions"] != total_agents for row in round_totals):
        raise RuntimeError("internal accounting error: round decision count mismatch")
    return {
        "seed": seed,
        "summary": with_derived(run_total),
        "rounds": round_totals,
        "groups": group_totals,
    }
