"""Differential harness: run one checkout's summarize() on every case.

Invoked by Sisyphus as:
    python -I differential.py --src <checkout> --seed <n> --cases <n> --out <file>

Sisyphus compares the baseline's output file with the candidate's.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--cases", type=int, required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()

    # Candidate code goes after the stdlib so it cannot shadow standard modules.
    sys.path.append(args.src)
    from logagg import summarize

    results = []
    for case in gen.differential_cases(args.seed, args.cases):
        try:
            output = json.dumps(summarize(list(case)), sort_keys=True)
            entry = {"output": output}
        except Exception as exc:  # noqa: BLE001 - a crash is a result to compare
            entry = {"error": f"{type(exc).__name__}: {exc}"}
        entry["input"] = case if len(case) <= 12 else case[:12] + [f"... ({len(case)} lines total)"]
        results.append(entry)
    Path(args.out).write_text(json.dumps({"cases": results}), encoding="utf-8")


if __name__ == "__main__":
    main()
