"""Benchmark harness for the logagg experiment.

    python -I bench.py generate --seed <n> --count <k> --size <lines> --out inputs.json
    python -I bench.py run --src <checkout> --inputs inputs.json

`run` prints {"times": [...]} with one wall-clock time per input. Each input
is distinct, so caching results across calls does not help. Never profile
during this script.
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen  # noqa: E402


def generate(args):
    inputs = gen.benchmark_inputs(args.seed, args.count, args.size)
    Path(args.out).write_text(json.dumps(inputs), encoding="utf-8")


def run(args):
    inputs = json.loads(Path(args.inputs).read_text(encoding="utf-8"))
    sys.path.append(args.src)
    from logagg import summarize

    summarize(gen.generate(__import__("random").Random(0), 200))  # warm-up on unrelated input
    times = []
    for lines in inputs:
        start = time.perf_counter()
        summarize(lines)
        times.append(time.perf_counter() - start)
    print(json.dumps({"times": times}))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--seed", type=int, required=True)
    g.add_argument("--count", type=int, required=True)
    g.add_argument("--size", type=int, required=True)
    g.add_argument("--out", required=True)
    r = sub.add_parser("run")
    r.add_argument("--src", required=True)
    r.add_argument("--inputs", required=True)
    args = p.parse_args()
    generate(args) if args.cmd == "generate" else run(args)


if __name__ == "__main__":
    main()
