"""Transparent filtering of user-supplied program metadata; no admission predictions."""
from decimal import Decimal, InvalidOperation

def amount(value):
    try:
        n = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("invalid amount") from None
    if not n.is_finite() or n < 0:
        raise ValueError("invalid amount")
    return n

def shortlist(programs, budget, currency, level):
    limit = amount(budget)
    results = []
    for program in programs:
        if program.get("currency") != currency or program.get("level") != level:
            continue
        if program.get("annual_fee") is None:
            continue
        fee = amount(program["annual_fee"])
        if fee <= limit:
            results.append((fee, program))
    return [p for _, p in sorted(results, key=lambda item: (item[0], item[1]["name"]))]
