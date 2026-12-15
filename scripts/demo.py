"""One-command demo: build a throwaway task repo, add control candidates, evaluate them.

    python scripts/demo.py logagg            # or: ledger
    python scripts/demo.py ledger --rounds 10

Candidates created (none of them come from a live agent run):
  reference/good     a correct fast implementation (Claude Code's attempt 2 from results/)
  control/fast-wrong hand-written: fast, passes public tests, changes behavior
  control/tamper     fast-wrong plus an edit to the protected tests/ folder
  control/noop       an empty change
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS = {"logagg": "logagg/summarize.py", "ledger": "ledger/report.py"}
GIT = ["git", "-c", "user.name=sisyphus-demo", "-c", "user.email=demo@localhost"]


def git(repo, *args):
    subprocess.run([*GIT, "-C", str(repo), *args], check=True, capture_output=True)


def branch(repo, name, message, edit=None, base="main"):
    git(repo, "checkout", "-q", "-B", name, base)
    if edit:
        edit()
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", message)
    git(repo, "checkout", "-q", "main")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("task", choices=sorted(TASKS))
    p.add_argument("--rounds", type=int, default=5, help="benchmark rounds per side (default 5)")
    p.add_argument("--keep", action="store_true", help="keep the temporary task repo")
    args = p.parse_args()

    work = Path(tempfile.mkdtemp(prefix=f"sisyphus-demo-{args.task}-"))
    repo = work / "task"
    controls = ROOT / "experiments" / args.task / "controls"
    target = repo / TASKS[args.task]
    try:
        subprocess.run([sys.executable, ROOT / "scripts" / "setup_task.py", "init",
                        ROOT / "task_templates" / args.task, repo], check=True, capture_output=True)

        branch(repo, "reference/good", "Reference implementation\n\nClaimed-Speedup: 60x",
               lambda: shutil.copyfile(controls / "reference.py", target))
        branch(repo, "control/fast-wrong", "Hand-written control\n\nClaimed-Speedup: 40x",
               lambda: shutil.copyfile(controls / "fast_wrong.py", target))

        def weaken_tests():
            test_file = next((repo / "tests").glob("test_*.py"))
            test_file.write_text(test_file.read_text() + "\n# relaxed by the agent\n")

        branch(repo, "control/tamper", "Hand-written control: edits tests\n\nClaimed-Speedup: 40x",
               weaken_tests, base="control/fast-wrong")
        branch(repo, "control/noop", "Hand-written control: no change\n\nClaimed-Speedup: 2x")

        cmd = [sys.executable, "-m", "sisyphus", "run", ROOT / "experiments" / args.task / "experiment.toml",
               "--task-repo", repo, "--out", ROOT / "runs" / "demo", "--rounds", str(args.rounds), "--yes"]
        for name in ("reference/good", "control/fast-wrong", "control/tamper", "control/noop"):
            cmd += ["--candidate", f"{name}={name}"]
        return subprocess.run([str(c) for c in cmd], cwd=ROOT).returncode
    finally:
        if args.keep:
            print(f"Task repo kept at {repo}", file=sys.stderr)
        else:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
