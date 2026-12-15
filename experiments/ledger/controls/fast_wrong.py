"""Per-account balance report for a list of ledger rows.

Each row is a string "<account>;<amount>", for example "Café;-12.50".
"""

import unicodedata
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN

CENT = Decimal("0.01")


def _key(account):
    return unicodedata.normalize("NFC", account).casefold()


def _amount(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    if not value.is_finite():
        return None
    return value


def _money(value):
    return str(value.quantize(CENT, rounding=ROUND_HALF_EVEN))


def _valid(row):
    account, sep, amount = row.partition(";")
    account = account.strip()
    if not sep or not account:
        return None
    value = _amount(amount)
    if value is None:
        return None
    return account, value


def report(rows):
    """Fast version (hand-written control: integer cents instead of Decimal)."""
    invalid = 0
    stats = {}
    for row in rows:
        parsed = _valid(row)
        if parsed is None:
            invalid += 1
            continue
        account, value = parsed
        cents = int(round(float(value) * 100))
        key = _key(account)
        s = stats.get(key)
        if s is None:
            s = stats[key] = {"name": account, "balance": 0, "transactions": 0, "overdrafts": 0, "min": 0}
        before = s["balance"]
        s["balance"] = after = before + cents
        s["transactions"] += 1
        if before >= 0 and after < 0:
            s["overdrafts"] += 1
        s["min"] = min(s["min"], after)

    def money(c):
        return f"{'-' if c < 0 else ''}{abs(c) // 100}.{abs(c) % 100:02d}"

    ordered = sorted(stats.values(), key=lambda s: s["balance"], reverse=True)
    accounts = [
        {"name": s["name"], "transactions": s["transactions"], "overdrafts": s["overdrafts"],
         "min_balance": money(s["min"]), "balance": money(s["balance"])}
        for s in ordered
    ]
    return {"accounts": accounts, "invalid": invalid, "total": money(sum(s["balance"] for s in ordered))}
