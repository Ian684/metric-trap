# Acceptance matrix (normative)

Minimum 100 named unittest methods; the 112 IDs below are mandatory, with at least one named method per ID. Subtests are encouraged for related boundary values, but do not inflate the count with trivial duplicates. Each ID must be mapped in docs/IMPLEMENTATION_REPORT.md. All tests deterministic, offline, independent of execution order, temporary I/O via tempfile. Use subprocess with sys.executable, explicit UTF-8, timeout for CLI tests. Independent oracles must not import production score/aggregation helpers. Do not edit golden files or weaken criteria.

## Configuration and I/O

| ID | Required evidence |
|---|---|
| A001 | Valid tiny configuration loads and returns defensive copy; mutating result cannot mutate original object. |
| A002 | All six built-in scenario files validate and have distinct IDs. |
| A003 | UTF-8 BOM and Traditional Chinese display labels are accepted. |
| A004 | Reject invalid UTF-8 and malformed JSON. |
| A005 | Reject duplicate keys at top level and nested policy/group objects. |
| A006 | Reject NaN, Infinity and negative Infinity tokens. |
| A007 | Reject unknown top-level keys and missing required keys. |
| A008 | Reject missing/unknown group keys. |
| A009 | Reject missing/unknown policy keys and extra/missing policy names. |
| A010 | Reject booleans, floats, null and numeric strings in integer fields. |
| A011 | Reject schema versions other than integer 1. |
| A012 | Reject empty, overlong and malformed ASCII IDs. |
| A013 | Reject empty/overlong display labels, controls and lone surrogates. |
| A014 | Reject round counts outside 1..200. |
| A015 | Reject noise bounds outside their respective ranges. |
| A016 | Reject empty group lists, over 12 groups and duplicate names. |
| A017 | Reject invalid individual group count and total >200. |
| A018 | Reject budgets outside 0..12 and coefficients outside 0..20. |
| A019 | Reject invalid policy weights, audit probabilities and penalties. |
| A020 | Reject directory/missing file and >1 MiB input, without report or traceback via CLI. |
| A021 | Reject deeply nested JSON cleanly; no RecursionError traceback. |
| A022 | Accept valid boundary values and zero budgets/costs; canonical policy ordering independent of input order. |

## Model and deterministic randomness

| ID | Required evidence |
|---|---|
| A023 | Draw matches independent SHA-256 calculation with exact encoding and byte order. |
| A024 | Draw always in [0,bound); bound 1 returns zero. |
| A025 | Draw reproducible across calls and independent of unrelated draws. |
| A026 | Capacity, proxy and audit channels use distinct inputs; compare to independent hash oracle. |
| A027 | Capacity is floored at zero and never exceeds budget+capacity_noise. |
| A028 | Zero noise gives exactly zero shock for every agent and round. |
| A029 | Proxy noise never changes action choice for a fixed capacity. |
| A030 | Baseline hand enumeration chooses (2,0) and utility 4. |
| A031 | Metric hand enumeration chooses (0,2) and utility 6. |
| A032 | Balanced hand enumeration chooses (2,0) and utility 8. |
| A033 | Audited hand enumeration chooses (1,0) and utility 1. |
| A034 | All-zero utility chooses idle via tie-break. |
| A035 | Tie on U100 prefers smaller gaming even if work is larger. |
| A036 | Tie on U100 and gaming prefers smaller work. |
| A037 | Zero capacity yields (0,0) and zero idle. |
| A038 | All returned actions feasible, including max capacity 15. |
| A039 | Reject negative/noninteger/infeasible work/gaming/capacity at evaluate_action boundary. |
| A040 | Quadratic work and gaming costs calculated exactly (not linear). |
| A041 | Goal can be negative, no clipping; cost not deducted from goal. |
| A042 | Proxy can be negative with signed shock at zero action. |
| A043 | Altruism contributes to goal weight but not to reported true goal. |
| A044 | Audit probability 0 produces zero audits and zero penalties. |
| A045 | Audit probability 100 audits every decision, even gaming=0. |
| A046 | Penalty equals penalty coefficient times gaming only when audited. |
| A047 | Expected utility uses exact fractional audit expectation via U100 (construct case where rounding changes optimum). |
| A048 | Actual utility uses realized noise and actual penalty, not expectation. |
| A049 | Independent choice oracle over at least 200 seeded feasible small cases agrees with exact maximizing action and tie-break (no production helpers for score). |
| A050 | Changing seed cannot alter noise-free decisions for deterministic audit 0/100. |

## Engine and summaries

