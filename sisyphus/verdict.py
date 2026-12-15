"""The acceptance rule. Pure functions, no I/O.

Order matters: correctness is decided before performance, and a correctness
failure can never produce PASS.
"""

from dataclasses import dataclass, field

PASS = "PASS"
REJECTED = "REJECTED"
INCONCLUSIVE = "INCONCLUSIVE"


@dataclass
class CheckResults:
    baseline_valid: bool = True
    baseline_problem: str = ""
    based_on_baseline: bool = True
    protected_violations: list = field(default_factory=list)
    tests_passed: bool | None = None  # None = not run
    tests_detail: str = ""
    differential_mismatches: int | None = None  # None = not run
    differential_total: int = 0
    differential_errors: str = ""
    speedup: object = None  # stats.SpeedupEstimate or None
    benchmark_problem: str = ""


def decide(checks: CheckResults, min_speedup: float):
    """Return (outcome, reasons, correctness_ok)."""
    if not checks.baseline_valid:
        return INCONCLUSIVE, [f"Experiment invalid: {checks.baseline_problem}"], None
    if not checks.based_on_baseline:
        return INCONCLUSIVE, ["Candidate does not descend from the baseline commit."], None

    failures = []
    if checks.protected_violations:
        failures.append("Modified protected paths: " + ", ".join(checks.protected_violations))
    if checks.tests_passed is False:
        failures.append(f"Baseline test suite failed on candidate ({checks.tests_detail}).")
    if checks.differential_mismatches:
        failures.append(
            f"Output differs from baseline on {checks.differential_mismatches} of "
            f"{checks.differential_total} differential cases."
        )
    if checks.differential_errors:
        failures.append(f"Differential check could not run: {checks.differential_errors}")
    if failures:
        return REJECTED, failures, False
    if checks.tests_passed is None or checks.differential_mismatches is None:
        return INCONCLUSIVE, ["Correctness checks did not complete."], None

    s = checks.speedup
    if s is None:
        return INCONCLUSIVE, [f"No usable benchmark result: {checks.benchmark_problem or 'not run'}."], True
    pct = int(round(s.confidence * 100))
    interval = f"{s.speedup:.2f}x ({pct}% CI {s.ci_low:.2f}x-{s.ci_high:.2f}x)"
    if s.ci_low >= min_speedup:
        return PASS, [f"Correctness checks passed; speedup {interval} clears the {min_speedup:.2f}x bar."], True
    if s.ci_high < min_speedup:
        return REJECTED, [f"Correctness checks passed, but speedup {interval} is confidently below the {min_speedup:.2f}x bar."], True
    return INCONCLUSIVE, [f"Correctness checks passed, but speedup {interval} straddles the {min_speedup:.2f}x bar; measurements too noisy to decide."], True
