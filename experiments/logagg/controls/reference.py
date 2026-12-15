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

# Same language as LINE_PATTERN with identical groups (every group has exactly
# one possible split), but the msg part is "unrolled" so the regex engine does
# not take an alternation branch per character.
_LINE_RE = re.compile(
    r'^(\S+)\s+(\S+)\s+(\S+)\s+req=(\S+)\s+msg="([^"\\]*(?:\\.[^"\\]*)*)"\s*$'
)
_UNESCAPE_RE = re.compile(r"\\(.)")
_LEVEL_SET = frozenset(LEVELS)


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
    """Return a per-service summary of the given log lines.

    - Blank lines are ignored. Unparseable lines and unknown levels count as malformed.
    - Levels are case-insensitive and reported in upper case.
    - An event that exactly repeats an earlier event (same timestamp, level,
      service, request id and message) is a duplicate and is counted only once.
    - Services appear in order of their first event.
    - first_ts / last_ts are the earliest / latest timestamps for the service.
    - top_errors lists up to 3 ERROR messages, most frequent first; ties keep
      the order in which the messages first appeared.
    """
    match = _LINE_RE.match
    unescape = _UNESCAPE_RE.sub
    valid_levels = _LEVEL_SET

    # Exact raw lines already processed -> outcome (0 blank, 1 malformed, 2 event).
    # A repeated identical line always yields the same outcome, and a repeated
    # event is by definition a duplicate.
    line_outcome = {}
    seen_events = set()
    # service -> [events, levels, requests, first_ts, last_ts, error_counts];
    # dict insertion order gives first-seen service order.
    stats = {}
    malformed = 0
    duplicates = 0

    for line in lines:
        outcome = line_outcome.get(line)
        if outcome is not None:
            if outcome == 2:
                duplicates += 1
            elif outcome == 1:
                malformed += 1
            continue

        m = match(line)
        if m is None:
            # A blank line can never match the pattern, so only check here.
            if line.strip():
                malformed += 1
                line_outcome[line] = 1
            else:
                line_outcome[line] = 0
            continue
        ts, level, service, req, msg = m.groups()
        level = level.upper()
        if level not in valid_levels:
            malformed += 1
            line_outcome[line] = 1
            continue
        line_outcome[line] = 2
        if "\\" in msg:
            msg = unescape(r"\1", msg)

        event = (ts, level, service, req, msg)
        if event in seen_events:
            duplicates += 1
            continue
        seen_events.add(event)

        st = stats.get(service)
        if st is None:
            stats[service] = [1, {level: 1}, {req}, ts, ts, {msg: 1} if level == "ERROR" else {}]
            continue
        st[0] += 1
        levels = st[1]
        levels[level] = levels.get(level, 0) + 1
        st[2].add(req)
        if ts < st[3]:
            st[3] = ts
        elif ts > st[4]:
            st[4] = ts
        if level == "ERROR":
            errors = st[5]
            errors[msg] = errors.get(msg, 0) + 1

    summaries = []
    for service, (count, levels, requests, first_ts, last_ts, errors) in stats.items():
        # Stable sort: ties keep first-appearance order (dict insertion order).
        top = sorted(errors.items(), key=_neg_count)[:3]
        summaries.append(
            {
                "name": service,
                "events": count,
                "levels": levels,
                "requests": len(requests),
                "first_ts": first_ts,
                "last_ts": last_ts,
                "top_errors": [[message, n] for message, n in top],
            }
        )

    return {"services": summaries, "malformed": malformed, "duplicates": duplicates}


def _neg_count(item):
    return -item[1]
