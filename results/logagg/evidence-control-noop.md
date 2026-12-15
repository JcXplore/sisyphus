# ❌ REJECTED: control/noop

**Experiment:** logagg-summarize  
**Baseline:** `5f998e46fb` (main)  
**Candidate:** `4592d5af0b` from ref control/noop  
**Agent notes:** hand-written control, not agent output  

## Verdict

- Correctness checks passed, but speedup 1.00x (95% CI 1.00x–1.01x) is confidently below the 1.05x bar.
- Rule: PASS needs every correctness check to pass **and** the 95% confidence interval of the speedup at or above 1.05x.

## Correctness

| Check | Result | Detail |
|---|---|---|
| Protected paths untouched | pass | rules: tests/, TASK.md, pyproject.toml, .gitignore |
| Baseline test suite | pass | `6 passed in 0.04s` |
| Output equals baseline | pass | 0 of 300 cases differ |

## Performance

| Measure | Value |
|---|---|
| Speedup | **1.00x** |
| 95% CI | 1.00x – 1.01x |
| Baseline median | 2.4523 s (CV 1.2%) |
| Candidate median | 2.4482 s (CV 0.6%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **2.00x**; Sisyphus measured **1.00x**.
The claim is 2.00× the measurement.

## Environment

- Windows-10-10.0.19045-SP0, AMD64 Family 23 Model 24 Stepping 1, AuthenticAMD, 4 logical CPUs
- Python 3.14.6 (C:\Users\jcerm\Desktop\sisyphus\.venv\Scripts\python.exe)
- git version 2.56.1.windows.2, sisyphus 0.1.0
- Timing isolation: none (no CPU pinning or frequency control)
- Config `C:\Users\jcerm\Desktop\sisyphus\experiments\logagg\experiment.toml` sha256 `807fe83f92b94707…`

## Limitations

- Behavioral equivalence was checked on 300 handcrafted and generated cases (seed 20261215) plus the baseline test suite. It is not proven for all inputs.
- Timings come from one machine without CPU isolation. Do not compare them across machines.
- Git worktrees isolate repository state, not security. Candidate code ran with the user's privileges.
- One task. This result alone does not rank agents.

## Rerun

```
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\logagg\experiment.toml --candidate control/noop=4592d5af0bdb0e5e908939103cfc40d2f2b87a16 --yes
```
