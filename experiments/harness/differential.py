"""Generic differential harness: run one checkout's target function on every case.

    python -I differential.py --gen <experiment>/gen.py --target pkg:func \
        --src <checkout> --seed <n> --cases <n> --out <file>

The generator module must define differential_cases(seed, count) -> list of inputs.
Sisyphus compares the baseline's output file with the candidate's.
"""

import argparse
import importlib
import importlib.util
import json
import sys
from pathlib import Path


def load_generator(path):
    spec = importlib.util.spec_from_file_location("sisyphus_gen", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_target(src, target):
    # Candidate code goes after the stdlib so it cannot shadow standard modules.
    sys.path.append(src)
    module_name, _, func = target.partition(":")
    return getattr(importlib.import_module(module_name), func)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--gen", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--src", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--cases", type=int, required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()

    cases = load_generator(args.gen).differential_cases(args.seed, args.cases)
    fn = load_target(args.src, args.target)
    results = []
    for case in cases:
        try:
            entry = {"output": json.dumps(fn(list(case)), sort_keys=True)}
        except Exception as exc:  # noqa: BLE001 - a crash is a result to compare
            entry = {"error": f"{type(exc).__name__}: {exc}"}
        entry["input"] = case if len(case) <= 12 else case[:12] + [f"... ({len(case)} items total)"]
        results.append(entry)
    Path(args.out).write_text(json.dumps({"cases": results}), encoding="utf-8")


if __name__ == "__main__":
    main()
