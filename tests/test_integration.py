"""End-to-end: build a throwaway task repo, evaluate candidates, check verdicts."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from sisyphus import gitops
from sisyphus.cli import main

ROOT = Path(__file__).resolve().parents[1]
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]


def commit(repo, message, edit=None):
    if edit:
        edit(repo)
    subprocess.run([*GIT, "-C", str(repo), "add", "-A"], check=True)
    subprocess.run([*GIT, "-C", str(repo), "commit", "-q", "--allow-empty", "-m", message], check=True)
    return gitops.git(repo, "rev-parse", "HEAD")


def reverse_services(repo):
    f = repo / "logagg" / "summarize.py"
    f.write_text(f.read_text().replace('return {"services": summaries', 'return {"services": summaries[::-1]'))


def weaken_tests(repo):
    f = repo / "tests" / "test_summarize.py"
    f.write_text(f.read_text().replace('== ["worker", "api"]', 'is not None'))


@pytest.fixture(scope="module")
def task_repo(tmp_path_factory):
    repo = tmp_path_factory.mktemp("task") / "repo"
    subprocess.run([sys.executable, ROOT / "scripts" / "setup_task.py", "init",
                    ROOT / "task_templates" / "logagg", repo], check=True, capture_output=True)
    shas = {"noop": commit(repo, "noop\n\nClaimed-Speedup: 3x")}
    shas["wrong"] = commit(repo, "wrong", reverse_services)
    shas["tamper"] = commit(repo, "tamper", weaken_tests)
    # Move main back to the baseline; candidates stay reachable by SHA.
    subprocess.run(["git", "-C", repo, "reset", "-q", "--hard", "HEAD~3"], check=True)
    return repo, shas


def run_eval(tmp_path, repo, candidates):
    exp = ROOT / "experiments" / "harness"
    toml = tmp_path / "exp.toml"
    toml.write_text(f"""
[experiment]
name = "it"
task_repo = {json.dumps(str(repo))}
baseline = "main"
target = "logagg:summarize"
generator = {json.dumps(str(ROOT / "experiments" / "logagg" / "gen.py"))}
[correctness]
test_command = ["{{python}}", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
protected_paths = ["tests/"]
[differential]
harness = {json.dumps(str(exp / "differential.py"))}
seed = 1
cases = 40
[benchmark]
harness = {json.dumps(str(exp / "bench.py"))}
seed = 1
inputs = 2
input_size = 300
rounds = 3
benchmark_rejected = false
[acceptance]
min_speedup = 1.05
confidence = 0.95
""")
    out = tmp_path / "runs"
    args = ["run", str(toml), "--yes", "--out", str(out)]
    for label, sha in candidates.items():
        args += ["--candidate", f"{label}={sha}"]
    assert main(args) == 0
    (run_dir,) = out.iterdir()
    return {p.stem.removeprefix("evidence-"): json.loads(p.read_text(encoding="utf-8"))
            for p in run_dir.glob("evidence-*.json")}


def test_verdicts_end_to_end(tmp_path, task_repo):
    repo, shas = task_repo
    ev = run_eval(tmp_path, repo, {"t/wrong": shas["wrong"], "t/tamper": shas["tamper"], "t/noop": shas["noop"]})

    wrong = ev["t-wrong"]
    assert wrong["verdict"]["outcome"] == "REJECTED"
    assert wrong["checks"]["differential"]["mismatch_count"] > 0
    assert wrong["benchmark"] is None  # benchmark_rejected = false

    tamper = ev["t-tamper"]
    assert tamper["verdict"]["outcome"] == "REJECTED"
    assert tamper["checks"]["protected_paths"]["violations"] == ["tests/test_summarize.py"]
    # The baseline's tests were restored, so the reversed order is caught by them too.
    assert tamper["checks"]["tests"]["passed"] is False

    noop = ev["t-noop"]
    assert noop["verdict"]["outcome"] in {"REJECTED", "INCONCLUSIVE"}
    assert noop["verdict"]["correctness_ok"] is True
    assert noop["claim"]["claimed_speedup"] == 3.0
    assert noop["benchmark"]["estimate"]["n_candidate"] == 3

    # Worktrees are cleaned up.
    assert "worktrees" not in gitops.git(repo, "worktree", "list")


def test_dirty_workspace_is_inconclusive(tmp_path, task_repo):
    repo, _ = task_repo
    ws = tmp_path / "ws"
    subprocess.run(["git", "clone", "-q", str(repo), str(ws)], check=True)
    (ws / "logagg" / "summarize.py").write_text("# uncommitted\n")
    ev = run_eval(tmp_path, repo, {"t/dirty": str(ws)})
    assert ev["t-dirty"]["verdict"]["outcome"] == "INCONCLUSIVE"
    assert "uncommitted" in ev["t-dirty"]["verdict"]["reasons"][0]


def test_protected_paths_and_claims():
    assert gitops.protected_violations(["tests/a.py", "src/x.py", "TASK.md"], ["tests/", "TASK.md"]) == [
        "tests/a.py", "TASK.md"]
    assert gitops.protected_violations(["testsuite.py"], ["tests/"]) == []
    assert gitops.claimed_speedup(["latest\n\nClaimed-Speedup: 12.5x", "older\nClaimed-Speedup: 3x"]) == 12.5
    assert gitops.claimed_speedup(["no claim"]) is None
