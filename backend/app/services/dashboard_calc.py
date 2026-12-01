"""Pure calculations behind the dashboards."""
from datetime import datetime
from decimal import Decimal
from typing import Iterable, List

from .periods import months_between

ZERO = Decimal('0.00')


def _shift(ym, delta):
    y, m = ym
    idx = y * 12 + (m - 1) + delta
    return idx // 12, idx % 12 + 1


def last_n_months(end_ym, n):
    return months_between(_shift(end_ym, -(n - 1)), end_ym)


def bucket_by_month(rows: Iterable, end_ym, n: int = 12) -> List[dict]:
    """rows: (datetime, source, amount). Returns n month buckets (zero-filled,
    oldest first) with employee / employer / total."""
    months = last_n_months(end_ym, n)
    out = {ym: {'employee': ZERO, 'employer': ZERO} for ym in months}
    for ts, source, amount in rows:
        key = (ts.year, ts.month)
        if key in out and source in ('employee', 'employer'):
            out[key][source] += Decimal(str(amount))
    return [{'month': f'{y}-{m:02d}',
             'employee': str(b['employee']), 'employer': str(b['employer']),
             'total': str(b['employee'] + b['employer'])}
            for (y, m), b in out.items()]


def reconcile(verified_total, ledger_contribution_total,
              verified_without_postings: int, orphan_postings: int) -> dict:
    """Contribution reconciliation indicators for the auditor.
    Balanced only if totals match AND no verified record lacks postings AND
    no contribution posting lacks a verified record."""
    diff = (Decimal(str(verified_total)) - Decimal(str(ledger_contribution_total))).quantize(Decimal('0.01'))
    ok = diff == 0 and verified_without_postings == 0 and orphan_postings == 0
    return {'status': 'balanced' if ok else 'discrepancy', 'is_balanced': ok, 'difference': str(diff),
            'verified_total': str(Decimal(str(verified_total)).quantize(Decimal('0.01'))),
            'ledger_total': str(Decimal(str(ledger_contribution_total)).quantize(Decimal('0.01'))),
            'verified_without_postings': verified_without_postings,
            'unposted_verified_count': verified_without_postings,
            'orphan_postings': orphan_postings,
            'orphan_transaction_count': orphan_postings}
