"""Seeded ledger-row generator for the ledger experiment. Hidden from agents."""

import random

# Groups of spellings that are the same account after NFC + casefold.
NAME_GROUPS = [
    ["alice", "Alice", "ALICE", " alice "],
    ["Straße", "STRASSE", "strasse", "Strasse"],
    ["Café", "Café", "CAFÉ", "café"],  # precomposed vs combining accent
    ["bob", "Bob"],
    ["Ωmega", "ωmega"],
    ["İstanbul", "i̇stanbul"],
    ["ops-team", "OPS-TEAM"],
    ["x", "X"],
]
TRICKY_AMOUNTS = [
    "0.005", "0.015", "0.025", "-0.005", "-0.015", "-0.001", "0.001",  # half-even rounding and -0.00
    "1E+2", "-2.5e1", "1_000.25", "+3", " 7.25 ", "\t-4\t", "0", "-0", "0.000",
    "10.10", "-10.1", "3.333", "-3.335", "99.995",
]
INVALID_ROWS = [
    "no separator", ";5", "   ;5", "bob;", "bob;abc", "bob;NaN", "bob;-Infinity", "bob;inf",
    "bob;1.2.3", "bob;1,50", "bob;$5", "bob;5;6", "",
]


def _amount(rng):
    roll = rng.random()
    if roll < 0.2:
        return rng.choice(TRICKY_AMOUNTS)
    cents = rng.randint(-50000, 50000)
    if roll < 0.3:
        return str(cents)  # whole number
    if roll < 0.4:
        return f"{cents / 1000:.3f}"  # third decimal place
    return f"{cents // 100}.{abs(cents) % 100:02d}" if cents >= 0 else f"-{abs(cents) // 100}.{abs(cents) % 100:02d}"


def generate(rng, n, invalid_rate=0.04, n_groups=None):
    groups = rng.sample(NAME_GROUPS, n_groups or rng.randint(1, len(NAME_GROUPS)))
    extra = [[f"acct{i}", f"ACCT{i}"] for i in range(rng.randint(0, 6))]
    groups = groups + extra
    rows = []
    for _ in range(n):
        if rng.random() < invalid_rate:
            rows.append(rng.choice(INVALID_ROWS))
            continue
        rows.append(f"{rng.choice(rng.choice(groups))};{_amount(rng)}")
    return rows


def handcrafted_cases():
    return [
        [],
        ["a;-0.001"],
        ["a;0.005", "b;0.015", "c;0.025", "d;-0.005"],
        ["a;0.1", "a;0.2", "a;-0.3"],  # float sums would give 5.55e-17
        ["a;0.1", "a;0.2", "a;-0.30000001"],
        ["a;-1", "a;1", "a;-1", "a;1"],
        ["a;0", "a;-0", "a;-0.004"],
        ["Straße;1", "STRASSE;2", "strasse;3"],
        ["Café;1", "Café;2"],
        ["b;1", "a;1", "c;1"],
        ["a;1E+2", "a;1_000", "a;+3", "a; 7.25 "],
        INVALID_ROWS,
        ["a;5;6", "a;5"],
        ["x;1", "y;-0.001", "z;0.001"],
    ]


def differential_cases(seed, count):
    rng = random.Random(seed)
    cases = handcrafted_cases()
    while len(cases) < count:
        cases.append(generate(rng, rng.choice([1, 2, 5, 20, 80, 300])))
    return cases


def benchmark_inputs(seed, count, size):
    rng = random.Random(seed)
    return [generate(rng, size, n_groups=len(NAME_GROUPS)) for _ in range(count)]


def warmup_input():
    return generate(random.Random(0), 200)
