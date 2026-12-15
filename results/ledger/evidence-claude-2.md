# ✅ PASS: claude/2

**Experiment:** ledger-report  
**Baseline:** `83c8493717` (main)  
**Candidate:** `13184df20f` from workspace C:\Users\jcerm\Desktop\agents\ledger-claude-2 (fetched to refs/sisyphus/candidates/claude-2)  
**Agent notes:** Claude Code CLI headless, Opus 5.5, 82 s, USD 0.39  

## Verdict

- Correctness checks passed; speedup 58.09x (95% CI 57.30x–58.98x) clears the 1.05x bar.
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
| Speedup | **58.09x** |
| 95% CI | 57.30x – 58.98x |
| Baseline median | 3.1265 s (CV 0.6%) |
| Candidate median | 0.0538 s (CV 2.1%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **140.00x**; Sisyphus measured **58.09x**.
The claim is 2.41× the measurement.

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
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\ledger\experiment.toml --candidate claude/2=13184df20f29a458f629edf01ca82267446c8b12 --yes
```
