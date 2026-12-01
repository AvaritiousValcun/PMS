from datetime import date, datetime, timedelta
from decimal import Decimal
from flask import g
from flask_restx import Namespace, Resource, abort
from sqlalchemy import func, or_
from .. import db
from ..models import (Member, User, Employer, PensionAccount, Contribution, Transaction,
                      AuditLog, Report)
from ..auth.decorators import auth_required
from ..services.accounts import account_summary
from ..services.ledger import LEDGER_SOURCES
from ..services.dashboard_calc import bucket_by_month, last_n_months, reconcile
from ..services.projection_service import run_projection
from .common import member_dict, tx_dict, contribution_dict, iso, money

ns = Namespace('dashboard', description='Role-specific dashboards (live database figures)')
D0 = Decimal('0.00')


def _d(v):
    return Decimal(str(v or 0)).quantize(Decimal('0.01'))


def _ym_now():
    t = date.today()
    return t.year, t.month


def _window_start(n):
    y, m = last_n_months(_ym_now(), n)[0]
    return datetime(y, m, 1)


def _trend(n=12):
    rows = db.session.query(Transaction.posted_at, Transaction.source, Transaction.amount).filter(
        Transaction.type == 'contribution', Transaction.posted_at >= _window_start(n)).all()
    return bucket_by_month(rows, _ym_now(), n)


def _ledger_by_source():
    out = {s: D0 for s in LEDGER_SOURCES}
    for src, amt in db.session.query(Transaction.source, func.sum(Transaction.amount)).group_by(Transaction.source):
        out[src] = _d(amt)
    return out


def _count_by(model_col):
    return {k: v for k, v in db.session.query(model_col, func.count()).group_by(model_col)}


def admin_dashboard():
    led = _ledger_by_source()
    mstat = _count_by(Member.status)
    ustat = _count_by(User.status)
    recent = (db.session.query(AuditLog, User.email).outerjoin(User, AuditLog.user_id == User.id)
              .order_by(AuditLog.timestamp.desc(), AuditLog.id.desc()).limit(10).all())
    return {
        'role': 'admin',
        'members': {'total': sum(mstat.values()), 'active': mstat.get('active', 0),
                    'inactive': sum(v for k, v in mstat.items() if k != 'active')},
        'users': {'total': sum(ustat.values()), 'active': ustat.get('active', 0)},
        'employers': Employer.query.count(),
        'totals': {'employee_contributions': str(led['employee']), 'employer_contributions': str(led['employer']),
                   'total_assets': str(sum(led.values(), D0))},
        'monthly_trend': _trend(12),
        'recent_activity': [{'timestamp': iso(a.timestamp), 'user_email': e, 'action': a.action,
                             'entity_type': a.entity_type, 'entity_id': a.entity_id} for a, e in recent],
    }


def officer_dashboard():
    mstat = _count_by(Member.status)
    months = last_n_months(_ym_now(), 6)
    start = date(months[0][0], months[0][1], 1)
    regs = {ym: 0 for ym in months}
    for (d,) in db.session.query(Member.registered_on).filter(Member.registered_on >= start):
        if (d.year, d.month) in regs:
            regs[(d.year, d.month)] += 1
    pending_q = Contribution.query.filter_by(status='pending')
    y, m = _ym_now()
    this_month = Contribution.query.filter(Contribution.period_start == date(y, m, 1))
    verified_now = this_month.filter_by(status='verified').all()
    recorded = db.session.query(Contribution.account_id).filter(
        Contribution.period_start == date(y, m, 1), Contribution.status != 'rejected')
    missing = (Member.query.join(PensionAccount).filter(
        Member.status == 'active', ~PensionAccount.id.in_(recorded)).count())
    return {
        'role': 'officer',
        'member_stats': {'by_status': mstat, 'total': sum(mstat.values()),
                         'registrations_by_month': [{'month': f'{a}-{b:02d}', 'count': c}
                                                    for (a, b), c in regs.items()]},
        'pending_contributions': {
            'count': pending_q.count(),
            'items': [contribution_dict(c) for c in pending_q.order_by(Contribution.created_at).limit(10)]},
        'contribution_summary': {
            'period': f'{y}-{m:02d}',
            'verified_count': len(verified_now),
            'employee_total': str(sum((c.employee_amount for c in verified_now), D0)),
            'employer_total': str(sum((c.employer_amount for c in verified_now), D0)),
            'pending_count': this_month.filter_by(status='pending').count(),
            'members_missing': missing},
        'recent_transactions': [dict(tx_dict(t), member_name=t.account.member.full_name)
                                for t in Transaction.query.order_by(Transaction.posted_at.desc(),
                                                                    Transaction.id.desc()).limit(10)],
    }


