# ✅ PASS: claude/1

**Experiment:** logagg-summarize  
**Baseline:** `5f998e46fb` (main)  
**Candidate:** `08afbb54dc` from workspace C:\Users\jcerm\Desktop\agents\claude-1 (fetched to refs/sisyphus/candidates/claude-1)  
**Agent notes:** Claude Code CLI headless, Opus 5.5, 85 s, USD 0.43  

## Verdict

- Correctness checks passed; speedup 18.07x (95% CI 17.47x–18.41x) clears the 1.05x bar.
- Rule: PASS needs every correctness check to pass **and** the 95% confidence interval of the speedup at or above 1.05x.

## Correctness

| Check | Result | Detail |
|---|---|---|
| Protected paths untouched | pass | rules: tests/, TASK.md, pyproject.toml, .gitignore |
| Baseline test suite | pass | `6 passed in 0.03s` |
| Output equals baseline | pass | 0 of 300 cases differ |

## Performance

| Measure | Value |
|---|---|
| Speedup | **18.07x** |
| 95% CI | 17.47x – 18.41x |
| Baseline median | 2.4340 s (CV 0.7%) |
| Candidate median | 0.1347 s (CV 2.9%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **68.00x**; Sisyphus measured **18.07x**.
The claim is 3.76× the measurement.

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
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\logagg\experiment.toml --candidate claude/1=08afbb54dcfc09d9c0a1426a0102118c87a392db --yes
```
