"""Strict, defensive scenario loading and validation."""

from __future__ import annotations

import copy
import json
import os
import re
import stat
from pathlib import Path
from typing import Any

MAX_CONFIG_BYTES = 1024 * 1024
POLICY_ORDER = ("baseline", "metric", "balanced", "audited")
ID_PATTERN = re.compile(r"[a-z][a-z0-9-]{0,39}\Z", re.ASCII)
TOP_KEYS = {
    "schema_version", "id", "title", "goal_label", "proxy_label",
    "work_label", "gaming_label", "rounds", "capacity_noise",
    "proxy_noise", "groups", "policies",
}
GROUP_KEYS = {
    "name", "count", "budget", "quality", "harm", "proxy_work",
    "proxy_game", "work_cost", "game_cost", "altruism",
}
POLICY_KEYS = {
    "goal_weight", "metric_weight", "audit_probability", "audit_penalty",
}
ADDITIVE_FIELDS = (
    "decisions", "capacity", "work", "gaming", "idle", "goal",
    "proxy", "cost", "audits", "penalty", "utility",
)


def _pairs_without_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON number is not allowed: {value}")


def _exact_keys(value: Any, expected: set[str], context: str) -> None:
    if not isinstance(value, dict):
        raise ValueError(f"{context} must be an object")
    missing = expected - value.keys()
    extra = value.keys() - expected
    if missing or extra:
        details = []
        if missing:
            details.append("missing " + ", ".join(sorted(missing)))
        if extra:
            details.append("unknown " + ", ".join(sorted(extra)))
        raise ValueError(f"{context} has " + "; ".join(details))


def _integer(value: Any, minimum: int, maximum: int, context: str) -> None:
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{context} must be an integer from {minimum} to {maximum}")


def _identifier(value: Any, context: str) -> None:
    if not isinstance(value, str) or not ID_PATTERN.fullmatch(value):
        raise ValueError(f"{context} must match [a-z][a-z0-9-]{{0,39}}")


def _label(value: Any, context: str) -> None:
    if not isinstance(value, str) or not 1 <= len(value) <= 120:
        raise ValueError(f"{context} must contain 1 to 120 Unicode code points")
    for character in value:
        codepoint = ord(character)
        if codepoint < 0x20 or codepoint == 0x7F:
            raise ValueError(f"{context} must not contain control characters")
        if 0xD800 <= codepoint <= 0xDFFF:
            raise ValueError(f"{context} must not contain lone surrogates")


def validate_scenario(obj: Any) -> dict[str, Any]:
    """Validate a scenario and return a defensive copy in canonical policy order."""
    try:
        copied = copy.deepcopy(obj)
    except (RecursionError, TypeError) as error:
        raise ValueError("scenario structure is too deep or invalid") from error
    _exact_keys(copied, TOP_KEYS, "scenario")
    _integer(copied["schema_version"], 1, 1, "schema_version")
    _identifier(copied["id"], "id")
    for key in ("title", "goal_label", "proxy_label", "work_label", "gaming_label"):
        _label(copied[key], key)
    _integer(copied["rounds"], 1, 200, "rounds")
    _integer(copied["capacity_noise"], 0, 3, "capacity_noise")
    _integer(copied["proxy_noise"], 0, 10, "proxy_noise")

    groups = copied["groups"]
    if not isinstance(groups, list) or not 1 <= len(groups) <= 12:
        raise ValueError("groups must be a list containing 1 to 12 groups")
    names: set[str] = set()
    total_count = 0
    for index, group in enumerate(groups):
        context = f"groups[{index}]"
        _exact_keys(group, GROUP_KEYS, context)
        _identifier(group["name"], f"{context}.name")
        if group["name"] in names:
            raise ValueError(f"duplicate group name: {group['name']}")
        names.add(group["name"])
        _integer(group["count"], 1, 100, f"{context}.count")
        total_count += group["count"]
        _integer(group["budget"], 0, 12, f"{context}.budget")
        for key in ("quality", "harm", "proxy_work", "proxy_game",
                    "work_cost", "game_cost", "altruism"):
            _integer(group[key], 0, 20, f"{context}.{key}")
    if total_count > 200:
        raise ValueError("sum of group counts must not exceed 200")

    _exact_keys(copied["policies"], set(POLICY_ORDER), "policies")
    policies = copied["policies"]
    for name in POLICY_ORDER:
        policy = policies[name]
        _exact_keys(policy, POLICY_KEYS, f"policies.{name}")
        _integer(policy["goal_weight"], 0, 20, f"policies.{name}.goal_weight")
        _integer(policy["metric_weight"], 0, 20, f"policies.{name}.metric_weight")
        _integer(policy["audit_probability"], 0, 100,
                 f"policies.{name}.audit_probability")
        _integer(policy["audit_penalty"], 0, 50, f"policies.{name}.audit_penalty")
    copied["policies"] = {name: policies[name] for name in POLICY_ORDER}
    return copied


def load_scenario(path: str | os.PathLike[str]) -> dict[str, Any]:
    """Read strict UTF-8 JSON from a regular file no larger than one MiB."""
    source = Path(path)
    metadata = source.stat()
    if not stat.S_ISREG(metadata.st_mode):
        raise ValueError("scenario path must refer to a regular file")
    with source.open("rb") as stream:
        raw = stream.read(MAX_CONFIG_BYTES + 1)
    if len(raw) > MAX_CONFIG_BYTES:
        raise ValueError("scenario file exceeds 1 MiB")
    try:
        text = raw.decode("utf-8-sig")
        parsed = json.loads(
            text,
            object_pairs_hook=_pairs_without_duplicates,
            parse_constant=_reject_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as error:
        raise ValueError(f"invalid scenario JSON: {error}") from error
    return validate_scenario(parsed)