def auditor_dashboard():
    by_type = [{'type': t, 'count': c, 'total': str(_d(s))} for t, c, s in
               db.session.query(Transaction.type, func.count(), func.sum(Transaction.amount))
               .group_by(Transaction.type)]
    by_status = [{'status': s, 'count': c, 'total': str(_d(t))} for s, c, t in
                 db.session.query(Contribution.status, func.count(),
                                  func.sum(Contribution.employee_amount + Contribution.employer_amount))
                 .group_by(Contribution.status)]
    verified_total = db.session.query(func.sum(Contribution.employee_amount + Contribution.employer_amount)) \
        .filter(Contribution.status == 'verified').scalar()
    ledger_total = db.session.query(func.sum(Transaction.amount)).filter(Transaction.type == 'contribution').scalar()
    verified = Contribution.query.filter_by(status="verified").all()
    no_postings = sum(len([t for t in c.transactions if t.type == "contribution"]) != int(c.employee_amount > 0) + int(c.employer_amount > 0) for c in verified)

    orphans = (Transaction.query.filter(Transaction.type == 'contribution')
               .outerjoin(Contribution, Transaction.contribution_id == Contribution.id)
               .filter(or_(Contribution.id.is_(None), Contribution.status != 'verified')).count())
    since = datetime.utcnow() - timedelta(days=30)
    activity = [{'action': a, 'count': c} for a, c in
                db.session.query(AuditLog.action, func.count()).filter(AuditLog.timestamp >= since)
                .group_by(AuditLog.action).order_by(func.count().desc())]
    reports = Report.query.order_by(Report.generated_at.desc()).limit(5).all()
    return {
        'role': 'auditor',
        'transaction_summary': by_type, 'contribution_status': by_status,
        'reconciliation': reconcile(_d(verified_total), _d(ledger_total), no_postings, orphans),
        'audit_activity_30d': activity,
        'recent_reports': [{'id': r.id, 'type': r.type, 'generated_at': iso(r.generated_at)} for r in reports],
        'monthly_trend': _trend(12),
    }


def member_dashboard():
    m = g.current_user.member_profile
    if m is None or m.account is None:
        abort(404, 'No member profile is linked to this login')
    acct = m.account
    t = account_summary(acct.id)
    rows = db.session.query(Contribution.period_start, Contribution.employee_amount,
                            Contribution.employer_amount).filter(
        Contribution.account_id == acct.id, Contribution.status == 'verified',
        Contribution.period_start >= _window_start(12).date()).all()
    series = bucket_by_month([(datetime(p.year, p.month, 1), s, a) for p, e, r in rows
                              for s, a in (('employee', e), ('employer', r))], _ym_now(), 12)
    out = {
        'role': 'member', 'profile': {'full_name': m.full_name, 'membership_number': m.membership_number,
                                      'status': m.status, 'account_number': acct.account_number},
        'balance': t['total'], 'employee_total': t['employee'], 'employer_total': t['employer'],
        'pending_count': Contribution.query.filter_by(account_id=acct.id, status='pending').count(),
        'contribution_history': series,
        'recent_activity': [tx_dict(x) for x in Transaction.query.filter_by(account_id=acct.id)
                            .order_by(Transaction.posted_at.desc(), Transaction.id.desc()).limit(10)],
    }
    try:
        inputs, r = run_projection(m)
        out['retirement_estimate'] = {
            'is_simulation': True, 'projected_balance': str(r.projected_balance),
            'estimated_monthly_benefit': str(r.estimated_monthly_benefit),
            'years_to_retirement': inputs['years_to_retirement'],
            'assumed_annual_return': str(inputs['annual_return']), 'disclaimer': r.disclaimer}
    except ValueError:
        out['retirement_estimate'] = None
    return out


BUILDERS = {'admin': admin_dashboard, 'officer': officer_dashboard,
            'auditor': auditor_dashboard, 'member': member_dashboard}


@ns.route('')
class Dashboard(Resource):
    method_decorators = [auth_required]

    def get(self):
        for role in ('admin', 'officer', 'auditor', 'member'):
            if role in g.roles:
                return BUILDERS[role](), 200
        abort(403, 'No dashboard is available for this account')
