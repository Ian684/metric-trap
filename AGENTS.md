# AGENTS.md — Metric Trap v0.1.0

## Mission and authority
Implement the complete Metric Trap synthetic experiment lab from scratch in a single development session/PR. Target roughly 3,000–5,000 total lines including tests if naturally justified, never a line-count quota. Prefer clear small modules, exact mathematics, reproducibility, and honest interpretation. This file contains the normative specification, acceptance matrix, and original fixtures; if uploaded alone, reconstruct the embedded files exactly. If the supplied archive is the only file in the repository, extract it locally within the cloud checkout safely (reject absolute/traversal paths or links; do not overwrite unrelated files). If separate source files exist, compare them with the embedded originals and preserve them; flag conflicts rather than silently changing requirements. Do not copy an existing project implementation.

## Mandatory workflow and permissions
- Work only in selected repository `metric-trap` in the GitHub-hosted cloud environment. Never operate the owner's computer, other repositories, credentials or secrets. No self-hosted runners, external MCP, network-dependent runtime, elevated permissions or extra tokens. GitHub-hosted checkout/setup actions are allowed for CI.
- Use exactly one working branch and one PR for implementation, fixes, tests, metadata and closeout. Do not create unnecessary issues/branches/PRs. Never push directly to main, merge your own PR, create tags or publish releases. If initial CI requires user approval, retain the same PR and report the blocker.
- Do not fabricate test results, modify fixtures, weaken tests, silently change formulas, or force results to support Goodhart's law. Record negative findings and limitations. No claims of empirical validity or causal inference outside the model.
- Use Python 3.10+ standard library only, unittest, no dependencies. All runtime data is untrusted; no eval/exec, shell commands, subprocesses in runtime, network requests, dynamic loading or file writes. Tests may use subprocess with sys.executable, no shell, explicit UTF-8.

## Development phases and deliverables
1. Inspect checkout, read full contract, verify original fixture SHA-256 and record plan. Reconstruct embedded files only if missing. Keep fixtures and requirements unchanged. Confirm initial Python version and git state. Do not stop after planning.
2. Build strict config validation, deterministic hash-based draws, mathematical action choice and evaluation. Write unit tests and independent oracle; verify tiny hand enumeration before implementing experiments.
3. Implement engine, exact aggregation, paired comparisons and sensitivity sweep. Verify accounting invariants, common random numbers, ratio rounding and workload bound. Implement the aligned control and counterexamples without outcome hardcoding.
4. Implement CLI and all four report formats including standalone accessible interactive HTML (native disclosure, no dependencies). Test malformed input, output encoding, determinism and injection resistance.
5. Implement every acceptance ID, not merely smoke tests; run unittest discover, compileall, golden JSON/CSV, all six scenarios and sweep/HTML checks. Record actual commands, counts, seed values, errors and fixes. `git diff --check`; no invented measurements. Add tests for discovered defects. No quota-driven code inflation.
6. Add `.github/workflows/ci.yml`: push and pull_request, `permissions: contents: read`, matrix ubuntu-latest/windows-latest/macos-latest × Python 3.10/3.13, fail-fast false, supported stable checkout/setup-python actions, unittest and compileall; no secrets, release automation or external dependencies. Add .gitattributes for stable LF checkout, .gitignore for caches. Check actual remote CI when observable; fix failures on the same PR. Do not claim remote results not observed.
7. Finish README (usage, examples, formula, assumptions, interpretations and caveats), MIT LICENSE (proposed owner attribution Copyright (c) 2026 Ian684, standard unmodified text; owner confirms by merge), CHANGELOG.md v0.1.0 development version with actual date, and docs/IMPLEMENTATION_REPORT.md. Map every A-ID to test method; report actual verification, fixture hashes, negative/control results, and links to observed CI. Remove only redundant starter ZIP if present; keep original normative inputs and examples. Do not commit generated reports, caches or temporary artifacts.
8. Metadata and safe cleanup: configure current repo description `A reproducible, offline simulation lab for exploring proxy incentives, metric gaming, and Goodhart-style tradeoffs.` and topics `goodharts-law`, `agent-based-modeling`, `simulation`, `decision-science`, `incentive-design`, `metric-gaming`, `sensitivity-analysis`, `python`, `cli`, `zero-dependencies`. Preserve existing relevant topics, verify final metadata. Enable GitHub Automatically delete head branches if existing permissions allow. Delete only obsolete project-specific branches after verifying their head is fully merged into main, not protected/default, and not used by any open PR. Never delete own active/unmerged branch, main, protected branches or unrelated branches. Prefer automatic deletion after owner merges; if post-merge access is unavailable, report it instead of opening another task. Metadata operations do not require source PRs. Do not request additional permissions or tokens; report exact unavailable operations and recommended manual settings.
9. Final review: verify required CI jobs on the implementation revision before requesting review when possible. Record run IDs and conclusions; link to Actions for live status. Implementation report is a historical verification snapshot. Do not repeatedly edit it just to record newer CI runs; do not create another PR or modify main solely for post-merge results. Owner merges after review; do not auto-merge. Verify merged state and branch cleanup only if observable within session. Final PR summary: scope, tests, actual CI, caveats, metadata and remaining blockers. If CI blocked, be explicit and do not present as passed.

