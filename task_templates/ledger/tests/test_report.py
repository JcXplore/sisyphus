from ledger import report


def test_empty():
    assert report([]) == {"accounts": [], "invalid": 0, "total": "0.00"}


def test_balances_and_order():
    result = report(["alice;10.00", "bob;25.50", "alice;-2.25", "carol;5"])
    assert [a["name"] for a in result["accounts"]] == ["bob", "alice", "carol"]
    assert [a["balance"] for a in result["accounts"]] == ["25.50", "7.75", "5.00"]
    assert result["total"] == "38.25"


def test_overdrafts_and_min_balance():
    (acct,) = report(["x;5", "x;-10", "x;20", "x;-30", "x;-1"])["accounts"]
    assert acct["overdrafts"] == 2
    assert acct["min_balance"] == "-16.00"
    assert acct["transactions"] == 5


def test_names_are_case_insensitive_first_spelling_wins():
    (acct,) = report(["Alice;1", "ALICE;2", " alice ;3"])["accounts"]
    assert acct["name"] == "Alice"
    assert acct["balance"] == "6.00"


def test_invalid_rows_counted():
    result = report(["no separator", ";5", "bob;abc", "bob;1"])
    assert result["invalid"] == 3
    assert len(result["accounts"]) == 1


def test_ties_keep_first_appearance():
    result = report(["b;1", "a;1"])
    assert [a["name"] for a in result["accounts"]] == ["b", "a"]
