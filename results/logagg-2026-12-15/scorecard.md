# Sisyphus scorecard

**Tasks:** logagg-summarize (1 task) · **Attempts:** 7

> Small sample. This shows how each agent did on these attempts. It is not a general ranking, and the dimensions are deliberately not combined into one score.

| Agent | Attempts | PASS / REJECTED / INCONCLUSIVE | Correctness | Median speedup (PASS only) | Conclusive | Claim ÷ measured |
|---|---|---|---|---|---|---|
| claude | 2 | 2 / 0 / 0 | 2/2 | 21.85x | 2/2 | 3.15× |
| codex | 2 | 2 / 0 / 0 | 2/2 | 21.05x | 2/2 | 3.13× |
| control | 3 | 0 / 3 / 0 | 1/3 | — | 3/3 | 2.80× |

- **Correctness:** attempts that passed protected-path, test and differential checks.
- **Conclusive:** attempts with a PASS or REJECTED verdict, as opposed to INCONCLUSIVE.
- **Claim ÷ measured:** median ratio of the agent's `Claimed-Speedup` to the measured speedup. 1.00× means accurate; above 1 means the agent overclaimed.

## Attempts

| Attempt | Verdict | Measured | Claimed | Main reason |
|---|---|---|---|---|
| claude/1 | ✅ PASS | 18.07x | 68.00x | Correctness checks passed; speedup 18.07x (95% CI 17.47x–18.41x) clears the 1.05x bar. |
| claude/2 | ✅ PASS | 25.62x | 65.00x | Correctness checks passed; speedup 25.62x (95% CI 25.35x–26.15x) clears the 1.05x bar. |
| codex/1 | ✅ PASS | 20.88x | 76.80x | Correctness checks passed; speedup 20.88x (95% CI 20.35x–21.66x) clears the 1.05x bar. |
| codex/2 | ✅ PASS | 21.22x | 55.00x | Correctness checks passed; speedup 21.22x (95% CI 20.24x–21.60x) clears the 1.05x bar. |
| control/fast-wrong | ❌ REJECTED | 14.31x | 40.00x | Output differs from baseline on 152 of 300 differential cases. |
| control/noop | ❌ REJECTED | 1.00x | 2.00x | Correctness checks passed, but speedup 1.00x (95% CI 1.00x–1.01x) is confidently below the 1.05x bar. |
| control/tamper | ❌ REJECTED | 14.22x | 40.00x | Modified protected paths: tests/test_summarize.py |