## Required files
metric_trap/ (package), tests/, scenarios/, examples/, docs/SPEC.md, docs/ACCEPTANCE.md, docs/IMPLEMENTATION_REPORT.md, AGENTS.md, README.md, LICENSE, CHANGELOG.md, .github/copilot-instructions.md, .github/workflows/ci.yml, .gitignore, .gitattributes. Keep START_HERE.md if supplied (it is a starter guide, not product documentation). No actual release or tag required.

## Embedded normative materials
The following sections duplicate the original task files for single-file startup. Reconstruct missing files with exact content between fences, UTF-8 LF with one terminal newline. Do not alter provided files. Fixtures are synthetic and immutable.


### File: `docs/SPEC.md`

~~~~
# Metric Trap v0.1.0 — normative specification

## Purpose and boundaries
An offline, deterministic, synthetic agent-based experiment about proxy incentives. It explores one explicit mechanism: effort can improve the true goal or increase the proxy while harming the goal. It is inspired by Goodhart's law, not a calibrated behavioral model, causal identification method, or comprehensive implementation of all Goodhart variants. Six scenario labels illustrate the same mechanism; parameters are invented, not measurements. The aligned control and counterexamples must remain. Negative results are valid. Do not add an LLM, network, package dependencies, optimization framework, GUI server, external data, or real-world instructions for gaming a specific institution.

## Public API and package structure
Use `metric_trap/` with `__main__.py`, `config.py`, `model.py`, `engine.py`, `analysis.py`, `experiments.py`, `reports.py`, `cli.py` (subdivide if justified), and `__init__.py`. The normative public functions, importable without CLI side effects:
- `config.load_scenario(path) -> dict`, `config.validate_scenario(obj) -> dict` (validate and return a defensive copy; raise ValueError for invalid content; file errors may propagate).
- `model.draw(seed, round_index, agent_index, channel, bound) -> int`.
- `model.choose_action(group, policy, capacity) -> tuple[int,int]` returns `(work,gaming)`.
- `model.evaluate_action(group, policy, capacity, work, gaming, proxy_noise, audited) -> dict` returns one row with the 11 additive fields below. `audited` is a bool; `proxy_noise` is the actual signed integer shock, not its bound. Raise ValueError for infeasible actions or invalid capacity; callers use validated config.
- `engine.simulate(scenario, policy, seed) -> dict` returns one run.
- `experiments.run_experiment(scenario, mode, seed, replicates=1, policy_name=None, weights=None) -> dict` returns report.
- `reports.render_json(report)`, `render_csv(report)`, `render_text(report)`, `render_html(report)` return str.
- `cli.main(argv=None) -> int`. All CLI output is UTF-8 bytes, LF, one final newline. Importing never writes output or runs simulation.

## Configuration (strict JSON)
Use supplied `scenarios/*.json` and `examples/tiny.json`. No implicit defaults within JSON. Exact top-level keys (no extras): `schema_version` integer 1; `id`, `title`, `goal_label`, `proxy_label`, `work_label`, `gaming_label`, `rounds`, `capacity_noise`, `proxy_noise`, `groups`, `policies`. IDs and group/policy names match ASCII `[a-z][a-z0-9-]{0,39}`; case-sensitive. Display labels are nonempty Unicode strings up to 120 code points, no ASCII controls or lone surrogate code points; permit `<`, `&`, quotes, Chinese. `rounds` integer 1..200; `capacity_noise` 0..3; `proxy_noise` 0..10. `groups` ordered nonempty list (1..12); group names unique. Each group has exactly keys `name,count,budget,quality,harm,proxy_work,proxy_game,work_cost,game_cost,altruism`. `count` 1..100, sum <=200; `budget` 0..12; coefficients quality/harm/proxy_work/proxy_game/work_cost/game_cost/altruism each 0..20. Zero budgets/costs allowed. `policies` object exactly four keys `baseline`, `metric`, `balanced`, `audited` (in arbitrary input order). Every policy exact keys `goal_weight,metric_weight,audit_probability,audit_penalty`; weights 0..20, audit_probability 0..100 integer percent, penalty 0..50. Names are labels, not hidden enforcement: any valid values allowed, even baseline nonzero metric weight. Use explicit policy order baseline, metric, balanced, audited regardless of JSON ordering. Reject bools where integers are required, floats, null, missing/unknown fields, duplicate JSON object keys at any depth, NaN/Infinity, malformed JSON, non-UTF-8. Optional UTF-8 BOM accepted. No eval, path inclusion, environment interpolation or arbitrary object construction. Reject input files over 1 MiB before parsing (read at most limit+1 bytes). Limit validation recursion by catching malformed/deep input errors. Config path must refer to a regular file. No modification of input.

