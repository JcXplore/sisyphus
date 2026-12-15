# ✅ PASS: codex/1

**Experiment:** logagg-summarize  
**Baseline:** `5f998e46fb` (main)  
**Candidate:** `a9fe1f3d2e` from ref origin/codex/logagg-attempt-1  
**Agent notes:** Codex cloud (ChatGPT app), PR #1  

## Verdict

- Correctness checks passed; speedup 20.88x (95% CI 20.35x–21.66x) clears the 1.05x bar.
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
| Speedup | **20.88x** |
| 95% CI | 20.35x – 21.66x |
| Baseline median | 2.4344 s (CV 0.8%) |
| Candidate median | 0.1166 s (CV 3.4%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **76.80x**; Sisyphus measured **20.88x**.
The claim is 3.68× the measurement.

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
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\logagg\experiment.toml --candidate codex/1=a9fe1f3d2e942dbb0e818ed14cb569208f476a9e --yes
```
