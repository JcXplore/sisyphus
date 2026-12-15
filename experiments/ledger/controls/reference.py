"""Per-account balance report for a list of ledger rows.

Each row is a string "<account>;<amount>", for example "Café;-12.50".
"""

import unicodedata
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN

CENT = Decimal("0.01")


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
    # Single pass. Each account keeps a running balance that is accumulated
    # left to right starting from Decimal(0), exactly like the prefix sums
    # sum(history[:i], Decimal(0)), so results (including any context
    # rounding) are identical.
    zero = Decimal(0)
    invalid = 0
    key_of = {}  # stripped account name -> normalized key (cache)
    states = {}  # key -> [name, balance, transactions, overdrafts, min_balance]
    normalize = unicodedata.normalize

    for row in rows:
        account, sep, amount = row.partition(";")
        account = account.strip()
        if not sep or not account:
            invalid += 1
            continue
        value = _amount(amount)
        if value is None:
            invalid += 1
            continue

        key = key_of.get(account)
        if key is None:
            key = normalize("NFC", account).casefold()
            key_of[account] = key

        state = states.get(key)
        if state is None:
            state = states[key] = [account, zero, 0, 0, zero]

        before = state[1]
        after = before + value
        state[1] = after
        state[2] += 1
        if before >= 0 and after < 0:
            state[3] += 1
        if after < state[4]:
            state[4] = after

    accounts = []
    for name, balance, transactions, overdrafts, min_balance in states.values():
        accounts.append(
            (
                balance,
                {
                    "name": name,
                    "transactions": transactions,
                    "overdrafts": overdrafts,
                    "min_balance": _money(min_balance),
                },
            )
        )

    accounts.sort(key=lambda a: a[0], reverse=True)
    total = sum((a[0] for a in accounts), zero)
    result = []
    for balance, a in accounts:
        a["balance"] = _money(balance)
        result.append(a)
    return {"accounts": result, "invalid": invalid, "total": _money(total)}