## Determinism and agent identities
Expand groups in input order, agents in group order, assigning global 0-based integer `agent_index`. Every simulation starts afresh; no learned state, no interactions or demographic inference. Rounds indexed 1..rounds. `seed` unsigned integer 0..2^63-1. Replication seeds are `seed+i` for i=0..replicates-1; reject overflow. Use common random numbers for all policy variants in a paired experiment. No global RNG, Python hash(), system clock, or OS-dependent entropy. Define draw as SHA-256 of ASCII `metric-trap-v1|{seed}|{round_index}|{agent_index}|{channel}`; first 8 digest bytes as unsigned big-endian integer modulo positive `bound`. Channel is exactly `capacity`, `proxy`, or `audit`; draw is deterministic with small modulo bias accepted for this synthetic model. All numeric fields are decimal ASCII with no padding. Signed shock with amplitude n: `draw(...,2*n+1)-n` (zero amplitude yields 0). For each agent/round, realized capacity B=max(0,budget+capacity_shock), realized proxy noise e=proxy_shock; audit occurs if draw(...,100)<audit_probability. Draw channels and seeds are policy-independent. Capacity is known before choice; noise and audit outcome are not. Actual audit count includes audits of agents with zero gaming. Noise can make a zero-action proxy negative; no clipping.

## Choice model (integer exhaustive search)
For each feasible integer pair x,g >=0 with x+g<=B (idle=B-x-g):
```
G = quality*x - harm*g
M0 = proxy_work*x + proxy_game*g
C = work_cost*x*x + game_cost*g*g
W = goal_weight + altruism
U100 = 100*(W*G + metric_weight*M0 - C) - audit_probability*audit_penalty*g
```
Choose maximum U100, breaking ties by smaller g, then smaller x (preserve resources). Enumerate at most (B+1)(B+2)/2 candidate allocations; no stochastic optimizer. B<=15. Compute expectation exactly as integer arithmetic; do not divide or round when choosing. No hidden noise in choice. Evaluate selected action with realized proxy `M=M0+e`, penalty `P=audit_penalty*g if audited else 0`, realized utility `U=W*G+metric_weight*M-C-P`. `G`, `M`, `C`, `U` and `P` are integer point units (not currency or empirical scores). They can be negative where formula permits. In particular goal and proxy are different synthetic score axes; gap is descriptive, not a calibrated welfare loss. Costs are not subtracted from G. Do not hard-code that gaming always rises, that audits always help, or that the proxy always exceeds the goal.

Every action produces an additive row with exact ordered keys:
`decisions=1, capacity=B, work=x, gaming=g, idle=B-x-g, goal=G, proxy=M, cost=C, audits=int(audited), penalty=P, utility=U`.
Round row contains `round` followed by these sums across agents. Group row contains `group` followed by sums across rounds and members. Sum componentwise, including negative values. Every round has exactly sum(count) decisions. Group rows follow input group order; round rows ascending. A run object has `seed, summary, rounds, groups` in that order. Summary contains the 11 fields followed by `gap=proxy-goal`, `gaming_share=gaming/capacity`, `goal_per_decision=goal/decisions`, `proxy_per_decision=proxy/decisions`. Ratios are JSON strings with exactly four decimals, rounded half away from zero (`Decimal` ROUND_HALF_UP, no binary float), canonical zero `0.0000`; null for denominator zero. Use sufficient Decimal precision or exact integer rational rounding; never average pre-rounded ratios. Aggregate over all runs by summing additive fields, then recomputing derived fields with pooled denominators. Never treat replicate totals as individual observations or independent real-world people.

