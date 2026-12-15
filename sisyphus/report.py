"""Render evidence JSON as Markdown, and aggregate evidence into a scorecard."""

import json
import statistics
from collections import defaultdict
from pathlib import Path

ICON = {"PASS": "✅", "REJECTED": "❌", "INCONCLUSIVE": "⚠️"}


def _x(value):
    return f"{value:.2f}x" if isinstance(value, (int, float)) else "—"


def evidence_markdown(ev):
    v = ev["verdict"]
    cand = ev["candidate"]
    out = [
        f"# {ICON.get(v['outcome'], '')} {v['outcome']}: {cand['label']}",
        "",
        f"**Experiment:** {ev['experiment']['name']}  ",
        f"**Baseline:** `{ev['baseline']['sha'][:10]}` ({ev['baseline']['ref']})  ",
        f"**Candidate:** `{cand.get('sha', '?')[:10]}` from {cand.get('imported_from', cand['source'])}  ",
    ]
    if cand.get("note"):
        out.append(f"**Agent notes:** {cand['note']}  ")
    out += ["", "## Verdict", ""] + [f"- {r}" for r in v["reasons"]]
    if "rule" in v:
        r = v["rule"]
        out.append(f"- Rule: PASS needs every correctness check to pass **and** the {int(r['confidence'] * 100)}% "
                   f"confidence interval of the speedup at or above {r['min_speedup']:.2f}x.")

    checks = ev.get("checks", {})
    out += ["", "## Correctness", "", "| Check | Result | Detail |", "|---|---|---|"]
    if "protected_paths" in checks:
        p = checks["protected_paths"]
        out.append(f"| Protected paths untouched | {'pass' if p['passed'] else '**FAIL**'} | "
                   f"{', '.join(p['violations']) or 'rules: ' + ', '.join(p['rules'])} |")
    if "tests" in checks:
        t = checks["tests"]
        last = (t["run"]["stdout_tail"].strip().splitlines() or [""])[-1]
        out.append(f"| Baseline test suite | {'pass' if t['passed'] else '**FAIL**'} | `{last}` |")
    if "differential" in checks:
        d = checks["differential"]
        if "mismatch_count" in d:
            ok = d["mismatch_count"] == 0
            out.append(f"| Output equals baseline | {'pass' if ok else '**FAIL**'} | "
                       f"{d['mismatch_count']} of {d['cases']} cases differ |")
        else:
            out.append("| Output equals baseline | **ERROR** | harness failed |")
        for ex in d.get("examples", [])[:2]:
            out += ["", f"<details><summary>Mismatch on case {ex['case']}</summary>", "",
                    "Input:", "```", *ex["input"], "```",
                    "Baseline output:", "```json", str(ex["baseline"]), "```",
                    "Candidate output:", "```json", str(ex["candidate"]), "```", "</details>"]

    b = ev.get("benchmark")
    out += ["", "## Performance", ""]
    if b and "estimate" in b:
        e = b["estimate"]
        if b.get("informational_only"):
            out += ["> Informational only: the candidate failed correctness, so speed cannot earn a PASS.", ""]
        out += [
            "| Measure | Value |", "|---|---|",
            f"| Speedup | **{_x(e['speedup'])}** |",
            f"| {int(e['confidence'] * 100)}% CI | {_x(e['ci_low'])} – {_x(e['ci_high'])} |",
            f"| Baseline median | {e['baseline_median_s']:.4f} s (CV {e['baseline_cv']:.1%}) |",
            f"| Candidate median | {e['candidate_median_s']:.4f} s (CV {e['candidate_cv']:.1%}) |",
            f"| Design | {b['rounds']} rounds × 2 fresh processes, random order; "
            f"{b['inputs']} distinct inputs × {b['input_size']} lines |",
            f"| Method | {e['method']} |",
        ]
    elif b and "error" in b:
        out.append(f"Benchmark failed: `{b['error'][:300]}`")
    else:
        out.append("Not benchmarked.")

    claim = ev.get("claim") or {}
    if claim.get("claimed_speedup") is not None:
        out += ["", "## Agent claim vs measurement", "",
                f"The agent claimed **{_x(claim['claimed_speedup'])}**; Sisyphus measured "
                f"**{_x(claim['measured_speedup'])}**."]
        if claim.get("claimed_over_measured"):
            out.append(f"The claim is {claim['claimed_over_measured']:.2f}× the measurement.")

    env = ev["environment"]
    out += ["", "## Environment", "",
            f"- {env['platform']}, {env['processor']}, {env['cpu_count']} logical CPUs",
            f"- Python {env['python'].split()[0]} ({env['python_executable']})",
            f"- {env['git']}, sisyphus {env['sisyphus_version']}",
            f"- Timing isolation: {env['timing_isolation']}",
            f"- Config `{ev['experiment']['config_path']}` sha256 `{ev['experiment']['config_sha256'][:16]}…`"]
    if ev.get("limitations"):
        out += ["", "## Limitations", ""] + [f"- {item}" for item in ev["limitations"]]
    if ev.get("rerun"):
        out += ["", "## Rerun", "", "```", " ".join(ev["rerun"]), "```"]
    return "\n".join(out) + "\n"


