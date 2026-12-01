"""Benefit claim workflow (database). Pure rules live in benefit_rules.py.

Assumptions (documented in docs/KNOWN_GAPS.md): a claim pays out the WHOLE
balance as a lump sum and closes the account. Retirement requires the normal
retirement age rule; a death claim is split across the member's active
beneficiaries and needs their shares to total exactly 100%."""
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import func
from .. import db
from ..models import (Beneficiary, BenefitClaim, BenefitPayout, Contribution,
                      PensionAccount, Transaction)
from .audit import log_action
from .benefit_rules import (BenefitError, HUNDRED, allocate, check_eligibility)
from .ledger import derive_balance
from .rules import get_rule

# ---- workflow ------------------------------------------------------------

def _balance(account_id) -> Decimal:
    rows = db.session.query(func.sum(Transaction.amount)).filter(
        Transaction.account_id == account_id).scalar()
    return derive_balance([rows or 0])


def _pending_contributions(account_id) -> int:
    return Contribution.query.filter_by(account_id=account_id, status='pending').count()


def _preconditions(account, claim_type, today):
    member = account.member
    if account.status != 'active':
        raise BenefitError('Account is not active')
    check_eligibility(claim_type, member.dob, int(get_rule('normal_retirement_age')), today)
    if _pending_contributions(account.id):
        raise BenefitError('Verify or reject this account\'s pending contributions first')
    if _balance(account.id) <= 0:
        raise BenefitError('There is no balance to pay out')
    if claim_type == 'death':
        shares = [b.share_percent for b in active_beneficiaries(member.id)]
        if sum((Decimal(str(s)) for s in shares), Decimal('0')) != HUNDRED:
            raise BenefitError('A death claim needs active beneficiaries whose shares total 100%')


def active_beneficiaries(member_id):
    return (Beneficiary.query.filter_by(member_id=member_id, is_active=True)
            .order_by(Beneficiary.id).all())


def request_claim(member, claim_type, requested_by, today=None):
    today = today or date.today()
    account = member.account
    if account is None:
        raise BenefitError('Member has no pension account', 404)
    if BenefitClaim.query.filter_by(account_id=account.id, status='pending').first():
        raise BenefitError('A claim is already pending for this account')
    _preconditions(account, claim_type, today)
    claim = BenefitClaim(account_id=account.id, claim_type=claim_type, status='pending',
                         requested_by=requested_by, reference='PENDING')
    db.session.add(claim)
    db.session.flush()
    claim.reference = f'BC{claim.id:05d}'
    log_action('benefit_claim_requested', 'benefit_claim', claim.id,
               {'reference': claim.reference, 'type': claim_type, 'member': member.membership_number},
               user_id=requested_by)
    db.session.commit()
    return claim


def decide_claim(claim_id, approve, decider_id, reason=None, today=None):
    today = today or date.today()
    claim = (db.session.query(BenefitClaim).filter_by(id=claim_id)
             .with_for_update().one_or_none())
    if claim is None:
        raise BenefitError('Claim not found', 404)
    if claim.status != 'pending':
        raise BenefitError(f'Claim is already {claim.status}')
    if claim.requested_by == decider_id:
        raise BenefitError('A claim must be decided by someone other than the person who requested it', 403)
    try:
        if not approve:
            if not (reason or '').strip():
                raise BenefitError('A reason is required', 400)
            claim.status, claim.rejection_reason = 'rejected', reason.strip()[:255]
            action, details = 'benefit_claim_rejected', {'reason': claim.rejection_reason}
        else:
            account = claim.account
            member = account.member
            _preconditions(account, claim.claim_type, today)
            amount = _balance(account.id)
            if claim.claim_type == 'death':
                nominees = active_beneficiaries(member.id)
                split = allocate(amount, [(b, b.share_percent) for b in nominees])
                payouts = [(b.id, b.full_name, p, a) for b, p, a in split]
            else:
                payouts = [(None, member.full_name, HUNDRED, amount)]
            db.session.add(Transaction(
                account_id=account.id, type='withdrawal', source='benefit', amount=-amount,
                reference=f'{claim.reference}-PAY',
                description=f'{claim.claim_type.title()} benefit paid ({claim.reference})',
                created_by=decider_id))
            for bid, name, pct, amt in payouts:
                db.session.add(BenefitPayout(claim_id=claim.id, beneficiary_id=bid,
                                             payee_name=name, share_percent=pct, amount=amt))
            claim.status, claim.gross_amount = 'approved', amount
            account.status = 'closed'
            member.status = 'deceased' if claim.claim_type == 'death' else 'retired'
            action = 'benefit_claim_approved'
            details = {'amount': str(amount), 'payees': len(payouts)}
        claim.decided_by, claim.decided_at = decider_id, datetime.utcnow()
        log_action(action, 'benefit_claim', claim.id,
                   {'reference': claim.reference, **details}, user_id=decider_id)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return claim
