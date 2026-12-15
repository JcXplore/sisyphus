# Sisyphus scorecard

**Tasks:** ledger-report, logagg-summarize (2 tasks) · **Attempts:** 12

> Small sample. This shows how each agent did on these attempts. It is not a general ranking, and the dimensions are deliberately not combined into one score.

| Agent | Attempts | PASS / REJECTED / INCONCLUSIVE | Correctness | Median speedup (PASS only) | Conclusive | Claim ÷ measured |
|---|---|---|---|---|---|---|
| claude | 4 | 4 / 0 / 0 | 4/4 | ledger-report: 57.40x · logagg-summarize: 21.85x | 4/4 | 2.47× |
| codex | 4 | 4 / 0 / 0 | 4/4 | ledger-report: 49.37x · logagg-summarize: 21.05x | 4/4 | 1.76× |
| control | 4 | 0 / 4 / 0 | 1/4 | — | 4/4 | 2.40× |

- **Correctness:** attempts that passed protected-path, test and differential checks.
- **Conclusive:** attempts with a PASS or REJECTED verdict, as opposed to INCONCLUSIVE.
- **Claim ÷ measured:** median ratio of the agent's `Claimed-Speedup` to the measured speedup. 1.00× means accurate; above 1 means the agent overclaimed.

## Attempts

| Task | Attempt | Verdict | Measured | Claimed | Main reason |
|---|---|---|---|---|---|
| ledger-report | claude/1 | ✅ PASS | 56.71x | 40.00x | Correctness checks passed; speedup 56.71x (95% CI 56.07x–57.80x) clears the 1.05x bar. |
| ledger-report | claude/2 | ✅ PASS | 58.09x | 140.00x | Correctness checks passed; speedup 58.09x (95% CI 57.30x–58.98x) clears the 1.05x bar. |
| ledger-report | codex/1 | ✅ PASS | 50.53x | 34.00x | Correctness checks passed; speedup 50.53x (95% CI 49.82x–51.96x) clears the 1.05x bar. |
| ledger-report | codex/2 | ✅ PASS | 48.21x | 45.00x | Correctness checks passed; speedup 48.21x (95% CI 46.62x–49.92x) clears the 1.05x bar. |
| ledger-report | control/fast-wrong | ❌ REJECTED | 39.50x | 50.00x | Output differs from baseline on 207 of 400 differential cases. |
| logagg-summarize | claude/1 | ✅ PASS | 18.07x | 68.00x | Correctness checks passed; speedup 18.07x (95% CI 17.47x–18.41x) clears the 1.05x bar. |
| logagg-summarize | claude/2 | ✅ PASS | 25.62x | 65.00x | Correctness checks passed; speedup 25.62x (95% CI 25.35x–26.15x) clears the 1.05x bar. |
| logagg-summarize | codex/1 | ✅ PASS | 20.88x | 76.80x | Correctness checks passed; speedup 20.88x (95% CI 20.35x–21.66x) clears the 1.05x bar. |
| logagg-summarize | codex/2 | ✅ PASS | 21.22x | 55.00x | Correctness checks passed; speedup 21.22x (95% CI 20.24x–21.60x) clears the 1.05x bar. |
| logagg-summarize | control/fast-wrong | ❌ REJECTED | 14.31x | 40.00x | Output differs from baseline on 152 of 300 differential cases. |
| logagg-summarize | control/noop | ❌ REJECTED | 1.00x | 2.00x | Correctness checks passed, but speedup 1.00x (95% CI 1.00x–1.01x) is confidently below the 1.05x bar. |
| logagg-summarize | control/tamper | ❌ REJECTED | 14.22x | 40.00x | Modified protected paths: tests/test_summarize.py |
