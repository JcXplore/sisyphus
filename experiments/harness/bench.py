"""Generic benchmark harness.

    python -I bench.py generate --gen gen.py --seed <n> --count <k> --size <n> --out inputs.json
    python -I bench.py run --gen gen.py --target pkg:func --src <checkout> --inputs inputs.json

The generator module must define benchmark_inputs(seed, count, size) and
warmup_input(). `run` prints {"times": [...]}, one wall-clock time per input.
Inputs are distinct, so caching results across calls does not help. Never
profile during this script.
"""

import argparse
import json
import sys
import time
from pathlib import Path

# Run with -I, so this directory is not on sys.path by default.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from differential import load_generator, load_target  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--gen", required=True)
    g.add_argument("--seed", type=int, required=True)
    g.add_argument("--count", type=int, required=True)
    g.add_argument("--size", type=int, required=True)
    g.add_argument("--out", required=True)
    r = sub.add_parser("run")
    r.add_argument("--gen", required=True)
    r.add_argument("--target", required=True)
    r.add_argument("--src", required=True)
    r.add_argument("--inputs", required=True)
    args = p.parse_args()

    gen = load_generator(args.gen)
    if args.cmd == "generate":
        Path(args.out).write_text(json.dumps(gen.benchmark_inputs(args.seed, args.count, args.size)), encoding="utf-8")
        return
    inputs = json.loads(Path(args.inputs).read_text(encoding="utf-8"))
    fn = load_target(args.src, args.target)
    fn(gen.warmup_input())
    times = []
    for item in inputs:
        start = time.perf_counter()
        fn(item)
        times.append(time.perf_counter() - start)
    print(json.dumps({"times": times}))


if __name__ == "__main__":
    main()
