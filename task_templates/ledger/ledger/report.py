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
    """Summarize ledger rows per account.

    - A row is "<account>;<amount>", split at the first ";". Rows without ";",
      with an empty account, or whose amount is not a finite decimal number
      (as parsed by decimal.Decimal) are invalid and only counted.
    - Accounts are the same when their stripped names match after Unicode NFC
      normalization and case folding. An account is displayed with the
      stripped name of its first valid row.
    - All arithmetic is exact (decimal). Amounts are only rounded for output,
      to cents, with banker's rounding (ROUND_HALF_EVEN).
    - overdrafts counts how often an account's running balance went from
      >= 0 to < 0. min_balance is the lowest running balance (0 if it never
      went below 0, since every account starts at 0).
    - Accounts are ordered by final balance, highest first; ties keep the order
      in which accounts first appeared.
    """
    valid = []
    invalid = 0
    for row in rows:
        parsed = _valid(row)
        if parsed is None:
            invalid += 1
        else:
            valid.append(parsed)

    keys = []
    for account, _ in valid:
        if _key(account) not in keys:
            keys.append(_key(account))

    accounts = []
    for key in keys:
        name = next(account for account, _ in valid if _key(account) == key)
        history = [value for account, value in valid if _key(account) == key]

        overdrafts = 0
        min_balance = Decimal(0)
        for i in range(len(history)):
            before = sum(history[:i], Decimal(0))
            after = sum(history[: i + 1], Decimal(0))
            if before >= 0 and after < 0:
                overdrafts += 1
            if after < min_balance:
                min_balance = after

        balance = sum(history, Decimal(0))
        accounts.append(
            {
                "name": name,
                "balance_exact": balance,
                "transactions": len(history),
                "overdrafts": overdrafts,
                "min_balance": _money(min_balance),
            }
        )

    ordered = sorted(accounts, key=lambda a: a["balance_exact"], reverse=True)
    total = sum((a["balance_exact"] for a in ordered), Decimal(0))
    result = []
    for a in ordered:
        a = dict(a)
        a["balance"] = _money(a.pop("balance_exact"))
        result.append(a)
    return {"accounts": result, "invalid": invalid, "total": _money(total)}