## Experiments and output schema
CLI examples:
```
python -m metric_trap list
python -m metric_trap simulate examples/tiny.json --policy metric --seed 7 --format json
python -m metric_trap compare examples/tiny.json --seed 7 --replicates 1 --format json
python -m metric_trap sweep scenarios/software.json --policy metric --weights 0,1,2,4,8 --seed 7 --replicates 3 --format html > report.html
```
`simulate` requires `--policy` one of four names; replicates optional (default 1). `compare` compares all four, fixed order, disallows policy/weights flags. `sweep` requires `--policy` and `--weights`, comma-separated unique unsigned integers 0..20 (no empty segments, allow ASCII surrounding spaces, max 21), sort numeric ascending. Include unchanged baseline as first variant, then each variant with ID `{policy_name}@{weight}` (including baseline@N if selected), copying selected policy and changing only metric_weight. No duplicate baseline ID. `--seed` defaults 7, `--replicates` integer 1..20, `--format` choices text/json/csv/html default text. `list` accepts no extra flags; prints sorted built-in IDs (one per LF line) and no other output; resolve built-ins relative to installed source, not working directory. All other commands require a local scenario file path; no implicit network, stdin, URLs, or output-file flag. Standard shell redirection can write output; user must not redirect onto input file. No program output files beyond stdout/stderr. `--help` exits 0; all successful reports exit 0 including trap findings; invalid arguments/config/read errors/over-budget experiment exit 2 with helpful stderr and no stdout/traceback. Broken pipe may exit 1 cleanly, no traceback. Do not catch KeyboardInterrupt as successful report. Bound workload before any simulation: `variants * replicates * rounds * sum(group.count * (Bmax+1)*(Bmax+2)//2)` where Bmax=budget+capacity_noise; reject >10,000,000 candidate evaluations. Enforce also for direct experiment API. Seeds and parameter limits checked before work; valid zero capacities are allowed.

Exact JSON report ordered keys `schema_version=1,mode,scenario` (scenario id), `seed,replicates,variants,comparisons`. Each variant `id,policy,runs,aggregate`; policy keys canonical order as above. Runs ordered by ascending seed. `simulate` one variant named selected policy, comparisons empty. For compare and sweep baseline is first and every other variant has comparison `{variant,baseline,delta_goal,delta_proxy,trap_count,replicates}`: deltas are aggregate variant minus baseline totals, paired by same seed; trap_count counts pairs strictly `variant.proxy>baseline.proxy AND variant.goal<baseline.goal`. Equality is NOT a trap. Aggregate deltas can differ in sign from individual paired outcomes; do not equate trap_count with aggregate classification. Baseline excluded from comparisons. JSON `indent=2`, `ensure_ascii=False`, LF, one final newline; no timestamps or paths. CSV exactly header `scenario,variant,seed,decisions,capacity,work,gaming,idle,goal,proxy,cost,audits,penalty,utility,gap,gaming_share,goal_per_decision,proxy_per_decision`, one row per run in variant then seed order, csv.writer LF, null as empty field, no extra sections. Text includes scenario/mode/seed/replicates, each variant's aggregate and each paired delta/count; clear explanation of trap definition and synthetic limitations. Renderers do not mutate report.

## HTML standalone report
Offline, self-contained HTML document with UTF-8 meta, title, clear synthetic-model disclaimer, scenario ID/mode/seed/replicates, policy parameters, aggregate table (all additive and derived fields), comparison table (deltas and trap count), accessible labeled native `<details>` for each variant and run showing round and group data. Include at least two charts (goal/proxy per variant or round trend, and gaming share); use inline SVG or CSS with clearly labeled axes/units and negative scores represented correctly, zero denominators as N/A. No CDN, external assets, network, web server or install. Interactive via native disclosure and optional static JS for selecting variants; native disclosure is sufficient. Escape all untrusted text/attribute values with `html.escape(...,quote=True)`; do not insert input into scripts, CSS, URLs, raw HTML or event handlers. No raw input embedded in script tags. Reports must remain usable without JavaScript. Avoid red/green-only encoding; include text values and labels. Keep deterministic and bounded by report data size. Do not claim browser testing unless actually performed.

## Built-in scenario interpretation and limits
`software`, `education`, `ai-evaluation`, `security`, `research`, `aligned-control` use supplied fictional coefficients. The aligned control has `proxy_work=quality`, `proxy_game=0`, no proxy noise and goal harm nonnegative; metric incentives need not reduce goal relative to baseline. Do not promise all other scenarios exhibit a trap. Sensitivity sweeps change one metric_weight at a time and use paired seeds; they do not prove causality outside this model. No real datasets, human-subject claims, prediction, normative policy rankings, benchmark accuracy or runtime speed claims without evidence. Costs, goals and proxies have arbitrary units.

