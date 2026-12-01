"""Pure ledger helpers: balances are always derived from transaction amounts."""
from decimal import Decimal
from typing import Iterable, Tuple

ZERO = Decimal('0.00')
LEDGER_SOURCES = ('employee', 'employer', 'adjustment', 'interest', 'benefit')


def derive_balance(amounts: Iterable) -> Decimal:
    """Balance = sum of signed ledger amounts (credits +, debits -)."""
    total = ZERO
    for a in amounts:
        total += Decimal(str(a))
    return total.quantize(Decimal('0.01'))


def contribution_postings(employee_amount, employer_amount) -> list:
    """Ledger rows a verified contribution must create: [(source, amount), ...].
    Zero-value portions are skipped. Raises on negative values."""
    ee, er = Decimal(str(employee_amount)), Decimal(str(employer_amount))
    if ee < 0 or er < 0:
        raise ValueError('contribution amounts cannot be negative')
    if ee == 0 and er == 0:
        raise ValueError('a contribution must have a non-zero amount')
    rows = []
    if ee > 0:
        rows.append(('employee', ee.quantize(Decimal('0.01'))))
    if er > 0:
        rows.append(('employer', er.quantize(Decimal('0.01'))))
    return rows


def split_totals(rows: Iterable[Tuple[str, object]]) -> dict:
    """rows: (source, amount). Returns one figure per ledger source plus the total."""
    out = {s: ZERO for s in LEDGER_SOURCES}
    for source, amount in rows:
        out[source] += Decimal(str(amount))
    out['total'] = sum(out.values(), ZERO).quantize(Decimal('0.01'))
    return {k: v.quantize(Decimal('0.01')) for k, v in out.items()}


def running_balance(opening, amounts: Iterable) -> list:
    """Balance after each ledger row, starting from `opening`."""
    bal, out = Decimal(str(opening)), []
    for a in amounts:
        bal += Decimal(str(a))
        out.append(bal.quantize(Decimal('0.01')))
    return out
