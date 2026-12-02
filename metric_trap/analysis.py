"""Additive aggregation and exact decimal ratio formatting."""

from __future__ import annotations

from typing import Any, Iterable

from .config import ADDITIVE_FIELDS


def ratio(numerator: int, denominator: int) -> str | None:
    """Format numerator/denominator to four places using half-away rounding."""
    if denominator == 0:
        return None
    negative = (numerator < 0) != (denominator < 0)
    scaled, remainder = divmod(abs(numerator) * 10_000, abs(denominator))
    if remainder * 2 >= abs(denominator):
        scaled += 1
    sign = "-" if negative and scaled else ""
    return f"{sign}{scaled // 10_000}.{scaled % 10_000:04d}"


def with_derived(additive: dict[str, int]) -> dict[str, Any]:
    result = dict(additive)
    result["gap"] = additive["proxy"] - additive["goal"]
    result["gaming_share"] = ratio(additive["gaming"], additive["capacity"])
    result["goal_per_decision"] = ratio(additive["goal"], additive["decisions"])
    result["proxy_per_decision"] = ratio(additive["proxy"], additive["decisions"])
    return result


def sum_rows(rows: Iterable[dict[str, int]]) -> dict[str, int]:
    totals = {field: 0 for field in ADDITIVE_FIELDS}
    for row in rows:
        for field in ADDITIVE_FIELDS:
            totals[field] += row[field]
    return totals


def aggregate_runs(runs: list[dict[str, Any]]) -> dict[str, Any]:
    return with_derived(sum_rows(run["summary"] for run in runs))
