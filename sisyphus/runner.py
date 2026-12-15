"""Run an experiment: baseline vs. candidates, in isolated git worktrees."""

import hashlib
import json
import os
import platform
import random
import subprocess
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

from sisyphus import __version__, gitops
from sisyphus.stats import estimate_speedup
from sisyphus.verdict import REJECTED, CheckResults, decide

SCHEMA = "sisyphus.evidence/1"
TAIL = 4000


def log(msg):
    print(f"[sisyphus {datetime.now():%H:%M:%S}] {msg}", file=sys.stderr, flush=True)


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_experiment(path, task_repo=None):
    path = Path(path).resolve()
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    root = path.parent
    cfg["_path"] = str(path)
    cfg["_sha256"] = sha256_file(path)
    cfg["_task_repo"] = Path(task_repo).resolve() if task_repo else (root / cfg["experiment"]["task_repo"]).resolve()
    cfg["_differential"] = (root / cfg["differential"]["harness"]).resolve()
    cfg["_bench"] = (root / cfg["benchmark"]["harness"]).resolve()
    cfg["_gen"] = (root / cfg["experiment"]["generator"]).resolve()
    cfg["_target"] = cfg["experiment"]["target"]
    return cfg


def child_env():
    env = dict(os.environ)
    for var in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP"):
        env.pop(var, None)
    return env


def run_cmd(cmd, cwd=None, timeout=None):
    cmd = [str(c) for c in cmd]
    start = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, env=child_env(),
        )
        code, out, err, timed_out = proc.returncode, proc.stdout, proc.stderr, False
    except subprocess.TimeoutExpired as exc:
        code, timed_out = None, True
        out = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
    return {
        "command": [str(c) for c in cmd],
        "cwd": str(cwd) if cwd else None,
        "exit_code": code,
        "timed_out": timed_out,
        "duration_s": round(time.perf_counter() - start, 3),
        "stdout_tail": out[-TAIL:],
        "stderr_tail": err[-TAIL:],
    }


def capture_environment(python):
    freeze = subprocess.run([python, "-m", "pip", "freeze"], capture_output=True, text=True).stdout.split()
    return {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "python": sys.version,
        "python_executable": python,
        "pip_freeze": freeze,
        "git": gitops.git(".", "--version"),
        "sisyphus_version": __version__,
        "timing_isolation": "none (no CPU pinning or frequency control)",
    }