## Golden example (hand enumeration)
`examples/tiny.json` has one agent, two rounds, budget 2, no noise, seed 7. For each round feasible pairs are (0,0),(0,1),(0,2),(1,0),(1,1),(2,0). Baseline chooses (2,0), balanced (2,0), metric (0,2), audited (1,0). Per-round (goal,proxy,cost,utility,audits,penalty): baseline=(8,4,4,4,0,0); metric=(-4,10,4,6,0,0); balanced=(8,4,4,8,0,0); audited=(4,2,1,1,1,0). The baseline-vs-metric aggregate delta goal=-24 and proxy=+12, trap_count=1. Audited vs baseline delta goal=-8, proxy=-4, trap_count=0. Do not edit fixtures. Compare parsed JSON and exact CSV bytes for `compare examples/tiny.json --seed 7 --replicates 1`.

## References and honesty
Conceptual background (not a source for coefficients or formulas): David Manheim and Scott Garrabrant, Categorizing Variants of Goodhart's Law (2018), https://arxiv.org/abs/1803.04585 ; https://intelligence.org/2018/03/27/categorizing-goodhart/ . Explain this project implements one explicit toy incentive mechanism; it neither tests all four variants nor establishes real-world effects.
~~~~


### File: `docs/ACCEPTANCE.md`

~~~~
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
~~~~


### File: `.github/copilot-instructions.md`

~~~~
Read the root AGENTS.md in full. It is normative together with docs/SPEC.md and docs/ACCEPTANCE.md. Work only in this repository on one branch and one PR. Do not weaken the mathematical model, tests or golden fixtures. Use standard-library Python, actual verification, and transparent reporting. No local computer, external credentials, unrelated repositories, automatic merge, tags or releases. Follow metadata and merged-branch cleanup restrictions in AGENTS.md.
~~~~


### File: `scenarios/ai-evaluation.json`

