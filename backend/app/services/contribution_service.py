"""Contribution workflow. Verification is the ONLY path that posts to the ledger,
and it runs inside one DB transaction so a contribution can never be half-posted
or posted twice."""
from datetime import datetime
from .. import db
from ..models import Contribution, Transaction
from .ledger import contribution_postings
from .audit import log_action


class ContributionError(Exception):
    pass


def verify_contribution(contribution_id: int, verifier_id: int) -> Contribution:
    # row lock so two concurrent verifications cannot both post
    c = (db.session.query(Contribution)
         .filter_by(id=contribution_id).with_for_update().one_or_none())
    if c is None:
        raise ContributionError('Contribution not found')
    if c.status != 'pending':
        raise ContributionError(f'Contribution is already {c.status}')
    if c.account.status != 'active':
        raise ContributionError('Account is not active')

    try:
        for source, amount in contribution_postings(c.employee_amount, c.employer_amount):
            suffix = 'EMP' if source == 'employee' else 'ER'
            db.session.add(Transaction(
                account_id=c.account_id, contribution_id=c.id, type='contribution',
                source=source, amount=amount,
                reference=f'{c.reference_code}-{suffix}',
                description=f'{source.title()} contribution {c.period_start:%b %Y}',
                created_by=verifier_id))
        c.status = 'verified'
        c.verified_by = verifier_id
        c.verified_at = datetime.utcnow()
        log_action('contribution_verified', 'contribution', c.id,
                   {'reference': c.reference_code, 'total': str(c.total_amount)},
                   user_id=verifier_id)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return c
