"""Monthly interest crediting. The ledger stays append-only: interest is a new
credit row, never an edit. Re-running a month is safe (one row per account and
month, enforced by the unique transaction reference)."""
from datetime import date, datetime, time
from decimal import Decimal
from sqlalchemy import func
from .. import db
from ..models import PensionAccount, Transaction
from .audit import log_action
from .interest_calc import monthly_interest, interest_reference
from .periods import month_bounds
from .rules import get_rule


class InterestError(Exception):
    pass


def credit_interest(year, month, user_id, dry_run=False, today=None):
    """Credit (or preview) interest for a completed month on every active account."""
    today = today or date.today()
    start, end = month_bounds(year, month)
    if end >= today:
        raise InterestError('Interest can only be credited for a month that has ended')
    rate = get_rule('annual_interest_rate')
    start_dt = datetime.combine(start, time.min)
    posted_at = datetime.combine(end, time(23, 59, 59))

    rows, total, skipped = [], Decimal('0.00'), 0
    for acct in PensionAccount.query.filter_by(status='active').order_by(PensionAccount.id):
        ref = interest_reference(acct.id, year, month)
        if Transaction.query.filter_by(reference=ref).first():
            skipped += 1
            continue
        opening = db.session.query(func.sum(Transaction.amount)).filter(
            Transaction.account_id == acct.id, Transaction.posted_at < start_dt).scalar() or 0
        amount = monthly_interest(opening, rate)
        if amount <= 0:
            continue
        rows.append((acct, ref, amount))
        total += amount
    if not dry_run and rows:
        try:
            for acct, ref, amount in rows:
                db.session.add(Transaction(
                    account_id=acct.id, type='interest', source='interest', amount=amount,
                    reference=ref, posted_at=posted_at, created_by=user_id,
                    description=f'Interest {start:%b %Y} at {rate * 100:.2f}% p.a.'))
            log_action('interest_credited', 'pension_account', None,
                       {'period': f'{year}-{month:02d}', 'rate': str(rate),
                        'accounts': len(rows), 'total': str(total)}, user_id=user_id)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
    return {'period': f'{year}-{month:02d}', 'rate': str(rate), 'accounts': len(rows),
            'already_credited': skipped, 'total': str(total), 'dry_run': dry_run}
