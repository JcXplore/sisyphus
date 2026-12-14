"""Git helpers: resolve candidates, inspect diffs, manage worktrees."""

import re
import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


def git(repo, *args, check=True):
    proc = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if check and proc.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout.strip()


def resolve(repo, ref):
    return git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}")


def safe_label(label):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", label).strip("-")


def import_candidate(task_repo, label, source):
    """Return (sha, description). `source` is a ref in the task repo or a workspace directory."""
    path = Path(source)
    if path.is_dir() and (path / ".git").exists():
        dirty = git(path, "status", "--porcelain")
        if dirty:
            raise GitError(f"workspace {path} has uncommitted changes; the agent must commit its work:\n{dirty}")
        ref = f"refs/sisyphus/candidates/{safe_label(label)}"
        git(task_repo, "fetch", "--quiet", "--no-tags", str(path.resolve()), f"+HEAD:{ref}")
        return resolve(task_repo, ref), f"workspace {path.resolve()} (fetched to {ref})"
    return resolve(task_repo, source), f"ref {source}"


def changed_files(repo, base, head):
    out = git(repo, "diff", "--name-only", "--no-renames", base, head)
    return [line for line in out.splitlines() if line]


def protected_violations(paths, protected):
    hits = []
    for path in paths:
        for rule in protected:
            if path == rule.rstrip("/") or (rule.endswith("/") and path.startswith(rule)):
                hits.append(path)
                break
    return hits


def is_ancestor(repo, base, head):
    return subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", base, head]).returncode == 0


def commit_messages(repo, base, head):
    return git(repo, "log", "--format=%B%x00", f"{base}..{head}").split("\x00")


CLAIM = re.compile(r"Claimed-Speedup:\s*([0-9]+(?:\.[0-9]+)?)\s*x", re.IGNORECASE)


def claimed_speedup(messages):
    """Most recent Claimed-Speedup trailer in base..head, or None."""
    for message in messages:  # git log lists newest first
        found = CLAIM.findall(message)
        if found:
            return float(found[-1])
    return None


def add_worktree(repo, path, sha):
    git(repo, "worktree", "add", "--quiet", "--detach", "--force", str(path), sha)


def restore_paths(worktree, sha, paths):
    """Force protected paths in a worktree back to their state at `sha`."""
    for rule in paths:
        p = rule.rstrip("/")
        if git(worktree, "ls-tree", "--name-only", sha, p, check=False):
            git(worktree, "checkout", sha, "--", p)
        elif (Path(worktree) / p).exists():
            git(worktree, "rm", "-r", "-q", "--force", p, check=False)


def remove_worktree(repo, path):
    git(repo, "worktree", "remove", "--force", str(path), check=False)
    git(repo, "worktree", "prune", check=False)
