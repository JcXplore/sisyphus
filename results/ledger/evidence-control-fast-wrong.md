# ❌ REJECTED: control/fast-wrong

**Experiment:** ledger-report  
**Baseline:** `83c8493717` (main)  
**Candidate:** `35188396b8` from ref control/fast-wrong  
**Agent notes:** hand-written control, not agent output  

## Verdict

- Output differs from baseline on 207 of 400 differential cases.
- Rule: PASS needs every correctness check to pass **and** the 95% confidence interval of the speedup at or above 1.05x.

## Correctness

| Check | Result | Detail |
|---|---|---|
| Protected paths untouched | pass | rules: tests/, TASK.md, pyproject.toml, .gitignore |
| Baseline test suite | pass | `6 passed in 0.03s` |
| Output equals baseline | **FAIL** | 207 of 400 cases differ |

<details><summary>Mismatch on case 1</summary>

Input:
```
a;-0.001
```
Baseline output:
```json
{"accounts": [{"balance": "-0.00", "min_balance": "-0.00", "name": "a", "overdrafts": 1, "transactions": 1}], "invalid": 0, "total": "-0.00"}
```
Candidate output:
```json
{"accounts": [{"balance": "0.00", "min_balance": "0.00", "name": "a", "overdrafts": 0, "transactions": 1}], "invalid": 0, "total": "0.00"}
```
</details>

<details><summary>Mismatch on case 2</summary>

Input:
```
a;0.005
b;0.015
c;0.025
d;-0.005
```
Baseline output:
```json
{"accounts": [{"balance": "0.02", "min_balance": "0.00", "name": "c", "overdrafts": 0, "transactions": 1}, {"balance": "0.02", "min_balance": "0.00", "name": "b", "overdrafts": 0, "transactions": 1}, {"balance": "0.00", "min_balance": "0.00", "name": "a", "overdrafts": 0, "transactions": 1}, {"balance": "-0.00", "min_balance": "-0.00", "name": "d", "overdrafts": 1, "transactions": 1}], "invalid": 0, "total": "0.04"}
```
Candidate output:
```json
{"accounts": [{"balance": "0.02", "min_balance": "0.00", "name": "b", "overdrafts": 0, "transactions": 1}, {"balance": "0.02", "min_balance": "0.00", "name": "c", "overdrafts": 0, "transactions": 1}, {"balance": "0.00", "min_balance": "0.00", "name": "a", "overdrafts": 0, "transactions": 1}, {"balance": "0.00", "min_balance": "0.00", "name": "d", "overdrafts": 0, "transactions": 1}], "invalid": 0, "total": "0.04"}
```
</details>

## Performance

> Informational only: the candidate failed correctness, so speed cannot earn a PASS.

| Measure | Value |
|---|---|
| Speedup | **39.50x** |
| 95% CI | 39.06x – 40.44x |
| Baseline median | 3.1237 s (CV 0.7%) |
| Candidate median | 0.0791 s (CV 2.5%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **50.00x**; Sisyphus measured **39.50x**.
The claim is 1.27× the measurement.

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
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\ledger\experiment.toml --candidate control/fast-wrong=35188396b8f41350eea542ee7a45c8641f3df52c --yes
```