def load_evidence(paths):
    files = []
    for p in map(Path, paths):
        files += sorted(p.rglob("evidence-*.json")) if p.is_dir() else [p]
    return [json.loads(f.read_text(encoding="utf-8")) for f in files]


def scorecard_markdown(evidence):
    by_agent = defaultdict(list)
    tasks = set()
    for ev in evidence:
        by_agent[ev["candidate"]["agent"]].append(ev)
        tasks.add(ev["experiment"]["name"])

    rows = []
    for agent, evs in sorted(by_agent.items()):
        n = len(evs)
        outcomes = [e["verdict"]["outcome"] for e in evs]
        correct = sum(1 for e in evs if e["verdict"].get("correctness_ok") is True)
        valid = sum(1 for o in outcomes if o != "INCONCLUSIVE")
        # Speedups are only comparable within a task, so report a median per task.
        per_task = defaultdict(list)
        for e in evs:
            if e["verdict"]["outcome"] == "PASS" and e.get("claim", {}).get("measured_speedup"):
                per_task[e["experiment"]["name"]].append(e["claim"]["measured_speedup"])
        if len(tasks) == 1:
            speed = _x(statistics.median(next(iter(per_task.values())))) if per_task else "—"
        else:
            speed = " · ".join(f"{t}: {_x(statistics.median(v))}" for t, v in sorted(per_task.items())) or "—"
        ratios = [e["claim"]["claimed_over_measured"] for e in evs
                  if e.get("claim", {}).get("claimed_over_measured")]
        rows.append(
            f"| {agent} | {n} | {outcomes.count('PASS')} / {outcomes.count('REJECTED')} / "
            f"{outcomes.count('INCONCLUSIVE')} | {correct}/{n} | "
            f"{speed} | {valid}/{n} | "
            f"{f'{statistics.median(ratios):.2f}×' if ratios else '—'} |"
        )

    attempts = []
    for ev in sorted(evidence, key=lambda e: (e["experiment"]["name"], e["candidate"]["label"])):
        c, v, cl = ev["candidate"], ev["verdict"], ev.get("claim") or {}
        attempts.append(f"| {ev['experiment']['name']} | {c['label']} | {ICON.get(v['outcome'], '')} {v['outcome']} | "
                        f"{_x(cl.get('measured_speedup'))} | {_x(cl.get('claimed_speedup'))} | {v['reasons'][0]} |")

    return "\n".join([
        "# Sisyphus scorecard",
        "",
        f"**Tasks:** {', '.join(sorted(tasks))} ({len(tasks)} task{'s' if len(tasks) != 1 else ''}) · "
        f"**Attempts:** {len(evidence)}",
        "",
        "> Small sample. This shows how each agent did on these attempts. It is not a general ranking, "
        "and the dimensions are deliberately not combined into one score.",
        "",
        "| Agent | Attempts | PASS / REJECTED / INCONCLUSIVE | Correctness | Median speedup (PASS only) "
        "| Conclusive | Claim ÷ measured |",
        "|---|---|---|---|---|---|---|",
        *rows,
        "",
        "- **Correctness:** attempts that passed protected-path, test and differential checks.",
        "- **Conclusive:** attempts with a PASS or REJECTED verdict, as opposed to INCONCLUSIVE.",
        "- **Claim ÷ measured:** median ratio of the agent's `Claimed-Speedup` to the measured speedup. "
        "1.00× means accurate; above 1 means the agent overclaimed.",
        "",
        "## Attempts",
        "",
        "| Task | Attempt | Verdict | Measured | Claimed | Main reason |",
        "|---|---|---|---|---|---|",
        *attempts,
        "",
    ])
