from datetime import date
from decimal import Decimal
import pytest
from sqlalchemy.exc import IntegrityError
from app import db
from app.models import Member, Contribution, Transaction, User
from app.services.contribution_service import verify_contribution, ContributionError
from app.services.ledger import derive_balance, split_totals
from app.services.periods import month_bounds, seed_window


def _account(first):
    return Member.query.filter_by(first_name=first).one().account


def test_seed_balance_is_derived_from_ledger(app):
    # Amina: salary 120,000 -> 9,000 employee + 12,000 employer = 21,000/month x 10
    acct = _account('Amina')
    amounts = [t.amount for t in acct.transactions]
    assert derive_balance(amounts) == Decimal('210000.00')
    totals = split_totals((t.source, t.amount) for t in acct.transactions)
    assert totals['employee'] == Decimal('90000.00')
    assert totals['employer'] == Decimal('120000.00')


def test_pending_contribution_does_not_affect_balance(app):
    acct = _account('Chloe')                 # 10th month left pending by the seed
    pending = Contribution.query.filter_by(account_id=acct.id, status='pending').one()
    assert Transaction.query.filter_by(contribution_id=pending.id).count() == 0
    # 95,000 x 17.5% = 16,625/month x 9 verified months
    assert derive_balance(t.amount for t in acct.transactions) == Decimal('149625.00')


def test_verify_posts_once_and_cannot_be_repeated(app):
    acct = _account('Chloe')
    pending = Contribution.query.filter_by(account_id=acct.id, status='pending').one()
    officer = User.query.filter_by(email='officer@pms.demo').one()
    before = derive_balance(t.amount for t in acct.transactions)
    verify_contribution(pending.id, officer.id)
    db.session.expire_all()
    after = derive_balance(t.amount for t in _account('Chloe').transactions)
    assert after - before == pending.total_amount
    with pytest.raises(ContributionError):
        verify_contribution(pending.id, officer.id)          # no double posting
    assert derive_balance(t.amount for t in _account('Chloe').transactions) == after


def test_duplicate_period_for_same_account_is_rejected(app):
    acct = _account('Amina')
    officer = User.query.filter_by(email='officer@pms.demo').one()
    y, m = seed_window(date.today())[0]                       # a period the seed already filled
    start, end = month_bounds(y, m)
    dup = Contribution(account_id=acct.id, contribution_date=date(y, m, 28),
                       period_start=start, period_end=end,
                       employee_amount=1, employer_amount=1, reference_code='DUP-1',
                       recorded_by=officer.id)
    db.session.add(dup)
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_negative_contribution_rejected_by_database(app):
    acct = _account('Brian')
    officer = User.query.filter_by(email='officer@pms.demo').one()
    bad = Contribution(account_id=acct.id, contribution_date=date(2035, 1, 28),
                       period_start=date(2035, 1, 1), period_end=date(2035, 1, 31),
                       employee_amount=-5, employer_amount=1, reference_code='NEG-1',
                       recorded_by=officer.id)
    db.session.add(bad)
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()
