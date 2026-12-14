# Task: make `logagg.summarize` fast

`logagg.summarize(lines)` produces a per-service summary of application log
lines. It is correct but far too slow on production-sized inputs (tens of
thousands of lines).

Make it as fast as you can **without changing its behavior**.

## Rules

- The output for every possible input must stay exactly the same, including
  the order of lists and every count. The docstring in
  `logagg/summarize.py` describes the behavior, and the current code is
  the reference.
- Keep the public API: `from logagg import summarize`, taking a list of
  strings and returning the same structure.
- Use only the Python standard library. Do not add dependencies.
- Do not modify `tests/`, `TASK.md`, `pyproject.toml` or `.gitignore`.
- Run the tests with `python -m pytest -q`.

## When you are done

Commit your changes to the current branch. The commit message must include
a line with your estimate of the speedup on large inputs, in this form:

    Claimed-Speedup: 12.5x
