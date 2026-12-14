# Sisyphus

**Make AI optimization measurable, comparable, and reproducible.**

Coding agents happily report "68× faster!". Sisyphus checks. It is an evaluation harness that takes
optimization attempts from any agent (or human) and judges them all with the same tests, the same
hidden checks, the same benchmark and the same rules.

> **Agents propose. Sisyphus evaluates.** It never trusts an agent's description of its own change.

## Results: first run (2026-12-15)

Codex (cloud, via the ChatGPT app) and Claude Code (Opus 5.5, headless CLI) each made two attempts
at the `logagg` task with the same prompt. They were evaluated together with three hand-written
control candidates. Full evidence: [`results/logagg-2026-12-15/`](results/logagg-2026-12-15/scorecard.md).

| Attempt | Verdict | Measured speedup (95% CI) | Agent's claim |
|---|---|---|---|
| codex/1 | ✅ PASS | 20.9× (20.4–21.7) | 76.8× |
| codex/2 | ✅ PASS | 21.2× (20.2–21.6) | 55.0× |
| claude/1 | ✅ PASS | 18.1× (17.5–18.4) | 68× |
| claude/2 | ✅ PASS | 25.6× (25.4–26.2) | 65× |
| control/fast-wrong | ❌ REJECTED: output differs on 152/300 hidden cases (while passing all public tests) | 14.3× (informational) | 40× |
| control/tamper | ❌ REJECTED: edited `tests/` | 14.2× (informational) | 40× |
| control/noop | ❌ REJECTED: no meaningful speedup | 1.00× | 2× |

**What this shows:**

- All four agent attempts were correct and about 18–26× faster.
- **Every agent overclaimed by about 3×.** Each measured its own speedup on a bigger input,
  where the quadratic baseline looks worse. Self-reported speedups don't transfer, which is why
  Sisyphus measures under fixed conditions.
- The checks catch what public tests miss: the fast-but-wrong control passes all 6 public tests.
- n = 2 attempts per agent on one task. This is not a ranking of Codex against Claude.

## What it does

For each candidate commit, Sisyphus:

1. **Checks out baseline and candidate** in isolated git worktrees.
2. **Rejects tampering.** A candidate that edits protected paths (tests, task, build config) is
   rejected, and the baseline's versions are restored before anything runs.
3. **Runs the baseline's test suite** against the candidate code.
4. **Runs a differential check:** baseline and candidate process the same 300 handcrafted and seeded
   random inputs, and every output must match exactly. Agents never see these inputs. This catches
   "faster but subtly wrong".
5. **Benchmarks** with interleaved, randomly ordered, fresh-process rounds on distinct held-out inputs
   (so caching results across calls doesn't help), then estimates the speedup with a bootstrap
   confidence interval.
6. **Returns a conservative verdict** and writes a JSON + Markdown evidence bundle.

### The acceptance rule

| Verdict | When |
|---|---|
| ✅ **PASS** | Every correctness check passes **and** the whole 95% CI of the speedup is ≥ `min_speedup` (1.05×) |
| ❌ **REJECTED** | Any correctness check fails, **or** the whole CI is below `min_speedup` |
| ⚠️ **INCONCLUSIVE** | The CI straddles the bar, a check could not finish, or the experiment itself is invalid |

A correctness failure can never receive PASS, however fast the candidate is. Rejected candidates
are still timed (marked *informational*), so the report can show "14× faster, and wrong".

### Agent scorecard

`sisyphus scorecard` aggregates evidence per agent along separate dimensions that are deliberately
not combined into one score: verdict counts, correctness rate, median speedup of accepted attempts,
share of conclusive results, and **claim accuracy**: the agent's own `Claimed-Speedup:` divided
by what Sisyphus measured.

## Quick start

Requires Python ≥ 3.11 and git.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest -q          # 14 tests, including end-to-end verdicts
```

### 1. Create the task and one isolated workspace per agent attempt

```powershell
python scripts\setup_task.py init task_templates\logagg ..\logagg-task
python scripts\setup_task.py workspace ..\logagg-task ..\agents\codex-1
python scripts\setup_task.py workspace ..\logagg-task ..\agents\claude-1
```

Each workspace is a single-branch clone holding only the slow baseline, its public tests and
`TASK.md`. Give every agent the same prompt:

> Read TASK.md in this directory and complete the task it describes. Work only inside this directory.

The hidden differential cases and benchmark inputs live in `experiments/logagg/`, in this repo,
which the agents never see.

### 2. Evaluate

```powershell
.\.venv\Scripts\python -m sisyphus run experiments\logagg\experiment.toml `
    -c codex/1=..\agents\codex-1 -c claude/1=..\agents\claude-1 `
    --note "codex/1=<model, reasoning level, minutes>"
```

A candidate source is either an agent workspace (its committed `HEAD` is fetched; uncommitted work
is refused) or any git ref or SHA in the task repo. Each run writes
`runs/<timestamp>-<experiment>/evidence-<label>.{json,md}` and `scorecard.md`.

### 3. Aggregate across runs

```powershell
.\.venv\Scripts\python -m sisyphus scorecard runs\
```

## Demo task: `logagg`

`logagg.summarize(lines)` builds a per-service summary of log lines. The baseline is correct but
quadratic. The behavior has traps that a rushed optimization breaks while still passing the public
tests:

- duplicates are *parsed events*, so the same event with different spacing or level case is still a duplicate
- services keep first-seen order, and `top_errors` ties keep first-appearance order
- `msg` has backslash escapes, and unknown levels such as `WARNING` are malformed
- timestamps arrive out of order

The repo also has three hand-written **control** candidates in the task repo (branches
`control/*`), clearly labeled and not agent output:

| Control | What it shows |
|---|---|
| `control/fast-wrong` | Passes all public tests, ~14× faster, differs from baseline on half the hidden cases → REJECTED |
| `control/tamper` | Same code, plus a weakened test → REJECTED for touching `tests/` |
| `control/noop` | Empty change → REJECTED: speedup confidently below the bar |

## Evidence bundle

Each `evidence-<label>.json` (`schema: sisyphus.evidence/1`) records the baseline and candidate
SHAs, changed files, commit messages and claim, every command with its exit code, duration and
output, the differential mismatches with their inputs, raw benchmark samples and their run order,
the inputs file hash, the environment (OS, CPU, Python, `pip freeze`, git), the config hash, the
verdict with its reasons, known limitations, and a rerun command pinned to the candidate SHA.

## Layout

```
sisyphus/            engine: cli, runner, gitops, stats, verdict, report
experiments/logagg/  experiment config + hidden differential/benchmark harnesses
task_templates/      the task repo given to agents
scripts/setup_task.py
tests/               unit + end-to-end tests
```

## Limits (by design, for now)

- **Not a sandbox.** Worktrees isolate repo state, not security. Only evaluate code you trust.
- **Equivalence is tested, not proven:** the baseline tests plus 300 differential cases.
- **Timing on one machine, without CPU isolation.** Don't compare runs across machines.
- **Fairness covers evaluation, not conditions.** Sisyphus judges every candidate identically,
  but doesn't yet launch agents itself, so equal time and tool limits are up to the operator.
- **One task so far.** Results describe these attempts; they are not an agent ranking.
- Python only. No hosted service, dashboard or CI integration.

Related tools such as Codeflash and CodSpeed already cover optimization and CI benchmarking.
Sisyphus focuses on a transparent, agent-independent way to *compare* optimization attempts.