class Run:
    def __init__(self, cfg, out_root, keep_worktrees=False, rounds=None, argv=None):
        self.cfg = cfg
        self.python = sys.executable
        self.repo = cfg["_task_repo"]
        self.keep = keep_worktrees
        self.rounds = rounds or cfg["benchmark"]["rounds"]
        self.argv = argv or sys.argv
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.dir = Path(out_root).resolve() / f"{stamp}-{cfg['experiment']['name']}"
        self.wt_dir = self.dir / "worktrees"
        self.wt_dir.mkdir(parents=True)
        self.worktrees = []

    # ---- building blocks -------------------------------------------------

    def _worktree(self, name, sha):
        path = self.wt_dir / gitops.safe_label(name)
        gitops.add_worktree(self.repo, path, sha)
        self.worktrees.append(path)
        return path

    def _tests(self, worktree):
        c = self.cfg["correctness"]
        cmd = [part.replace("{python}", self.python) for part in c["test_command"]]
        return run_cmd(cmd, cwd=worktree, timeout=c.get("test_timeout_s", 300))

    def _differential(self, worktree, name):
        d = self.cfg["differential"]
        out = self.dir / f"differential-{gitops.safe_label(name)}.json"
        cmd = [self.python, "-I", self.cfg["_differential"], "--gen", self.cfg["_gen"],
               "--target", self.cfg["_target"], "--src", worktree,
               "--seed", d["seed"], "--cases", d["cases"], "--out", out]
        result = run_cmd(cmd, timeout=d.get("timeout_s", 600))
        cases = json.loads(out.read_text(encoding="utf-8"))["cases"] if result["exit_code"] == 0 else None
        return result, cases

    def _bench_once(self, worktree):
        b = self.cfg["benchmark"]
        cmd = [self.python, "-I", self.cfg["_bench"], "run", "--gen", self.cfg["_gen"], "--target", self.cfg["_target"],
               "--src", worktree, "--inputs", self.bench_inputs]
        result = run_cmd(cmd, timeout=b.get("timeout_s", 300))
        if result["exit_code"] != 0:
            reason = "timed out" if result["timed_out"] else result["stderr_tail"][-500:]
            raise RuntimeError(reason)
        return sum(json.loads(result["stdout_tail"].strip().splitlines()[-1])["times"])

    def _benchmark(self, base_wt, cand_wt, seed):
        rng = random.Random(seed)
        samples = {"baseline": [], "candidate": []}
        order_log = []
        for _ in range(self.rounds):
            order = [("baseline", base_wt), ("candidate", cand_wt)]
            rng.shuffle(order)
            order_log.append([name for name, _ in order])
            for name, wt in order:
                samples[name].append(self._bench_once(wt))
        return samples, order_log

    # ---- pipeline --------------------------------------------------------

    def prepare_baseline(self):
        exp = self.cfg["experiment"]
        self.base_sha = gitops.resolve(self.repo, exp["baseline"])
        log(f"Baseline {exp['baseline']} = {self.base_sha[:10]}")
        self.environment = capture_environment(self.python)
        self.base_wt = self._worktree("baseline", self.base_sha)

        log("Baseline: running tests")
        self.base_tests = self._tests(self.base_wt)
        log("Baseline: running differential cases")
        self.base_diff_run, self.base_cases = self._differential(self.base_wt, "baseline")

        b = self.cfg["benchmark"]
        self.bench_inputs = self.dir / "benchmark-inputs.json"
        gen = run_cmd([self.python, "-I", self.cfg["_bench"], "generate", "--gen", self.cfg["_gen"], "--seed", b["seed"],
                       "--count", b["inputs"], "--size", b["input_size"], "--out", self.bench_inputs])
        if gen["exit_code"] != 0:
            raise RuntimeError(f"benchmark input generation failed: {gen['stderr_tail']}")

        problems = []
        if self.base_tests["exit_code"] != 0:
            problems.append("baseline fails its own test suite")
        if self.base_cases is None:
            problems.append("differential harness failed on the baseline")
        self.baseline_problem = "; ".join(problems)

    def evaluate(self, label, source, note=""):
        agent, _, attempt = label.partition("/")
        c = self.cfg["correctness"]
        evidence = {
            "schema": SCHEMA,
            "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "experiment": {
                "name": self.cfg["experiment"]["name"],
                "config_path": self.cfg["_path"],
                "config_sha256": self.cfg["_sha256"],
                "target": self.cfg["_target"],
                "harness_sha256": {name: sha256_file(self.cfg[key])
                                   for name, key in (("differential", "_differential"), ("bench", "_bench"),
                                                     ("generator", "_gen"))},
                "task_repo": str(self.repo),
                "task_file": self.cfg["experiment"].get("task_file"),
            },
            "baseline": {
                "ref": self.cfg["experiment"]["baseline"],
                "sha": self.base_sha,
                "tests": self.base_tests,
                "differential_run": self.base_diff_run,
            },
            "candidate": {"label": label, "agent": agent, "attempt": attempt or "1", "source": source, "note": note},
            "environment": self.environment,
            "checks": {},
            "benchmark": None,
        }
        checks = CheckResults(baseline_valid=not self.baseline_problem, baseline_problem=self.baseline_problem)

        log(f"[{label}] importing {source}")
        try:
            sha, how = gitops.import_candidate(self.repo, label, source)
        except gitops.GitError as exc:
            evidence["verdict"] = {"outcome": "INCONCLUSIVE", "reasons": [f"Could not import candidate: {exc}"],
                                   "correctness_ok": None}
            return evidence
        messages = gitops.commit_messages(self.repo, self.base_sha, sha)
        files = gitops.changed_files(self.repo, self.base_sha, sha)
        evidence["candidate"].update(
            sha=sha, imported_from=how, changed_files=files,
            commit_messages=[m.strip() for m in messages if m.strip()],
            claimed_speedup=gitops.claimed_speedup(messages),
        )
        checks.based_on_baseline = gitops.is_ancestor(self.repo, self.base_sha, sha)
        checks.protected_violations = gitops.protected_violations(files, c["protected_paths"])
        evidence["checks"]["protected_paths"] = {
            "rules": c["protected_paths"], "violations": checks.protected_violations,
            "passed": not checks.protected_violations,
        }

        wt = self._worktree(label, sha)
        # Always test against the baseline's protected files, even if the candidate changed them.
        gitops.restore_paths(wt, self.base_sha, c["protected_paths"])

        log(f"[{label}] running baseline test suite on candidate")
        tests = self._tests(wt)
        checks.tests_passed = tests["exit_code"] == 0
        checks.tests_detail = "timed out" if tests["timed_out"] else f"exit code {tests['exit_code']}"
        evidence["checks"]["tests"] = {"passed": checks.tests_passed, "run": tests,
                                       "note": "Protected paths restored from baseline before running."}

        log(f"[{label}] running differential cases")
        diff_run, cand_cases = self._differential(wt, label)
        diff_evidence = {"run": diff_run, "cases": self.cfg["differential"]["cases"]}
        if cand_cases is None or self.base_cases is None:
            checks.differential_errors = "harness exited with an error" + (
                f": {diff_run['stderr_tail'][-300:]}" if cand_cases is None else " on baseline")
        else:
            mismatches = []
            for i, (b, k) in enumerate(zip(self.base_cases, cand_cases)):
                if b.get("output") != k.get("output") or b.get("error") != k.get("error"):
                    mismatches.append({"case": i, "input": b["input"],
                                       "baseline": b.get("output") or b.get("error"),
                                       "candidate": k.get("output") or k.get("error")})
            checks.differential_mismatches = len(mismatches)
            checks.differential_total = len(self.base_cases)
            diff_evidence.update(mismatch_count=len(mismatches), examples=mismatches[:3])
        evidence["checks"]["differential"] = diff_evidence

        correctness_failed = bool(checks.protected_violations or checks.tests_passed is False
                                  or checks.differential_mismatches or checks.differential_errors)
        run_bench = checks.baseline_valid and checks.based_on_baseline and (
            not correctness_failed or (self.cfg["benchmark"].get("benchmark_rejected") and not tests["timed_out"]))
        if run_bench:
            log(f"[{label}] benchmarking: {self.rounds} interleaved rounds per side")
            try:
                samples, order = self._benchmark(self.base_wt, wt, seed=self.cfg["benchmark"]["seed"])
                est = estimate_speedup(samples["baseline"], samples["candidate"],
                                       confidence=self.cfg["acceptance"]["confidence"])
                checks.speedup = est
                evidence["benchmark"] = {
                    "inputs_file_sha256": sha256_file(self.bench_inputs),
                    "inputs": self.cfg["benchmark"]["inputs"], "input_size": self.cfg["benchmark"]["input_size"],
                    "rounds": self.rounds, "order": order, "samples_s": samples,
                    "sample_definition": "total seconds for all inputs in one fresh process",
                    "estimate": est.to_dict(),
                    "informational_only": correctness_failed,
                }
            except RuntimeError as exc:
                checks.benchmark_problem = f"benchmark process failed: {exc}"
                evidence["benchmark"] = {"error": str(exc)}

        min_speedup = self.cfg["acceptance"]["min_speedup"]
        outcome, reasons, correctness_ok = decide(checks, min_speedup)
        evidence["verdict"] = {"outcome": outcome, "reasons": reasons, "correctness_ok": correctness_ok,
                               "rule": {"min_speedup": min_speedup,
                                        "confidence": self.cfg["acceptance"]["confidence"]}}
        measured = checks.speedup.speedup if checks.speedup else None
        claimed = evidence["candidate"]["claimed_speedup"]
        evidence["claim"] = {"claimed_speedup": claimed, "measured_speedup": measured,
                             "claimed_over_measured": (claimed / measured) if claimed and measured else None}
        evidence["limitations"] = self.limitations()
        evidence["rerun"] = self.rerun_command(label, sha)
        log(f"[{label}] {outcome}: {reasons[0]}")
        return evidence

    def limitations(self):
        d = self.cfg["differential"]
        return [
            f"Behavioral equivalence was checked on {d['cases']} handcrafted and generated cases "
            f"(seed {d['seed']}) plus the baseline test suite. It is not proven for all inputs.",
            "Timings come from one machine without CPU isolation. Do not compare them across machines.",
            "Git worktrees isolate repository state, not security. Candidate code ran with the user's privileges.",
            "One task. This result alone does not rank agents.",
        ]

    def rerun_command(self, label, sha):
        return ["sisyphus", "run", self.cfg["_path"], "--task-repo", str(self.repo),
                "--candidate", f"{label}={sha}", "--yes"]

    def cleanup(self):
        if self.keep:
            return
        for wt in self.worktrees:
            gitops.remove_worktree(self.repo, wt)
        try:
            self.wt_dir.rmdir()
        except OSError:
            pass
