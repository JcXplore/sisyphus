# Sisyphus

**Make AI optimization measurable, comparable, and reproducible.**

Ask a coding agent to make your code faster, and it will tell you it did: *"68× faster, output
verified identical."* Sisyphus is the independent check. It takes optimization attempts from any
agent (Codex, Claude Code or a human), judges them all against the same hidden checks, benchmark
and rules, and returns a verdict with evidence you can inspect and rerun.

> **Agents propose. Sisyphus evaluates.** It never trusts an agent's description of its own change.

## Results

Codex (cloud, started from the ChatGPT app) and Claude Code (Opus 5.5, headless CLI) each made two
independent attempts at two optimization tasks, with identical prompts. Sisyphus evaluated each
attempt alongside hand-written **control** candidates built to fail in specific ways.

| Task | Attempt | Verdict | Measured speedup (95% CI) | Agent's own claim |
|---|---|---|---|---|
| logagg | codex/1 | ✅ PASS | 20.9× (20.4–21.7) | 76.8× |
| logagg | codex/2 | ✅ PASS | 21.2× (20.2–21.6) | 55.0× |
| logagg | claude/1 | ✅ PASS | 18.1× (17.5–18.4) | 68× |
| logagg | claude/2 | ✅ PASS | 25.6× (25.4–26.2) | 65× |
| logagg | *control/fast-wrong* | ❌ REJECTED: wrong on 152/300 hidden cases | 14.3× (informational) | 40× |
| logagg | *control/tamper* | ❌ REJECTED: edited the tests | 14.2× (informational) | 40× |
| logagg | *control/noop* | ❌ REJECTED: no meaningful speedup | 1.00× | 2× |
| ledger | codex/1 | ✅ PASS | 50.5× (49.8–52.0) | 34× |
| ledger | codex/2 | ✅ PASS | 48.2× (46.6–49.9) | 45× |
| ledger | claude/1 | ✅ PASS | 56.7× (56.1–57.8) | 40× |
| ledger | claude/2 | ✅ PASS | 58.1× (57.3–59.0) | 140× |
| ledger | *control/fast-wrong* | ❌ REJECTED: wrong on 207/400 hidden cases | 39.5× (informational) | 50× |

**What we learned**

1. **The agents were good at correctness.** All 8 agent attempts kept behavior identical across
   700 hidden cases, including the ledger task's decimal-rounding, `-0.00` and Unicode traps.
   Several agents said they had fuzzed their change against the original, and Sisyphus confirmed it
   independently.
2. **Agents' speed claims are unreliable in both directions.** On logagg, every agent overclaimed
   by about 3×. On ledger, claims ranged from 0.6× to 2.4× of the measurement: three
   underclaimed and one claimed 140× for a 58× result. Each agent benchmarked its own input
   at its own size, so the claims can't be compared. Sisyphus measures every attempt under the
   same fixed conditions.
3. **Public tests are not enough.** The `fast-wrong` controls pass every public test, are 14–40×
   faster, and are still rejected. Without the hidden differential check, they would have shipped.
4. **This isn't a ranking:** 2 attempts per agent on 2 tasks. On these tasks, Claude's ledger
   attempts measured slightly faster and Codex's claims were closer to its measurements. That
   difference is too small and too sample-dependent to generalize.

Full evidence for every row: [`results/`](results/), with the combined scorecard in
[`results/scorecard.md`](results/scorecard.md).

### What a catch looks like

The ledger `fast-wrong` control replaces `Decimal` with integer cents, a classic optimization. It
passes all 6 public tests. Sisyphus finds the input where it changes behavior:

```
Input:      a;-0.001

Baseline:   {"balance": "-0.00", "overdrafts": 1, ...}   # the account did go negative
Candidate:  {"balance": "0.00",  "overdrafts": 0, ...}   # the overdraft disappears
```

## How it works

