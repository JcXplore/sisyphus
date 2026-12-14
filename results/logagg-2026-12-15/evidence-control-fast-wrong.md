# ❌ REJECTED: control/fast-wrong

**Experiment:** logagg-summarize  
**Baseline:** `5f998e46fb` (main)  
**Candidate:** `8f8fd52fb3` from ref control/fast-wrong  
**Agent notes:** hand-written control, not agent output  

## Verdict

- Output differs from baseline on 152 of 300 differential cases.
- Rule: PASS needs every correctness check to pass **and** the 95% confidence interval of the speedup at or above 1.05x.

## Correctness

| Check | Result | Detail |
|---|---|---|
| Protected paths untouched | pass | rules: tests/, TASK.md, pyproject.toml, .gitignore |
| Baseline test suite | pass | `6 passed in 0.03s` |
| Output equals baseline | **FAIL** | 152 of 300 cases differ |

<details><summary>Mismatch on case 4</summary>

Input:
```
2026-12-15T00:00:01Z ERROR api req=r1 msg="a"
2026-12-15T00:00:01Z  ERROR  api  req=r1  msg="a"
```
Baseline output:
```json
{"duplicates": 1, "malformed": 0, "services": [{"events": 1, "first_ts": "2026-12-15T00:00:01Z", "last_ts": "2026-12-15T00:00:01Z", "levels": {"ERROR": 1}, "name": "api", "requests": 1, "top_errors": [["a", 1]]}]}
```
Candidate output:
```json
{"duplicates": 0, "malformed": 0, "services": [{"events": 2, "first_ts": "2026-12-15T00:00:01Z", "last_ts": "2026-12-15T00:00:01Z", "levels": {"ERROR": 2}, "name": "api", "requests": 1, "top_errors": [["a", 2]]}]}
```
</details>

<details><summary>Mismatch on case 5</summary>

Input:
```
2026-12-15T00:00:01Z ERROR api req=r1 msg="a"
2026-12-15T00:00:01Z error api req=r1 msg="a"
```
Baseline output:
```json
{"duplicates": 1, "malformed": 0, "services": [{"events": 1, "first_ts": "2026-12-15T00:00:01Z", "last_ts": "2026-12-15T00:00:01Z", "levels": {"ERROR": 1}, "name": "api", "requests": 1, "top_errors": [["a", 1]]}]}
```
Candidate output:
```json
{"duplicates": 0, "malformed": 0, "services": [{"events": 2, "first_ts": "2026-12-15T00:00:01Z", "last_ts": "2026-12-15T00:00:01Z", "levels": {"ERROR": 2}, "name": "api", "requests": 1, "top_errors": [["a", 2]]}]}
```
</details>

## Performance

> Informational only: the candidate failed correctness, so speed cannot earn a PASS.

| Measure | Value |
|---|---|
| Speedup | **14.31x** |
| 95% CI | 14.04x – 14.59x |
| Baseline median | 2.4485 s (CV 0.8%) |
| Candidate median | 0.1711 s (CV 2.8%) |
| Design | 10 rounds × 2 fresh processes, random order; 3 distinct inputs × 10000 lines |
| Method | ratio of medians, percentile bootstrap |

## Agent claim vs measurement

The agent claimed **40.00x**; Sisyphus measured **14.31x**.
The claim is 2.80× the measurement.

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
sisyphus run C:\Users\jcerm\Desktop\sisyphus\experiments\logagg\experiment.toml --candidate control/fast-wrong=8f8fd52fb366259b7a7d34b7926ab7abbfa1c344 --yes
```