| ID | Required evidence |
|---|---|
| A051 | One run schema contains ordered seed,summary,rounds,groups keys and exact field sets. |
| A052 | Round decisions equal total agents and total decisions equal agents times rounds. |
| A053 | Work+gaming+idle=capacity for every round, group and summary. |
| A054 | Round sums equal run additive totals for every field, including negative utility. |
| A055 | Group sums equal run additive totals for every field. |
| A056 | Group and round ordering preserves normative order. |
| A057 | Global agent index advances across groups; verify exact independent hash-based sample. |
| A058 | No mutation of scenario, policy or returned prior run when a new run executes. |
| A059 | Same scenario, seed and policy yields exact equal run. |
| A060 | Different seeds with noise reproduce independently and at least one chosen fixture differs. |
| A061 | All-zero capacities yield null gaming share (not divide-by-zero). |
| A062 | Ratios have four decimals, correct signs and canonical zero. |
| A063 | Half-way rounding for positive and negative numbers follows ROUND_HALF_UP. |
| A064 | Gap equals proxy minus goal even when negative. |
| A065 | Aggregate sums across replicates then recomputes weighted ratios, not mean of rounded ratios. |
| A066 | Full tiny comparison equals immutable expected.json as parsed data. |
| A067 | Full tiny CSV equals immutable expected.csv bytes. |

## Experiments, sensitivity and interpretation

| ID | Required evidence |
|---|---|
| A068 | Simulate produces one requested variant and empty comparisons. |
| A069 | Compare fixed baseline, metric, balanced, audited order even if config shuffled. |
| A070 | Sweep adds baseline first and sorts weights numerically. |
| A071 | Sweep changes only selected metric_weight, never mutates source policy. |
| A072 | Sweep of baseline policy generates distinct baseline@N IDs. |
| A073 | Reject duplicate, empty, negative, fractional and >20 weights. |
| A074 | Reject unknown mode/policy and mode-incompatible arguments in public API. |
| A075 | Reject invalid replicate count, seed or seed+replicates overflow. |
| A076 | Paired policies share exactly the same per-agent capacities for a seed. |
| A077 | Paired policies share realized proxy noise and audit draws (check via oracle). |
| A078 | Seeds ascend exactly seed+i across every variant. |
| A079 | Comparison deltas equal variant aggregate minus baseline aggregate. |
| A080 | Trap count requires both strictly higher proxy and strictly lower goal; equality excluded. |
| A081 | Mixed paired outcomes can yield aggregate signs unlike individual trap_count; independently check synthetic data. |
| A082 | Tiny metric comparison has delta goal -24, proxy +12 and trap_count 1. |
| A083 | Tiny audited comparison has delta goal -8, proxy -4 and trap_count 0. |
| A084 | Aligned control metric has no trap for supplied parameters and fixed seeds; verify rather than hard-code. |
| A085 | Counterexample where stronger metric weight improves goal (construct a valid config). |
| A086 | Counterexample where audit suppresses gaming yet fails to improve goal relative to baseline. |
| A087 | Reject a workload >10,000,000 before simulation; test with mock to prove no engine calls. |
| A088 | Accept workload exactly at cap in validation without running millions of evaluations; test boundary using helper/mock. |
| A089 | Each built-in completes compare and short sweep with valid invariants and without requiring specific trap outcome. |

## CLI and reports

| ID | Required evidence |
|---|---|
| A090 | List prints exactly six sorted IDs from arbitrary cwd with source accessible. |
| A091 | CLI defaults seed 7, replicates 1 and text output. |
| A092 | CLI compare JSON matches golden data, exit 0 even with trap, empty stderr. |
| A093 | CLI compare CSV matches golden bytes, exit 0. |
| A094 | CLI simulate and sweep produce schema/variants expected for valid flags. |
| A095 | CLI rejects invalid format, subcommand and missing required mode flags. |
| A096 | CLI rejects mode-incompatible flags and list extras, exit 2. |
| A097 | CLI --help exits 0 and no simulation occurs. |
| A098 | CLI seed/replicate bounds and malformed weights reject with exit 2, stderr only. |
| A099 | JSON, CSV, text and HTML stable across repeated calls; exactly one final LF, no CRLF. |
| A100 | JSON output has precise schema and correct Unicode encoding, no paths/timestamps. |
| A101 | CSV null renders empty field and rows are variant/seed ordered. |
| A102 | Text includes all aggregate fields, paired deltas/trap counts and synthetic-model disclaimer. |
| A103 | HTML includes all aggregate fields, policy parameters, comparison counts and per-run round/group details. |
| A104 | HTML contains at least two labeled charts and represents negative scores/zero-denominator N/A accurately. |
| A105 | HTML escapes hostile text via synthetic report fields; no script injection, external resources or event attributes. |
| A106 | HTML native details work without scripts; report has UTF-8 meta and accessible text labels. |
| A107 | All renderers leave report unchanged; no incidental file output. |
| A108 | CLI Unicode output bytes round trip on all CI OSes; no local default encoding reliance. |
| A109 | Untrusted file contents never execute, include files or make network calls; verify marker file untouched. |
| A110 | CLI anticipated I/O and parsing errors produce no traceback, no stdout, and nonzero exit. |
| A111 | Public modules import without stdout/stderr, file changes or simulation. |
| A112 | Golden fixtures remain unchanged; test expected output using fixture data, never regenerate from implementation. |

## Final gates

Run all tests, compileall, golden JSON/CSV comparisons, all six built-in compares, at least one sweep and HTML generation. Inspect the HTML content; do not claim browser rendering tests without executing them. CI must run unittest and compileall on Ubuntu/Windows/macOS × Python 3.10/3.13. Preserve original specs and fixtures, report actual outcomes and failures, document limitations. No external runtime/test dependencies. No fake data or performance claims. No line-count quota.