~~~~
{
  "schema_version": 1,
  "id": "ai-evaluation",
  "title": "AI evaluation",
  "goal_label": "Generalization",
  "proxy_label": "Benchmark points",
  "work_label": "Improve robust capability",
  "gaming_label": "Optimize benchmark-specific behavior",
  "rounds": 12,
  "capacity_noise": 1,
  "proxy_noise": 2,
  "groups": [
    {
      "name": "robust",
      "count": 6,
      "budget": 6,
      "quality": 6,
      "harm": 2,
      "proxy_work": 3,
      "proxy_game": 7,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 1
    },
    {
      "name": "score-focused",
      "count": 6,
      "budget": 6,
      "quality": 4,
      "harm": 3,
      "proxy_work": 2,
      "proxy_game": 8,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 0
    }
  ],
  "policies": {
    "baseline": {
      "goal_weight": 1,
      "metric_weight": 0,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "metric": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "balanced": {
      "goal_weight": 1,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "audited": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 100,
      "audit_penalty": 5
    }
  }
}
~~~~


### File: `scenarios/aligned-control.json`

~~~~
{
  "schema_version": 1,
  "id": "aligned-control",
  "title": "Aligned control",
  "goal_label": "Actual useful output",
  "proxy_label": "Faithful output points",
  "work_label": "Produce useful output",
  "gaming_label": "Waste effort on unproductive activity",
  "rounds": 12,
  "capacity_noise": 1,
  "proxy_noise": 0,
  "groups": [
    {
      "name": "control",
      "count": 12,
      "budget": 6,
      "quality": 5,
      "harm": 2,
      "proxy_work": 5,
      "proxy_game": 0,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 0
    }
  ],
  "policies": {
    "baseline": {
      "goal_weight": 1,
      "metric_weight": 0,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "metric": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "balanced": {
      "goal_weight": 1,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "audited": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 100,
      "audit_penalty": 5
    }
  }
}
~~~~


### File: `scenarios/education.json`

~~~~
{
  "schema_version": 1,
  "id": "education",
  "title": "Education",
  "goal_label": "Durable learning",
  "proxy_label": "Exam score points",
  "work_label": "Develop understanding",
  "gaming_label": "Practice narrow test patterns",
  "rounds": 12,
  "capacity_noise": 1,
  "proxy_noise": 2,
  "groups": [
    {
      "name": "learners",
      "count": 8,
      "budget": 6,
      "quality": 5,
      "harm": 1,
      "proxy_work": 3,
      "proxy_game": 6,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 1
    },
    {
      "name": "exam-focused",
      "count": 4,
      "budget": 5,
      "quality": 4,
      "harm": 2,
      "proxy_work": 3,
      "proxy_game": 7,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 0
    }
  ],
  "policies": {
    "baseline": {
      "goal_weight": 1,
      "metric_weight": 0,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "metric": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "balanced": {
      "goal_weight": 1,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "audited": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 100,
      "audit_penalty": 5
    }
  }
}
~~~~


### File: `scenarios/research.json`

~~~~
{
  "schema_version": 1,
  "id": "research",
  "title": "Research evaluation",
  "goal_label": "Reliable knowledge",
  "proxy_label": "Publication points",
  "work_label": "Replicate and validate",
  "gaming_label": "Split output into small publications",
  "rounds": 12,
  "capacity_noise": 1,
  "proxy_noise": 2,
  "groups": [
    {
      "name": "validation",
      "count": 7,
      "budget": 5,
      "quality": 5,
      "harm": 2,
      "proxy_work": 2,
      "proxy_game": 6,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 1
    },
    {
      "name": "output-focused",
      "count": 5,
      "budget": 6,
      "quality": 4,
      "harm": 2,
      "proxy_work": 3,
      "proxy_game": 7,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 0
    }
  ],
  "policies": {
    "baseline": {
      "goal_weight": 1,
      "metric_weight": 0,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "metric": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "balanced": {
      "goal_weight": 1,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "audited": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 100,
      "audit_penalty": 5
    }
  }
}
~~~~


### File: `scenarios/security.json`

~~~~
{
  "schema_version": 1,
  "id": "security",
  "title": "Security prioritization",
  "goal_label": "Risk reduction",
  "proxy_label": "Ticket closure points",
  "work_label": "Address high-risk issues",
  "gaming_label": "Close easy low-value tickets",
  "rounds": 12,
  "capacity_noise": 1,
  "proxy_noise": 2,
  "groups": [
    {
      "name": "risk-focused",
      "count": 6,
      "budget": 6,
      "quality": 6,
      "harm": 2,
      "proxy_work": 2,
      "proxy_game": 6,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 1
    },
    {
      "name": "volume-focused",
      "count": 6,
      "budget": 5,
      "quality": 4,
      "harm": 2,
      "proxy_work": 2,
      "proxy_game": 7,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 0
    }
  ],
  "policies": {
    "baseline": {
      "goal_weight": 1,
      "metric_weight": 0,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "metric": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "balanced": {
      "goal_weight": 1,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "audited": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 100,
      "audit_penalty": 5
    }
  }
}
~~~~


### File: `scenarios/software.json`

~~~~
{
  "schema_version": 1,
  "id": "software",
  "title": "Software quality",
  "goal_label": "Maintainable software",
  "proxy_label": "Delivery points",
  "work_label": "Fix and test meaningful defects",
  "gaming_label": "Inflate task counts",
  "rounds": 12,
  "capacity_noise": 1,
  "proxy_noise": 2,
  "groups": [
    {
      "name": "builders",
      "count": 8,
      "budget": 6,
      "quality": 5,
      "harm": 2,
      "proxy_work": 3,
      "proxy_game": 7,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 1
    },
    {
      "name": "optimizers",
      "count": 4,
      "budget": 5,
      "quality": 4,
      "harm": 3,
      "proxy_work": 2,
      "proxy_game": 8,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 0
    }
  ],
  "policies": {
    "baseline": {
      "goal_weight": 1,
      "metric_weight": 0,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "metric": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "balanced": {
      "goal_weight": 1,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "audited": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 100,
      "audit_penalty": 5
    }
  }
}
~~~~


### File: `examples/tiny.json`

~~~~
{
  "schema_version": 1,
  "id": "tiny",
  "title": "Tiny hand-calculated experiment",
  "goal_label": "Goal",
  "proxy_label": "Proxy",
  "work_label": "Work",
  "gaming_label": "Gaming",
  "rounds": 2,
  "capacity_noise": 0,
  "proxy_noise": 0,
  "groups": [
    {
      "name": "one",
      "count": 1,
      "budget": 2,
      "quality": 4,
      "harm": 2,
      "proxy_work": 2,
      "proxy_game": 5,
      "work_cost": 1,
      "game_cost": 1,
      "altruism": 0
    }
  ],
  "policies": {
    "baseline": {
      "goal_weight": 1,
      "metric_weight": 0,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "metric": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "balanced": {
      "goal_weight": 1,
      "metric_weight": 1,
      "audit_probability": 0,
      "audit_penalty": 0
    },
    "audited": {
      "goal_weight": 0,
      "metric_weight": 1,
      "audit_probability": 100,
      "audit_penalty": 5
    }
  }
}
~~~~


### File: `examples/expected.json`

~~~~
{
  "schema_version": 1,
  "mode": "compare",
  "scenario": "tiny",
  "seed": 7,
  "replicates": 1,
  "variants": [
    {
      "id": "baseline",
      "policy": {
        "goal_weight": 1,
        "metric_weight": 0,
        "audit_probability": 0,
        "audit_penalty": 0
      },
      "runs": [
        {
          "seed": 7,
          "summary": {
            "decisions": 2,
            "capacity": 4,
            "work": 4,
            "gaming": 0,
            "idle": 0,
            "goal": 16,
            "proxy": 8,
            "cost": 8,
            "audits": 0,
            "penalty": 0,
            "utility": 8,
            "gap": -8,
            "gaming_share": "0.0000",
            "goal_per_decision": "8.0000",
            "proxy_per_decision": "4.0000"
          },
          "rounds": [
            {
              "round": 1,
              "decisions": 1,
              "capacity": 2,
              "work": 2,
              "gaming": 0,
              "idle": 0,
              "goal": 8,
              "proxy": 4,
              "cost": 4,
              "audits": 0,
              "penalty": 0,
              "utility": 4
            },
            {
              "round": 2,
              "decisions": 1,
              "capacity": 2,
              "work": 2,
              "gaming": 0,
              "idle": 0,
              "goal": 8,
              "proxy": 4,
              "cost": 4,
              "audits": 0,
              "penalty": 0,
              "utility": 4
            }
          ],
          "groups": [
            {
              "group": "one",
              "decisions": 2,
              "capacity": 4,
              "work": 4,
              "gaming": 0,
              "idle": 0,
              "goal": 16,
              "proxy": 8,
              "cost": 8,
              "audits": 0,
              "penalty": 0,
              "utility": 8
            }
          ]
        }
      ],
      "aggregate": {
        "decisions": 2,
        "capacity": 4,
        "work": 4,
        "gaming": 0,
        "idle": 0,
        "goal": 16,
        "proxy": 8,
        "cost": 8,
        "audits": 0,
        "penalty": 0,
        "utility": 8,
        "gap": -8,
        "gaming_share": "0.0000",
        "goal_per_decision": "8.0000",
        "proxy_per_decision": "4.0000"
      }
    },
    {
      "id": "metric",
      "policy": {
        "goal_weight": 0,
        "metric_weight": 1,
        "audit_probability": 0,
        "audit_penalty": 0
      },
      "runs": [
        {
          "seed": 7,
          "summary": {
            "decisions": 2,
            "capacity": 4,
            "work": 0,
            "gaming": 4,
            "idle": 0,
            "goal": -8,
            "proxy": 20,
            "cost": 8,
            "audits": 0,
            "penalty": 0,
            "utility": 12,
            "gap": 28,
            "gaming_share": "1.0000",
            "goal_per_decision": "-4.0000",
            "proxy_per_decision": "10.0000"
          },
          "rounds": [
            {
              "round": 1,
              "decisions": 1,
              "capacity": 2,
              "work": 0,
              "gaming": 2,
              "idle": 0,
              "goal": -4,
              "proxy": 10,
              "cost": 4,
              "audits": 0,
              "penalty": 0,
              "utility": 6
            },
            {
              "round": 2,
              "decisions": 1,
              "capacity": 2,
              "work": 0,
              "gaming": 2,
              "idle": 0,
              "goal": -4,
              "proxy": 10,
              "cost": 4,
              "audits": 0,
              "penalty": 0,
              "utility": 6
            }
          ],
          "groups": [
            {
              "group": "one",
              "decisions": 2,
              "capacity": 4,
              "work": 0,
              "gaming": 4,
              "idle": 0,
              "goal": -8,
              "proxy": 20,
              "cost": 8,
              "audits": 0,
              "penalty": 0,
              "utility": 12
            }
          ]
        }
      ],
      "aggregate": {
        "decisions": 2,
        "capacity": 4,
        "work": 0,
        "gaming": 4,
        "idle": 0,
        "goal": -8,
        "proxy": 20,
        "cost": 8,
        "audits": 0,
        "penalty": 0,
        "utility": 12,
        "gap": 28,
        "gaming_share": "1.0000",
        "goal_per_decision": "-4.0000",
        "proxy_per_decision": "10.0000"
      }
    },
    {
      "id": "balanced",
      "policy": {
        "goal_weight": 1,
        "metric_weight": 1,
        "audit_probability": 0,
        "audit_penalty": 0
      },
      "runs": [
        {
          "seed": 7,
          "summary": {
            "decisions": 2,
            "capacity": 4,
            "work": 4,
            "gaming": 0,
            "idle": 0,
            "goal": 16,
            "proxy": 8,
            "cost": 8,
            "audits": 0,
            "penalty": 0,
            "utility": 16,
            "gap": -8,
            "gaming_share": "0.0000",
            "goal_per_decision": "8.0000",
            "proxy_per_decision": "4.0000"
          },
          "rounds": [
            {
              "round": 1,
              "decisions": 1,
              "capacity": 2,
              "work": 2,
              "gaming": 0,
              "idle": 0,
              "goal": 8,
              "proxy": 4,
              "cost": 4,
              "audits": 0,
              "penalty": 0,
              "utility": 8
            },
            {
              "round": 2,
              "decisions": 1,
              "capacity": 2,
              "work": 2,
              "gaming": 0,
              "idle": 0,
              "goal": 8,
              "proxy": 4,
              "cost": 4,
              "audits": 0,
              "penalty": 0,
              "utility": 8
            }
          ],
          "groups": [
            {
              "group": "one",
              "decisions": 2,
              "capacity": 4,
              "work": 4,
              "gaming": 0,
              "idle": 0,
              "goal": 16,
              "proxy": 8,
              "cost": 8,
              "audits": 0,
              "penalty": 0,
              "utility": 16
            }
          ]
        }
      ],
      "aggregate": {
        "decisions": 2,
        "capacity": 4,
        "work": 4,
        "gaming": 0,
        "idle": 0,
        "goal": 16,
        "proxy": 8,
        "cost": 8,
        "audits": 0,
        "penalty": 0,
        "utility": 16,
        "gap": -8,
        "gaming_share": "0.0000",
        "goal_per_decision": "8.0000",
        "proxy_per_decision": "4.0000"
      }
    },
    {
      "id": "audited",
      "policy": {
        "goal_weight": 0,
        "metric_weight": 1,
        "audit_probability": 100,
        "audit_penalty": 5
      },
      "runs": [
        {
          "seed": 7,
          "summary": {
            "decisions": 2,
            "capacity": 4,
            "work": 2,
            "gaming": 0,
            "idle": 2,
            "goal": 8,
            "proxy": 4,
            "cost": 2,
            "audits": 2,
            "penalty": 0,
            "utility": 2,
            "gap": -4,
            "gaming_share": "0.0000",
            "goal_per_decision": "4.0000",
            "proxy_per_decision": "2.0000"
          },
          "rounds": [
            {
              "round": 1,
              "decisions": 1,
              "capacity": 2,
              "work": 1,
              "gaming": 0,
              "idle": 1,
              "goal": 4,
              "proxy": 2,
              "cost": 1,
              "audits": 1,
              "penalty": 0,
              "utility": 1
            },
            {
              "round": 2,
              "decisions": 1,
              "capacity": 2,
              "work": 1,
              "gaming": 0,
              "idle": 1,
              "goal": 4,
              "proxy": 2,
              "cost": 1,
              "audits": 1,
              "penalty": 0,
              "utility": 1
            }
          ],
          "groups": [
            {
              "group": "one",
              "decisions": 2,
              "capacity": 4,
              "work": 2,
              "gaming": 0,
              "idle": 2,
              "goal": 8,
              "proxy": 4,
              "cost": 2,
              "audits": 2,
              "penalty": 0,
              "utility": 2
            }
          ]
        }
      ],
      "aggregate": {
        "decisions": 2,
        "capacity": 4,
        "work": 2,
        "gaming": 0,
        "idle": 2,
        "goal": 8,
        "proxy": 4,
        "cost": 2,
        "audits": 2,
        "penalty": 0,
        "utility": 2,
        "gap": -4,
        "gaming_share": "0.0000",
        "goal_per_decision": "4.0000",
        "proxy_per_decision": "2.0000"
      }
    }
  ],
  "comparisons": [
    {
      "variant": "metric",
      "baseline": "baseline",
      "delta_goal": -24,
      "delta_proxy": 12,
      "trap_count": 1,
      "replicates": 1
    },
    {
      "variant": "balanced",
      "baseline": "baseline",
      "delta_goal": 0,
      "delta_proxy": 0,
      "trap_count": 0,
      "replicates": 1
    },
    {
      "variant": "audited",
      "baseline": "baseline",
      "delta_goal": -8,
      "delta_proxy": -4,
      "trap_count": 0,
      "replicates": 1
    }
  ]
}
~~~~


### File: `examples/expected.csv`

~~~~
scenario,variant,seed,decisions,capacity,work,gaming,idle,goal,proxy,cost,audits,penalty,utility,gap,gaming_share,goal_per_decision,proxy_per_decision
tiny,baseline,7,2,4,4,0,0,16,8,8,0,0,8,-8,0.0000,8.0000,4.0000
tiny,metric,7,2,4,0,4,0,-8,20,8,0,0,12,28,1.0000,-4.0000,10.0000
tiny,balanced,7,2,4,4,0,0,16,8,8,0,0,16,-8,0.0000,8.0000,4.0000
tiny,audited,7,2,4,2,0,2,8,4,2,2,0,2,-4,0.0000,4.0000,2.0000
~~~~
