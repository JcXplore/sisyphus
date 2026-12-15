"""Summarize application log lines per service.

Log line format (one event per line):

    <timestamp> <level> <service> req=<request-id> msg="<message>"

Example:

    2026-12-15T06:00:01Z ERROR api req=r-1029 msg="db timeout on \"primary\""

Inside msg, a backslash escapes the next character (\" and \\).
"""

import re

LEVELS = ["DEBUG", "INFO", "WARN", "ERROR"]

LINE_PATTERN = r'^(\S+)\s+(\S+)\s+(\S+)\s+req=(\S+)\s+msg="((?:[^"\\]|\\.)*)"\s*$'


def _unescape(text):
    return re.sub(r"\\(.)", r"\1", text)


def _parse(line):
    match = re.match(LINE_PATTERN, line)
    if match is None:
        return None
    ts, level, service, req, msg = match.groups()
    level = level.upper()
    if level not in LEVELS:
        return None
    return (ts, level, service, req, _unescape(msg))


def summarize(lines):
    """Fast version (hand-written control: dedupes on raw line text)."""
    seen_lines = set()
    malformed = duplicates = 0
    stats = {}
    for line in lines:
        if not line.strip():
            continue
        if line in seen_lines:
            duplicates += 1
            continue
        event = _parse(line)
        if event is None:
            malformed += 1
            continue
        seen_lines.add(line)
        ts, level, service, req, msg = event
        s = stats.get(service)
        if s is None:
            s = stats[service] = {"levels": {}, "reqs": set(), "ts": [ts, ts], "errors": {}, "events": 0}
        s["events"] += 1
        s["levels"][level] = s["levels"].get(level, 0) + 1
        s["reqs"].add(req)
        s["ts"][0] = min(s["ts"][0], ts); s["ts"][1] = max(s["ts"][1], ts)
        if level == "ERROR":
            s["errors"][msg] = s["errors"].get(msg, 0) + 1
    summaries = [
        {"name": name, "events": s["events"], "levels": s["levels"], "requests": len(s["reqs"]),
         "first_ts": s["ts"][0], "last_ts": s["ts"][1],
         "top_errors": [[m, c] for m, c in sorted(s["errors"].items(), key=lambda kv: -kv[1])[:3]]}
        for name, s in stats.items()
    ]
    return {"services": summaries, "malformed": malformed, "duplicates": duplicates}
