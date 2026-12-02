"""Shared immutable-fixture helpers and independent mathematical oracles."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def tiny() -> dict[str, Any]:
    return json.loads((ROOT / "examples/tiny.json").read_text(encoding="utf-8"))


def independent_draw(seed: int, round_index: int, agent_index: int,
                     channel: str, bound: int) -> int:
    payload = (
        "metric-trap-v1|%d|%d|%d|%s"
        % (seed, round_index, agent_index, channel)
    ).encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[0:8], "big") % bound


def oracle_choose(group: dict[str, int], policy: dict[str, int],
                  capacity: int) -> tuple[int, int]:
    candidates = []
    for work in range(capacity + 1):
        for gaming in range(capacity - work + 1):
            goal = group["quality"] * work - group["harm"] * gaming
            proxy = group["proxy_work"] * work + group["proxy_game"] * gaming
            cost = group["work_cost"] * work**2 + group["game_cost"] * gaming**2
            utility100 = (
                100 * (
                    (policy["goal_weight"] + group["altruism"]) * goal
                    + policy["metric_weight"] * proxy - cost
                )
                - policy["audit_probability"] * policy["audit_penalty"] * gaming
            )
            candidates.append((utility100, gaming, work))
    best = max(item[0] for item in candidates)
    tied = [(gaming, work) for score, gaming, work in candidates if score == best]
    gaming, work = min(tied)
    return work, gaming


def valid_scenario() -> dict[str, Any]:
    return copy.deepcopy(tiny())
