"""Deterministic text, JSON, CSV, and self-contained HTML report renderers."""

from __future__ import annotations

import csv
import html
import io
import json
from typing import Any

from .config import ADDITIVE_FIELDS

DERIVED_FIELDS = ("gap", "gaming_share", "goal_per_decision", "proxy_per_decision")
REPORT_FIELDS = (*ADDITIVE_FIELDS, *DERIVED_FIELDS)
CSV_FIELDS = (
    "scenario", "variant", "seed", "decisions", "capacity", "work",
    "gaming", "idle", "goal", "proxy", "cost", "audits", "penalty",
    "utility", "gap", "gaming_share", "goal_per_decision",
    "proxy_per_decision",
)


def render_json(report: dict[str, Any]) -> str:
    return json.dumps(report, ensure_ascii=False, indent=2) + "\n"


def render_csv(report: dict[str, Any]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(CSV_FIELDS)
    for variant in report["variants"]:
        for run in variant["runs"]:
            row = {
                "scenario": report["scenario"],
                "variant": variant["id"],
                "seed": run["seed"],
                **run["summary"],
            }
            writer.writerow("" if row[field] is None else row[field] for field in CSV_FIELDS)
    return stream.getvalue()


def _display(value: Any) -> str:
    return "N/A" if value is None else str(value)


def render_text(report: dict[str, Any]) -> str:
    lines = [
        f"Metric Trap | scenario={report['scenario']} | mode={report['mode']} "
        f"| seed={report['seed']} | replicates={report['replicates']}",
        "Synthetic model only: arbitrary units and fictional coefficients; "
        "not empirical evidence or causal inference.",
    ]
    for variant in report["variants"]:
        lines.append("")
        lines.append(f"Variant: {variant['id']}")
        lines.append(
            "Policy: " + ", ".join(f"{key}={value}" for key, value in variant["policy"].items())
        )
        lines.append("Aggregate:")
        lines.extend(f"  {field}: {_display(variant['aggregate'][field])}" for field in REPORT_FIELDS)
    for comparison in report["comparisons"]:
        lines.extend([
            "",
            f"Paired comparison: {comparison['variant']} vs {comparison['baseline']}",
            f"  delta_goal: {comparison['delta_goal']}",
            f"  delta_proxy: {comparison['delta_proxy']}",
            f"  trap_count: {comparison['trap_count']} / {comparison['replicates']}",
        ])
    lines.extend([
        "",
        "A paired trap is counted only when a variant has strictly higher proxy "
        "and strictly lower goal than its same-seed baseline.",
        "This toy model implements one incentive mechanism; it is not calibrated, "
        "predictive, or a test of every form of Goodhart's law.",
        "",
    ])
    return "\n".join(lines)


def _e(value: Any) -> str:
    return html.escape(_display(value), quote=True)


def _table(headers: tuple[str, ...], rows: list[list[Any]]) -> str:
    head = "".join(f"<th scope=\"col\">{_e(item)}</th>" for item in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{_e(cell)}</td>" for cell in row) + "</tr>"
        for row in rows
    )
    return f"<div class=\"table-wrap\"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"


def _aggregate_table(report: dict[str, Any]) -> str:
    rows = []
    for variant in report["variants"]:
        aggregate = variant["aggregate"]
        rows.append([variant["id"], *(aggregate[field] for field in REPORT_FIELDS)])
    return _table(("Variant", *REPORT_FIELDS), rows)


def _comparison_table(report: dict[str, Any]) -> str:
    rows = [[
        comparison[key] for key in (
            "variant", "baseline", "delta_goal", "delta_proxy", "trap_count", "replicates"
        )
    ] for comparison in report["comparisons"]]
    return _table(
        ("Variant", "Baseline", "Goal delta (points)", "Proxy delta (points)",
         "Paired traps (trap_count)", "Replicates"),
        rows,
    )


def _detail_tables(run: dict[str, Any]) -> str:
    rounds = _table(
        ("Round", *ADDITIVE_FIELDS),
        [[row["round"], *(row[field] for field in ADDITIVE_FIELDS)] for row in run["rounds"]],
    )
    groups = _table(
        ("Group", *ADDITIVE_FIELDS),
        [[row["group"], *(row[field] for field in ADDITIVE_FIELDS)] for row in run["groups"]],
    )
    return f"<h5>Rounds</h5>{rounds}<h5>Groups</h5>{groups}"


def _details(report: dict[str, Any]) -> str:
    blocks = []
    for variant in report["variants"]:
        policy = ", ".join(f"{key}={value}" for key, value in variant["policy"].items())
        runs = []
        for run in variant["runs"]:
            runs.append(
                f"<details class=\"run\"><summary>Run seed {_e(run['seed'])}</summary>"
                f"<p>Summary: {_e(json.dumps(run['summary'], ensure_ascii=False, sort_keys=True))}</p>"
                f"{_detail_tables(run)}</details>"
            )
        blocks.append(
            f"<details class=\"variant\"><summary>Variant {_e(variant['id'])}</summary>"
            f"<p>Policy parameters: {_e(policy)}</p>{''.join(runs)}</details>"
        )
    return "".join(blocks)


def _chart(report: dict[str, Any], metric: str, title: str, unit: str,
           *, include_proxy: bool = False) -> str:
    variants = report["variants"]
    keys = [("goal", "Goal"), ("proxy", "Proxy")] if include_proxy else [(metric, title)]
    values = [
        (variant["id"], key, variant["aggregate"][key])
        for variant in variants for key, _label in keys
    ]
    numeric = [float(value) for _, _, value in values if isinstance(value, (int, float))]
    low = min([0.0, *numeric])
    high = max([0.0, *numeric])
    span = high - low or 1.0
    width = 720
    chart_left, chart_right = 190, 685
    plot_width = chart_right - chart_left
    zero_x = chart_left + (-low / span) * plot_width
    height = 68 + 30 * len(values)
    svg = [
        f'<svg role="img" aria-labelledby="{metric}-title {metric}-desc" viewBox="0 0 {width} {height}" '
        f'xmlns="http://www.w3.org/2000/svg">',
        f'<title id="{metric}-title">{_e(title)}</title>',
        f'<desc id="{metric}-desc">Horizontal bars with a zero axis; negative point totals extend left.</desc>',
        f'<text x="{chart_left}" y="20">Scale: {_e(low)} to {_e(high)} {html.escape(unit, quote=True)}</text>',
        f'<text x="{chart_left}" y="{height - 2}">{_e(low)}</text>',
        f'<text x="{chart_right - 35}" y="{height - 2}">{_e(high)}</text>',
        f'<text x="{zero_x - 8:.2f}" y="43">0</text>',
        f'<line x1="{zero_x:.2f}" y1="30" x2="{zero_x:.2f}" y2="{height - 12}" stroke="#222" stroke-width="2"/>',
    ]
    for index, (variant_id, key, value) in enumerate(values):
        y = 52 + index * 30
        label = variant_id if not include_proxy else f"{variant_id} — {key}"
        xvalue = float(value) if value is not None else 0.0
        x = chart_left + ((xvalue - low) / span) * plot_width
        bar_x, bar_width = min(x, zero_x), max(abs(x - zero_x), 1.0)
        fill = "#315a7d" if key != "proxy" else "#8a5a17"
        svg.append(
            f'<text x="4" y="{y + 14}">{_e(label)}</text>'
            f'<rect x="{bar_x:.2f}" y="{y}" width="{bar_width:.2f}" height="18" fill="{fill}"/>'
            f'<text x="{min(max(x + (5 if x >= zero_x else -5), 4), width - 95):.2f}" '
            f'y="{y + 14}">{_e(value)}</text>'
        )
    svg.append("</svg>")
    return "".join(svg)


def _gaming_chart(report: dict[str, Any]) -> str:
    rows = []
    for variant in report["variants"]:
        value = variant["aggregate"]["gaming_share"]
        width = 0 if value is None else max(0.0, min(100.0, float(value) * 100))
        rows.append(
            f"<div class=\"share-row\"><span>{_e(variant['id'])}</span>"
            f"<div class=\"track\" role=\"img\" aria-label=\"Gaming share "
            f"{_e(value)} on a zero-to-one scale\"><span style=\"width:{width:.4f}%\"></span></div>"
            f"<span>{_e(value)} (0–1 share)</span></div>"
        )
    return (
        "<div class=\"share-chart\" role=\"group\" aria-label=\"Gaming share by variant; "
        "scale is 0 to 1 of capacity\">"
        "<p>Gaming share of capacity (0 to 1; N/A when capacity is zero)</p>"
        + "".join(rows) + "</div>"
    )


def render_html(report: dict[str, Any]) -> str:
    scenario = _e(report["scenario"])
    mode = _e(report["mode"])
    title = f"Metric Trap report — {scenario}"
    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body{{font-family:system-ui,sans-serif;line-height:1.5;margin:1.5rem;color:#17212b}}
h1,h2{{line-height:1.2}}.notice{{border-left:4px solid #315a7d;padding:.7rem 1rem;background:#eef3f6}}
.table-wrap{{overflow-x:auto;margin:1rem 0}}table{{border-collapse:collapse;white-space:nowrap}}
th,td{{border:1px solid #667;padding:.35rem .55rem;text-align:left}}th{{background:#edf1f4}}
details{{margin:.7rem 0;padding:.4rem;border:1px solid #8997a2}}summary{{cursor:pointer;font-weight:650}}
.run{{margin-left:1rem}}svg{{display:block;max-width:100%;height:auto;border:1px solid #8997a2}}
.share-row{{display:grid;grid-template-columns:minmax(8rem,14rem) minmax(8rem,1fr) minmax(9rem,12rem);gap:.7rem;align-items:center;margin:.5rem 0}}
.track{{height:1.2rem;border:1px solid #667;background:#fff}}.track span{{display:block;height:100%;background:#315a7d}}
@media(max-width:600px){{body{{margin:.75rem}}.share-row{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<h1>{title}</h1>
<p class="notice"><strong>Synthetic model only.</strong> Coefficients and units are fictional.
This deterministic toy experiment is not calibrated, predictive, causal evidence, or a test
of every form of Goodhart's law.</p>
<p>Scenario: <strong>{scenario}</strong> · Mode: <strong>{mode}</strong> · Seed:
<strong>{_e(report['seed'])}</strong> · Replicates: <strong>{_e(report['replicates'])}</strong></p>
<h2>Aggregate results</h2>
{_aggregate_table(report)}
<h2>Goal and proxy totals</h2>
<p>Horizontal bars use a shared point scale; the vertical line marks zero, so negative values
extend left. Values are synthetic points, not calibrated units.</p>
{_chart(report, "goal-proxy", "Goal and proxy totals by variant", "synthetic points", include_proxy=True)}
<h2>Gaming share</h2>
{_gaming_chart(report)}
<h2>Paired comparisons</h2>
<p>A trap counts only when the variant's same-seed proxy is strictly higher and its goal is
strictly lower than baseline. Equality is not a trap.</p>
{_comparison_table(report)}
<h2>Policies and run details</h2>
{_details(report)}
</body>
</html>
"""
    return document
