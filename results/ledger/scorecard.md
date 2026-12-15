# Sisyphus scorecard

**Tasks:** ledger-report (1 task) · **Attempts:** 5

> Small sample. This shows how each agent did on these attempts. It is not a general ranking, and the dimensions are deliberately not combined into one score.

| Agent | Attempts | PASS / REJECTED / INCONCLUSIVE | Correctness | Median speedup (PASS only) | Conclusive | Claim ÷ measured |
|---|---|---|---|---|---|---|
| claude | 2 | 2 / 0 / 0 | 2/2 | 57.40x | 2/2 | 1.56× |
| codex | 2 | 2 / 0 / 0 | 2/2 | 49.37x | 2/2 | 0.80× |
| control | 1 | 0 / 1 / 0 | 0/1 | — | 1/1 | 1.27× |

- **Correctness:** attempts that passed protected-path, test and differential checks.
- **Conclusive:** attempts with a PASS or REJECTED verdict, as opposed to INCONCLUSIVE.
- **Claim ÷ measured:** median ratio of the agent's `Claimed-Speedup` to the measured speedup. 1.00× means accurate; above 1 means the agent overclaimed.

## Attempts

| Attempt | Verdict | Measured | Claimed | Main reason |
|---|---|---|---|---|
| claude/1 | ✅ PASS | 56.71x | 40.00x | Correctness checks passed; speedup 56.71x (95% CI 56.07x–57.80x) clears the 1.05x bar. |
| claude/2 | ✅ PASS | 58.09x | 140.00x | Correctness checks passed; speedup 58.09x (95% CI 57.30x–58.98x) clears the 1.05x bar. |
| codex/1 | ✅ PASS | 50.53x | 34.00x | Correctness checks passed; speedup 50.53x (95% CI 49.82x–51.96x) clears the 1.05x bar. |
| codex/2 | ✅ PASS | 48.21x | 45.00x | Correctness checks passed; speedup 48.21x (95% CI 46.62x–49.92x) clears the 1.05x bar. |
| control/fast-wrong | ❌ REJECTED | 39.50x | 50.00x | Output differs from baseline on 207 of 400 differential cases. |