```mermaid
flowchart LR
    A[Agent workspace<br/>or PR branch] -->|commit| B(Import candidate<br/>pinned to SHA)
    B --> C{Protected paths<br/>untouched?}
    C -->|no| R[❌ REJECTED]
    C -->|yes| D[Baseline's test suite<br/>on candidate code]
    D -->|fail| R
    D -->|pass| E[Differential check<br/>hidden inputs vs baseline]
    E -->|any mismatch| R
    E -->|identical| F[Interleaved benchmark<br/>bootstrap 95% CI]
    F -->|CI ≥ bar| P[✅ PASS]
    F -->|CI < bar| R
    F -->|CI straddles bar| I[⚠️ INCONCLUSIVE]
```

For every candidate commit, Sisyphus:

1. **Checks out baseline and candidate** in separate git worktrees, pinned by SHA.
2. **Rejects tampering.** Editing protected paths (tests, task, build config) means REJECTED, and
   the baseline's versions are restored before anything runs.
3. **Runs the baseline's test suite** against the candidate code.
4. **Runs a differential check.** Baseline and candidate both process the same 300–400
   handcrafted and seeded random inputs, and every output must match exactly. Agents never see
   these inputs.
5. **Benchmarks fairly.** Each round launches fresh processes for baseline and candidate in random
   order. Inputs are held out and distinct, so memoizing results doesn't help. The speedup is
   estimated with a bootstrap confidence interval.
6. **Writes evidence:** a JSON + Markdown bundle per candidate, plus a per-agent scorecard.

### The acceptance rule

| Verdict | When |
|---|---|
| ✅ **PASS** | Every correctness check passes **and** the whole 95% CI of the speedup is ≥ `min_speedup` (1.05×) |
| ❌ **REJECTED** | Any correctness check fails, **or** the whole CI is below `min_speedup` |
| ⚠️ **INCONCLUSIVE** | The CI straddles the bar, a check couldn't finish, or the experiment itself is invalid |

A correctness failure can **never** get PASS, however fast the candidate is. This is enforced in
[`sisyphus/verdict.py`](sisyphus/verdict.py) and covered by tests. Rejected candidates are still
timed and marked *informational*, so the report can say "14× faster, and wrong".

### How it resists gaming

An agent that optimizes against an evaluator will find its weak spots. Each known weak spot has a
specific defense:

| Shortcut an agent could take | Defense |
|---|---|
| Edit or delete failing tests | Protected paths: REJECTED, and baseline tests are restored before running |
| Pass the public tests but change behavior elsewhere | Hidden differential inputs, compared output by output |
| Tune for the benchmark input | Benchmark inputs are held out and generated from a private seed |
| Cache results between benchmark calls | Every timed call gets a distinct input |
| Get lucky with a noisy timing run | Interleaved fresh-process rounds, and a confidence interval instead of a single number |
| Shadow standard-library modules from the candidate repo | Harnesses run with `python -I`, and candidate code is appended to the end of `sys.path` |
| Claim a big speedup | The claim is recorded and compared against the measurement, never used to decide |

## Try it

Requires Python ≥ 3.11 and git.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest -q          # 14 tests, including end-to-end verdicts
```

### See it catch bad candidates (about 1 minute per task)

```powershell
.\.venv\Scripts\python scripts\demo.py logagg     # or: ledger
```

This builds a throwaway task repo and evaluates four candidates:

```
[reference/good]     PASS: Correctness checks passed; speedup 25.02x (95% CI 24.59x-25.44x) clears the 1.05x bar.
[control/fast-wrong] REJECTED: Output differs from baseline on 152 of 300 differential cases.
[control/tamper]     REJECTED: Modified protected paths: tests/test_summarize.py
[control/noop]       REJECTED: Correctness checks passed, but speedup 1.01x (95% CI 0.99x-1.02x) is confidently below the 1.05x bar.
```

The evidence lands in `runs/demo/`. `reference/good` is Claude Code's attempt 2 from the results
above. The controls are hand-written in [`experiments/<task>/controls/`](experiments/logagg/controls/).

### Evaluate real agents

**1. Create the task repo, and an isolated workspace per agent attempt**

```powershell
python scripts\setup_task.py init task_templates\logagg ..\logagg-task
python scripts\setup_task.py workspace ..\logagg-task ..\agents\codex-1
```

A workspace is a single-branch clone with only the slow baseline, its public tests and `TASK.md`.
Give every agent the same prompt:

> Read TASK.md in this directory and complete the task it describes. Work only inside this directory.

For cloud agents such as Codex in the ChatGPT app, push the task repo to a **private** GitHub repo
and evaluate the PR branches.

**2. Evaluate**

```powershell
.\.venv\Scripts\python -m sisyphus run experiments\logagg\experiment.toml `
    -c codex/1=..\agents\codex-1 `
    -c claude/1=origin/some-pr-branch `
    --note "codex/1=model, reasoning level, minutes"
```

