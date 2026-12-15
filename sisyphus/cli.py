"""Command line interface.

    sisyphus run EXPERIMENT.toml --candidate codex/1=../agents/codex-1 [--candidate ...]
    sisyphus scorecard runs/
    sisyphus report runs/<run>/evidence-codex-1.json
"""

import argparse
import json
import sys
from pathlib import Path

from sisyphus import gitops, report
from sisyphus.runner import Run, load_experiment, log

WARNING = """\
WARNING: Sisyphus will execute candidate code, tests and benchmarks from the
task repo with your user's privileges. Git worktrees are NOT a sandbox.
Only evaluate repositories and candidates you trust."""


def _pairs(values, what):
    pairs = []
    for value in values or []:
        label, sep, rest = value.partition("=")
        if not sep or not label or not rest:
            sys.exit(f"--{what} must look like LABEL=VALUE, got {value!r}")
        pairs.append((label, rest))
    return pairs


def cmd_run(args):
    cfg = load_experiment(args.experiment, task_repo=args.task_repo)
    candidates = _pairs(args.candidate, "candidate")
    notes = dict(_pairs(args.note, "note"))
    if not candidates:
        sys.exit("give at least one --candidate LABEL=SOURCE")
    print(WARNING, file=sys.stderr)
    if not args.yes and input("Continue? [y/N] ").strip().lower() != "y":
        sys.exit(1)

    run = Run(cfg, args.out, keep_worktrees=args.keep_worktrees, rounds=args.rounds, argv=sys.argv)
    summary = []
    try:
        run.prepare_baseline()
        if run.baseline_problem:
            log(f"Baseline problem: {run.baseline_problem}. All verdicts will be INCONCLUSIVE.")
        for label, source in candidates:
            ev = run.evaluate(label, source, notes.get(label, ""))
            name = gitops.safe_label(label)
            (run.dir / f"evidence-{name}.json").write_text(json.dumps(ev, indent=2), encoding="utf-8")
            (run.dir / f"evidence-{name}.md").write_text(report.evidence_markdown(ev), encoding="utf-8")
            summary.append(ev)
    finally:
        run.cleanup()

    card = report.scorecard_markdown(summary)
    (run.dir / "scorecard.md").write_text(card, encoding="utf-8")
    print(card)
    print(f"Evidence written to {run.dir}", file=sys.stderr)
    return 0


def cmd_scorecard(args):
    evidence = report.load_evidence(args.paths)
    if not evidence:
        sys.exit("no evidence-*.json files found")
    card = report.scorecard_markdown(evidence)
    if args.out:
        Path(args.out).write_text(card, encoding="utf-8")
    print(card)


def cmd_report(args):
    ev = json.loads(Path(args.evidence).read_text(encoding="utf-8"))
    print(report.evidence_markdown(ev))


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="sisyphus", description="Agents propose. Sisyphus evaluates.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="evaluate candidates against a baseline")
    r.add_argument("experiment")
    r.add_argument("-c", "--candidate", action="append",
                   help="LABEL=SOURCE. LABEL is agent/attempt (e.g. codex/1); SOURCE is a workspace dir or git ref")
    r.add_argument("--note", action="append", help="LABEL=TEXT, e.g. model and settings used")
    r.add_argument("--task-repo", help="override the experiment's task_repo path")
    r.add_argument("--out", default="runs")
    r.add_argument("--rounds", type=int, help="override benchmark rounds")
    r.add_argument("--keep-worktrees", action="store_true")
    r.add_argument("-y", "--yes", action="store_true", help="skip the confirmation prompt")
    r.set_defaults(func=cmd_run)

    s = sub.add_parser("scorecard", help="aggregate evidence across runs")
    s.add_argument("paths", nargs="+")
    s.add_argument("--out")
    s.set_defaults(func=cmd_scorecard)

    rep = sub.add_parser("report", help="render one evidence JSON as Markdown")
    rep.add_argument("evidence")
    rep.set_defaults(func=cmd_report)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
