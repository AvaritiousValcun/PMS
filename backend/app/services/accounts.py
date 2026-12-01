"""Account summaries. Every figure is derived from the transactions table."""
from decimal import Decimal
from sqlalchemy import func
from .. import db
from ..models import Transaction
from .ledger import split_totals


def account_summary(account_id: int, date_from=None, date_to=None) -> dict:
    q = db.session.query(Transaction.source, func.sum(Transaction.amount)) \
        .filter(Transaction.account_id == account_id)
    if date_from:
        q = q.filter(func.date(Transaction.posted_at) >= date_from)
    if date_to:
        q = q.filter(func.date(Transaction.posted_at) <= date_to)
    totals = split_totals((src, amt or Decimal(0)) for src, amt in q.group_by(Transaction.source))
    return {k: str(v) for k, v in totals.items()}
