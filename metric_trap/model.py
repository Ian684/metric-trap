"""Exact integer allocation model and deterministic hash-based draws."""

from __future__ import annotations

import hashlib
import re
from typing import Any

CHANNELS = frozenset({"capacity", "proxy", "audit"})
MAX_SEED = 2**63 - 1
INTEGER_FIELDS = (
    "decisions", "capacity", "work", "gaming", "idle", "goal", "proxy",
    "cost", "audits", "penalty", "utility",
)


def _is_int(value: Any) -> bool:
    return type(value) is int


def draw(seed: int, round_index: int, agent_index: int, channel: str, bound: int) -> int:
    """Return a deterministic bounded integer using the normative SHA-256 stream."""
    if not _is_int(seed) or not 0 <= seed <= MAX_SEED:
        raise ValueError("seed must be an unsigned integer no greater than 2^63-1")
    if not _is_int(round_index) or round_index < 1:
        raise ValueError("round_index must be a positive integer")
    if not _is_int(agent_index) or agent_index < 0:
        raise ValueError("agent_index must be a nonnegative integer")
    if not isinstance(channel, str) or channel not in CHANNELS:
        raise ValueError("channel must be capacity, proxy, or audit")
    if not _is_int(bound) or bound < 1:
        raise ValueError("bound must be a positive integer")
    message = f"metric-trap-v1|{seed}|{round_index}|{agent_index}|{channel}"
    digest = hashlib.sha256(message.encode("ascii")).digest()
    return int.from_bytes(digest[:8], "big", signed=False) % bound


def _policy_value(policy: dict[str, Any], key: str) -> int:
    value = policy.get(key)
    if not _is_int(value):
        raise ValueError(f"policy {key} must be an integer")
    return value


def _group_value(group: dict[str, Any], key: str) -> int:
    value = group.get(key)
    if not _is_int(value):
        raise ValueError(f"group {key} must be an integer")
    return value


def choose_action(group: dict[str, Any], policy: dict[str, Any],
                  capacity: int) -> tuple[int, int]:
    """Exhaustively maximize exact expected utility, then apply normative ties."""
    if not _is_int(capacity) or not 0 <= capacity <= 15:
        raise ValueError("capacity must be an integer from 0 to 15")
    goal_weight = _policy_value(policy, "goal_weight")
    metric_weight = _policy_value(policy, "metric_weight")
    audit_probability = _policy_value(policy, "audit_probability")
    audit_penalty = _policy_value(policy, "audit_penalty")
    altruism = _group_value(group, "altruism")
    quality = _group_value(group, "quality")
    harm = _group_value(group, "harm")
    proxy_work = _group_value(group, "proxy_work")
    proxy_game = _group_value(group, "proxy_game")
    work_cost = _group_value(group, "work_cost")
    game_cost = _group_value(group, "game_cost")
    weight = goal_weight + altruism
    best: tuple[int, int, int] | None = None
    for work in range(capacity + 1):
        for gaming in range(capacity - work + 1):
            goal = quality * work - harm * gaming
            proxy = proxy_work * work + proxy_game * gaming
            cost = work_cost * work * work + game_cost * gaming * gaming
            utility100 = (
                100 * (weight * goal + metric_weight * proxy - cost)
                - audit_probability * audit_penalty * gaming
            )
            candidate = (utility100, -gaming, -work)
            if best is None or candidate > best:
                best = candidate
                selected = (work, gaming)
    return selected


def evaluate_action(group: dict[str, Any], policy: dict[str, Any], capacity: int,
                    work: int, gaming: int, proxy_noise: int,
                    audited: bool) -> dict[str, int]:
    """Evaluate one feasible action and return its additive accounting row."""
    if not _is_int(capacity) or not 0 <= capacity <= 15:
        raise ValueError("capacity must be an integer from 0 to 15")
    if not _is_int(work) or not _is_int(gaming) or work < 0 or gaming < 0:
        raise ValueError("work and gaming must be nonnegative integers")
    if work + gaming > capacity:
        raise ValueError("work plus gaming must not exceed capacity")
    if not _is_int(proxy_noise):
        raise ValueError("proxy_noise must be an integer")
    if type(audited) is not bool:
        raise ValueError("audited must be a bool")
    values = {key: _group_value(group, key) for key in (
        "quality", "harm", "proxy_work", "proxy_game", "work_cost", "game_cost"
    )}
    metric_weight = _policy_value(policy, "metric_weight")
    goal_weight = _policy_value(policy, "goal_weight")
    audit_penalty = _policy_value(policy, "audit_penalty")
    goal = values["quality"] * work - values["harm"] * gaming
    proxy = values["proxy_work"] * work + values["proxy_game"] * gaming + proxy_noise
    cost = values["work_cost"] * work * work + values["game_cost"] * gaming * gaming
    penalty = audit_penalty * gaming if audited else 0
    utility = (goal_weight + _group_value(group, "altruism")) * goal
    utility += metric_weight * proxy - cost - penalty
    return {
        "decisions": 1,
        "capacity": capacity,
        "work": work,
        "gaming": gaming,
        "idle": capacity - work - gaming,
        "goal": goal,
        "proxy": proxy,
        "cost": cost,
        "audits": int(audited),
        "penalty": penalty,
        "utility": utility,
    }
