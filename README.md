# Metric Trap

Metric Trap is an offline, deterministic, synthetic agent-based lab for exploring one
explicit proxy-incentive mechanism. Agents allocate a bounded integer budget between
useful work, proxy-oriented gaming, and idle capacity. Compare policies, pair results
with common random numbers, and sweep metric weights without treating fictional scores
as observations about real people or institutions.

The six built-in scenarios use invented coefficients. They do not predict outcomes,
identify real-world causal effects, rank policies normatively, or test every variant
of Goodhart's law. A negative result—including no detected trap—is valid.

## Requirements

- Python 3.10 or later
- Standard library only; no installation or network access required

Run commands from the repository root:

```console
python -m metric_trap list
python -m metric_trap simulate examples/tiny.json --policy metric --seed 7 --format json
python -m metric_trap compare examples/tiny.json --seed 7 --replicates 1 --format json
python -m metric_trap sweep scenarios/software.json --policy metric \
  --weights 0,1,2,4,8 --seed 7 --replicates 3 --format html > report.html
```

Commands are `simulate`, `compare`, and `sweep`. All take a local JSON scenario path.
`simulate` requires `--policy`; `compare` runs baseline, metric, balanced, and audited
in that order; `sweep` requires a policy and unique weights from 0 to 20. A sweep
includes the unchanged baseline first, then paired variants that change only the
selected policy's metric weight. Seeds default to 7, replicate count to 1, and output
format to text. Formats are text, JSON, CSV, and standalone HTML. Output is written
only to stdout; shell redirection is optional.

The six fictional scenarios are `ai-evaluation`, `aligned-control`, `education`,
`research`, `security`, and `software`. `examples/tiny.json` is a hand-calculated
two-round example. Its expected JSON and byte-exact CSV are immutable golden fixtures.

## Model

For integer work `x`, gaming `g`, capacity `B`, and group coefficients:

```text
goal G        = quality*x - harm*g
proxy M0      = proxy_work*x + proxy_game*g
cost C        = work_cost*x^2 + game_cost*g^2
goal weight W = policy.goal_weight + group.altruism
U100          = 100*(W*G + metric_weight*M0 - C)
                - audit_probability*audit_penalty*g
```

The engine exhaustively searches every feasible `(x,g)` with `x+g <= B`, maximizing
integer `U100`; ties prefer less gaming and then less work. Audit expectation is exact.
Hash-derived capacity, proxy-noise, and audit draws are keyed by seed, round, global
agent index, and channel. Paired variants share those draws. Actual reports include
the realized proxy noise and audit outcome. Costs do not reduce the reported goal;
goal and proxy are separate arbitrary point scales, and their difference is descriptive.

A paired trap is counted only if, for the same replication seed, a variant has a
strictly higher proxy **and** a strictly lower goal than its baseline. Equality is not
a trap. Aggregate deltas are pooled sums; trap counts count qualifying paired runs,
not independent observations or people. Ratios are calculated from pooled additive
totals and rounded to four decimal places, half away from zero.

## Scenario files

Scenario JSON is validated strictly: exact fields, bounded integer values, ASCII IDs,
UTF-8 labels, and no duplicate object keys or non-finite numbers. See
[`docs/SPEC.md`](docs/SPEC.md) for the full input contract and output schemas. Built-in
files and the tiny example are normative fixtures; do not edit them to tune results.

The HTML report is self-contained and offline. It includes accessible tables, native
disclosures for each run, and inline charts. It has no external assets, scripts,
network calls, or server dependency.

## Development

```console
python -m unittest discover -v
python -m compileall -q metric_trap tests
```

The GitHub Actions workflow runs both checks on Ubuntu, Windows, and macOS with Python
3.10 and 3.13. Acceptance coverage and the historical verification record are in
[`docs/ACCEPTANCE.md`](docs/ACCEPTANCE.md) and
[`docs/IMPLEMENTATION_REPORT.md`](docs/IMPLEMENTATION_REPORT.md).

## Background and caveats

This toy model is conceptually inspired by David Manheim and Scott Garrabrant,
[*Categorizing Variants of Goodhart's Law* (2018)](https://arxiv.org/abs/1803.04585).
It implements only one explicit mechanism. Coefficients and score units are arbitrary;
there are no empirical data, human-subject claims, calibrated behaviors, predictions,
or real-world gaming instructions.
