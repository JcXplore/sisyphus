"""Speedup estimation with a bootstrap confidence interval."""

import random
import statistics
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class SpeedupEstimate:
    speedup: float  # median(baseline) / median(candidate); > 1 means candidate is faster
    ci_low: float
    ci_high: float
    confidence: float
    n_baseline: int
    n_candidate: int
    baseline_median_s: float
    candidate_median_s: float
    baseline_cv: float
    candidate_cv: float
    method: str = "ratio of medians, percentile bootstrap"

    def to_dict(self):
        return asdict(self)


def _cv(samples):
    mean = statistics.fmean(samples)
    return statistics.stdev(samples) / mean if len(samples) > 1 and mean > 0 else 0.0


def estimate_speedup(baseline, candidate, confidence=0.95, resamples=5000, seed=0):
    if len(baseline) < 2 or len(candidate) < 2:
        raise ValueError("need at least 2 samples per side")
    if min(baseline) <= 0 or min(candidate) <= 0:
        raise ValueError("timings must be positive")
    rng = random.Random(seed)
    ratios = []
    for _ in range(resamples):
        b = statistics.median(rng.choices(baseline, k=len(baseline)))
        c = statistics.median(rng.choices(candidate, k=len(candidate)))
        ratios.append(b / c)
    ratios.sort()
    tail = (1 - confidence) / 2
    low = ratios[int(tail * (resamples - 1))]
    high = ratios[int((1 - tail) * (resamples - 1))]
    b_med = statistics.median(baseline)
    c_med = statistics.median(candidate)
    return SpeedupEstimate(
        speedup=b_med / c_med,
        ci_low=low,
        ci_high=high,
        confidence=confidence,
        n_baseline=len(baseline),
        n_candidate=len(candidate),
        baseline_median_s=b_med,
        candidate_median_s=c_med,
        baseline_cv=_cv(baseline),
        candidate_cv=_cv(candidate),
    )
