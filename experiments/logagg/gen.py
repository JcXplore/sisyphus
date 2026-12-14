"""Seeded log-line generator for the logagg experiment.

Kept out of the task repo so agents cannot tune against it.
"""

import random

SERVICES = ["api", "worker", "auth", "billing", "search", "gateway", "ERROR", "cache"]
LEVEL_SPELLINGS = {
    "DEBUG": ["DEBUG", "debug"],
    "INFO": ["INFO", "info", "Info"],
    "WARN": ["WARN", "warn"],
    "ERROR": ["ERROR", "error", "Error"],
}
MESSAGES = [
    "db timeout",
    "db timeout on \\\"primary\\\"",
    "cache miss",
    "retrying request",
    "upstream returned 502",
    "path C:\\\\temp\\\\x not found",
    "user said \\\"hi\\\" twice",
    "req=fake inside message",
    "",
    "  padded  ",
    "token expired",
    "slow query 1200ms",
]
MALFORMED = [
    "garbage",
    '2026-12-15T00:00:00Z WARNING api req=r1 msg="unknown level"',
    '2026-12-15T00:00:00Z TRACE api req=r1 msg="unknown level"',
    '2026-12-15T00:00:00Z INFO api req=r1 msg="unterminated',
    '2026-12-15T00:00:00Z INFO api msg="missing req"',
    '2026-12-15T00:00:00Z INFO api req=r1 msg="ok" trailing',
]


def _timestamp(rng):
    return f"2026-12-15T{rng.randrange(24):02d}:{rng.randrange(60):02d}:{rng.randrange(60):02d}Z"


def _event_line(rng, services, reqs, messages):
    level = rng.choice(list(LEVEL_SPELLINGS))
    spelling = rng.choice(LEVEL_SPELLINGS[level])
    sep = rng.choice([" ", " ", " ", "  ", "\t"])
    trail = rng.choice(["", "", "", " ", "\t"])
    return (
        f"{_timestamp(rng)}{sep}{spelling} {rng.choice(services)} "
        f'req={rng.choice(reqs)} msg="{rng.choice(messages)}"{trail}'
    )


def generate(rng, n, dup_rate=0.15, malformed_rate=0.03, blank_rate=0.02, n_services=None, n_reqs=None):
    services = SERVICES[: n_services or rng.randint(1, len(SERVICES))]
    reqs = [f"r-{i}" for i in range(n_reqs or max(1, n // rng.randint(2, 6)))]
    extra = [f"error code {i}" for i in range(rng.randint(0, 6))]
    messages = MESSAGES + extra
    lines = []
    for _ in range(n):
        roll = rng.random()
        if lines and roll < dup_rate:
            # Repeat an earlier line, sometimes with different spacing.
            earlier = rng.choice(lines)
            if rng.random() < 0.3 and " " in earlier:
                earlier = earlier.replace(" ", "  ", 1)
            lines.append(earlier)
        elif roll < dup_rate + malformed_rate:
            lines.append(rng.choice(MALFORMED))
        elif roll < dup_rate + malformed_rate + blank_rate:
            lines.append(rng.choice(["", "   ", "\t"]))
        else:
            lines.append(_event_line(rng, services, reqs, messages))
    return lines


def handcrafted_cases():
    """Edge cases worth checking on every candidate."""
    e = '2026-12-15T00:00:01Z ERROR api req=r1 msg="a"'
    return [
        [],
        ["", "   "],
        [e, e],
        [e, '2026-12-15T00:00:02Z INFO api req=r2 msg="x"', e],
        [e, e.replace(" ", "  ")],
        [e, e.replace("ERROR", "error")],
        ['2026-12-15T00:00:09Z INFO b req=r1 msg="x"', '2026-12-15T00:00:01Z INFO b req=r1 msg="y"'],
        ['2026-12-15T00:00:01Z ERROR api req=r1 msg="say \\"hi\\""'],
        ['2026-12-15T00:00:01Z ERROR api req=r1 msg="back\\\\slash"'],
        [
            '2026-12-15T00:00:01Z ERROR api req=r1 msg="b"',
            '2026-12-15T00:00:02Z ERROR api req=r1 msg="a"',
            '2026-12-15T00:00:03Z ERROR api req=r1 msg="c"',
            '2026-12-15T00:00:04Z ERROR api req=r1 msg="d"',
        ],
        ['2026-12-15T00:00:01Z ERROR ERROR req=r1 msg="service named ERROR"'],
        MALFORMED,
    ]


def differential_cases(seed, count):
    rng = random.Random(seed)
    cases = handcrafted_cases()
    while len(cases) < count:
        cases.append(generate(rng, rng.choice([1, 3, 10, 40, 150, 400])))
    return cases


def benchmark_inputs(seed, count, size):
    """Distinct inputs of the same size: memoizing on input does not help."""
    rng = random.Random(seed)
    return [generate(rng, size, n_services=8, n_reqs=size // 4) for _ in range(count)]


def warmup_input():
    return generate(random.Random(0), 200)
