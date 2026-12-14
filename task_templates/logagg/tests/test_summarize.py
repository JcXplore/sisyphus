from logagg import summarize


def line(ts, level, service, req, msg):
    return f'{ts} {level} {service} req={req} msg="{msg}"'


def test_empty_input():
    assert summarize([]) == {"services": [], "malformed": 0, "duplicates": 0}


def test_single_service_counts():
    result = summarize(
        [
            line("2026-01-01T00:00:01Z", "INFO", "api", "r1", "started"),
            line("2026-01-01T00:00:02Z", "ERROR", "api", "r2", "db timeout"),
            line("2026-01-01T00:00:03Z", "ERROR", "api", "r2", "db timeout again"),
        ]
    )
    (api,) = result["services"]
    assert api["name"] == "api"
    assert api["events"] == 3
    assert api["levels"] == {"INFO": 1, "ERROR": 2}
    assert api["requests"] == 2
    assert api["first_ts"] == "2026-01-01T00:00:01Z"
    assert api["last_ts"] == "2026-01-01T00:00:03Z"


def test_services_in_first_seen_order():
    result = summarize(
        [
            line("2026-01-01T00:00:01Z", "INFO", "worker", "r1", "a"),
            line("2026-01-01T00:00:02Z", "INFO", "api", "r2", "b"),
            line("2026-01-01T00:00:03Z", "INFO", "worker", "r3", "c"),
        ]
    )
    assert [s["name"] for s in result["services"]] == ["worker", "api"]


def test_adjacent_duplicate_counted_once():
    event = line("2026-01-01T00:00:01Z", "WARN", "api", "r1", "slow")
    result = summarize([event, event])
    assert result["duplicates"] == 1
    assert result["services"][0]["events"] == 1


def test_malformed_and_blank_lines():
    result = summarize(["", "   ", "not a log line", line("2026-01-01T00:00:01Z", "INFO", "api", "r1", "ok")])
    assert result["malformed"] == 1
    assert len(result["services"]) == 1


def test_top_errors_most_frequent_first():
    lines = [line(f"2026-01-01T00:00:{i:02d}Z", "ERROR", "api", f"r{i}", "b") for i in range(3)]
    lines.insert(0, line("2026-01-01T00:00:59Z", "ERROR", "api", "r9", "a"))
    result = summarize(lines)
    assert result["services"][0]["top_errors"] == [["b", 3], ["a", 1]]