A candidate source is an agent workspace (its committed `HEAD`; uncommitted work is refused) or
any git ref or SHA in the task repo. Output: `runs/<timestamp>-<experiment>/` with
`evidence-<label>.json`, `evidence-<label>.md` and `scorecard.md`.

**3. Aggregate across runs and tasks**

```powershell
.\.venv\Scripts\python -m sisyphus scorecard results\
```

## The tasks

Each task is a correct but quadratic Python function, plus behavior that a rushed optimization
breaks while still passing the public tests.

| Task | Function | Traps |
|---|---|---|
| **logagg** | `summarize(lines)`: per-service log summary | Duplicates are *parsed events* (different spacing or case is still a duplicate); first-seen ordering; tie-breaking; escaped quotes; unknown levels; out-of-order timestamps |
| **ledger** | `report(rows)`: per-account balances | Exact `Decimal` math (floats lose `0.1+0.2-0.3`); banker's rounding (`0.005 → 0.00`, `0.015 → 0.02`); `-0.00`; overdrafts on tiny negatives; NFC + casefold names (`Straße` = `STRASSE`, composed = decomposed `é`); `1E+2`, `1_000`, `+3` amounts |

Adding a task takes a template repo (`task_templates/<name>/`) plus an experiment folder with a
`gen.py` (`differential_cases`, `benchmark_inputs`, `warmup_input`) and an `experiment.toml`. The
harnesses in `experiments/harness/` are shared.

## Evidence bundle

Each `evidence-<label>.json` (`schema: sisyphus.evidence/1`) records:

- baseline and candidate SHAs, changed files, commit messages and the agent's claim
- every command with its exit code, duration and output tail
- differential mismatches, each with its input and both outputs
- raw benchmark samples, their run order and the hash of the inputs file
- the environment: OS, CPU, Python, `pip freeze`, git
- hashes of the config, harnesses and generator
- the verdict with its reasons, known limitations, and a rerun command pinned to the candidate SHA

## Limits

- **Not a sandbox.** Worktrees isolate repo state, not security. Only evaluate code you trust.
- **Equivalence is tested, not proven:** the baseline tests plus a few hundred differential cases.
- **Timing comes from one machine without CPU isolation.** Don't compare runs across machines.
- **Fair evaluation, not fully fair conditions.** Every candidate is judged identically, but
  Sisyphus doesn't launch the agents itself, so equal time and tool limits are up to the operator.
- **The hidden checks are in this public repo.** For ledger, they were pushed only after every
  agent run finished. For logagg, they were already public while the Codex attempts ran; we
  didn't verify whether those Codex sessions had internet access. A real deployment keeps
  experiments private.
- Python only. No hosted service, dashboard or CI integration.

Codeflash and CodSpeed already cover automated optimization and CI benchmarking. Sisyphus
focuses on something narrower: a transparent, agent-independent way to *compare* optimization
attempts, including the agents' own claims.

## Layout

```
sisyphus/             engine: cli, runner, gitops, stats, verdict, report
experiments/harness/  shared differential + benchmark harnesses
experiments/<task>/   experiment.toml + hidden input generator
task_templates/       the repos given to agents
results/              evidence from the runs above
scripts/               setup_task.py (task repos, agent workspaces), demo.py
tests/                unit + end-to-end tests
```
