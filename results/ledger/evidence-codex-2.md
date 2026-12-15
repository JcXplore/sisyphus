# ✅ PASS: codex/2

**Experiment:** ledger-report  
**Baseline:** `83c8493717` (main)  
**Candidate:** `cc884e4536` from ref origin/codex/ledger-attempt-2  
**Agent notes:** Codex cloud (ChatGPT app), branch codex/ledger-attempt-2  

## Verdict

- Correctness checks passed; speedup 48.21x (95% CI 46.62x–49.92x) clears the 1.05x bar.
- Rule: PASS needs every correctness check to pass **and** the 95% confidence interval of the speedup at or above 1.05x.

## Correctness

| Check | Result | Detail |
|---|---|---|
| Protected paths untouched | pass | rules: tests/, TASK.md, pyproject.toml, .gitignore |
| Baseline test suite | pass | `6 passed in 0.04s` |
| Output equals baseline | pass | 0 of 400 cases differ |

## Performance

| Measure | Value |
|---|---|
| Speedup | **48.21x** |
| 95% CI | 46.62x – 49.92x |
| Baseline median | 3.1260 s (CV 0.7%) |
| Candidate median | 0.0648 s (CV 4.4%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **45.00x**; Sisyphus measured **48.21x**.
The claim is 0.93× the measurement.

## Environment

- Windows-10-10.0.19045-SP0, AMD64 Family 23 Model 24 Stepping 1, AuthenticAMD, 4 logical CPUs
- Python 3.14.6 (C:\Users\jcerm\Desktop\sisyphus\.venv\Scripts\python.exe)
- git version 2.56.1.windows.2, sisyphus 0.1.0
- Timing isolation: none (no CPU pinning or frequency control)
- Config `C:\Users\jcerm\Desktop\sisyphus\experiments\ledger\experiment.toml` sha256 `3c8e39213ec6f39d…`

## Limitations

- Behavioral equivalence was checked on 400 handcrafted and generated cases (seed 777) plus the baseline test suite. It is not proven for all inputs.
- Timings come from one machine without CPU isolation. Do not compare them across machines.
- Git worktrees isolate repository state, not security. Candidate code ran with the user's privileges.
- One task. This result alone does not rank agents.

## Rerun

```
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\ledger\experiment.toml --candidate codex/2=cc884e4536fee89b6b8c6f93cdf771cac0268735 --yes
```
