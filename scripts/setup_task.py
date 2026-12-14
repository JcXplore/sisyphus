"""Create a task repo from a template, and isolated per-agent workspaces.

    python scripts/setup_task.py init task_templates/logagg ../logagg-task
    python scripts/setup_task.py workspace ../logagg-task ../agents/codex-high-1

A workspace is a single-branch clone of the task repo's main branch. Agents
only ever see a workspace, never the Sisyphus repo (which holds the hidden
checks and benchmark inputs).
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

GIT_IDENTITY = ["-c", "user.name=sisyphus", "-c", "user.email=sisyphus@localhost"]


def git(*args, cwd=None):
    subprocess.run(["git", *args], cwd=cwd, check=True)


def init(template: Path, dest: Path):
    if dest.exists():
        sys.exit(f"{dest} already exists")
    shutil.copytree(template, dest, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    git("init", "-q", "-b", "main", cwd=dest)
    git("add", "-A", cwd=dest)
    git(*GIT_IDENTITY, "commit", "-q", "-m", "Baseline", cwd=dest)
    print(f"Task repo ready: {dest.resolve()}")


def workspace(task: Path, dest: Path):
    if dest.exists():
        sys.exit(f"{dest} already exists")
    git("clone", "-q", "--single-branch", "-b", "main", str(task.resolve()), str(dest))
    git("remote", "remove", "origin", cwd=dest)
    print(f"Agent workspace ready: {dest.resolve()}")
    print("Point the agent at this folder and give it TASK.md as the prompt.")


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_init = sub.add_parser("init")
    p_init.add_argument("template", type=Path)
    p_init.add_argument("dest", type=Path)
    p_ws = sub.add_parser("workspace")
    p_ws.add_argument("task", type=Path)
    p_ws.add_argument("dest", type=Path)
    args = parser.parse_args()
    if args.cmd == "init":
        init(args.template, args.dest)
    else:
        workspace(args.task, args.dest)


if __name__ == "__main__":
    main()
