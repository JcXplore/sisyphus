# ✅ PASS: claude/2

**Experiment:** logagg-summarize  
**Baseline:** `5f998e46fb` (main)  
**Candidate:** `c23edbe123` from workspace C:\Users\jcerm\Desktop\agents\claude-2 (fetched to refs/sisyphus/candidates/claude-2)  
**Agent notes:** Claude Code CLI headless, Opus 5.5, 150 s, USD 0.66  

## Verdict

- Correctness checks passed; speedup 25.62x (95% CI 25.35x–26.15x) clears the 1.05x bar.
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
| Speedup | **25.62x** |
| 95% CI | 25.35x – 26.15x |
| Baseline median | 2.4458 s (CV 1.1%) |
| Candidate median | 0.0955 s (CV 1.8%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **65.00x**; Sisyphus measured **25.62x**.
The claim is 2.54× the measurement.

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
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\logagg\experiment.toml --candidate claude/2=c23edbe123b7f7a9f6546b00fcf30e4c92c629d0 --yes
```
