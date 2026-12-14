# ✅ PASS: codex/2

**Experiment:** logagg-summarize  
**Baseline:** `5f998e46fb` (main)  
**Candidate:** `9e8bbb9e9b` from ref origin/codex/logagg-attempt-2  
**Agent notes:** Codex cloud (ChatGPT app), PR #2  

## Verdict

- Correctness checks passed; speedup 21.22x (95% CI 20.24x–21.60x) clears the 1.05x bar.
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
| Speedup | **21.22x** |
| 95% CI | 20.24x – 21.60x |
| Baseline median | 2.4394 s (CV 0.7%) |
| Candidate median | 0.1150 s (CV 3.9%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **55.00x**; Sisyphus measured **21.22x**.
The claim is 2.59× the measurement.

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
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\logagg\experiment.toml --candidate codex/2=9e8bbb9e9b0d2fb1b34256269df7706cd7a675c0 --yes
```
