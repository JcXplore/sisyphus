import pytest

from sisyphus.stats import estimate_speedup
from sisyphus.verdict import INCONCLUSIVE, PASS, REJECTED, CheckResults, decide


def good_checks(**overrides):
    base = dict(tests_passed=True, differential_mismatches=0, differential_total=100)
    base.update(overrides)
    return CheckResults(**base)


def speedup(baseline, candidate):
    return estimate_speedup(baseline, candidate, resamples=2000, seed=1)


FAST = speedup([1.0, 1.01, 0.99, 1.02, 0.98] * 2, [0.10, 0.101, 0.099, 0.102, 0.098] * 2)
SAME = speedup([1.0, 1.01, 0.99, 1.02, 0.98] * 2, [1.0, 1.01, 0.99, 1.02, 0.98] * 2)
NOISY = speedup([1.0, 2.0, 0.5, 1.5, 0.7] * 2, [0.9, 1.8, 0.4, 1.6, 0.6] * 2)


def test_clear_speedup_passes():
    outcome, _, ok = decide(good_checks(speedup=FAST), 1.05)
    assert outcome == PASS and ok is True


def test_no_speedup_rejected():
    outcome, reasons, ok = decide(good_checks(speedup=SAME), 1.05)
    assert outcome == REJECTED and ok is True
    assert "below" in reasons[0]


def test_noisy_result_inconclusive():
    assert decide(good_checks(speedup=NOISY), 1.05)[0] == INCONCLUSIVE


@pytest.mark.parametrize(
    "overrides",
    [
        {"tests_passed": False},
        {"differential_mismatches": 3},
        {"protected_violations": ["tests/test_summarize.py"]},
        {"differential_errors": "harness crashed"},
    ],
)
def test_correctness_failure_never_passes_even_when_fast(overrides):
    outcome, _, ok = decide(good_checks(speedup=FAST, **overrides), 1.05)
    assert outcome == REJECTED and ok is False


def test_missing_benchmark_inconclusive():
    assert decide(good_checks(speedup=None, benchmark_problem="timeout"), 1.05)[0] == INCONCLUSIVE


def test_incomplete_correctness_inconclusive():
    assert decide(good_checks(speedup=FAST, differential_mismatches=None), 1.05)[0] == INCONCLUSIVE


def test_invalid_baseline_inconclusive():
    checks = good_checks(speedup=FAST, baseline_valid=False, baseline_problem="baseline tests fail")
    assert decide(checks, 1.05)[0] == INCONCLUSIVE


def test_speedup_estimate_direction():
    assert FAST.speedup == pytest.approx(10, rel=0.05)
    assert FAST.ci_low > 9 and FAST.ci_high < 11
    assert SAME.ci_low <= 1.0 <= SAME.ci_high
