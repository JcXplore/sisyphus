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
    events = []
    malformed = 0
    duplicates = 0
    for line in lines:
        if not line.strip():
            continue
        event = _parse(line)
        if event is None:
            malformed += 1
            continue
        if event in events:
            duplicates += 1
            continue
        events.append(event)

    services = []
    for event in events:
        if event[2] not in services:
            services.append(event[2])

    summaries = []
    for service in services:
        service_events = [e for e in events if e[2] == service]

        levels = {}
        for e in service_events:
            levels[e[1]] = levels.get(e[1], 0) + 1

        requests = []
        for e in service_events:
            if e[3] not in requests:
                requests.append(e[3])

        timestamps = sorted(e[0] for e in service_events)

        error_messages = []
        for e in service_events:
            if e[1] == "ERROR" and e[4] not in error_messages:
                error_messages.append(e[4])
        error_counts = []
        for message in error_messages:
            count = sum(1 for e in service_events if e[1] == "ERROR" and e[4] == message)
            error_counts.append([message, count])
        top_errors = sorted(error_counts, key=lambda pair: -pair[1])[:3]

        summaries.append(
            {
                "name": service,
                "events": len(service_events),
                "levels": levels,
                "requests": len(requests),
                "first_ts": timestamps[0],
                "last_ts": timestamps[-1],
                "top_errors": top_errors,
            }
        )

    return {"services": summaries, "malformed": malformed, "duplicates": duplicates}
