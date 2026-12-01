"""Turns stored records into ReportData. Every figure comes from the database."""
from collections import defaultdict
from datetime import date
from decimal import Decimal
from sqlalchemy import func
from ... import db
from ...models import Member, PensionAccount, Contribution, Transaction, Employer
from ..accounts import account_summary
from ..ledger import running_balance
from ..projection_service import run_projection, OVERRIDABLE
from .data import ReportData, Column

MAX_ROWS = 10000
ZERO = Decimal('0.00')
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


class ReportError(ValueError):
    pass


def _fmt_money(v):
    return f'{Decimal(str(v)):,.2f}'


def _describe(f):
    parts = []
    if f.get('date_from') or f.get('date_to'):
        parts.append(f"Dates: {f.get('date_from') or '...'} to {f.get('date_to') or '...'}")
    for k, label in (('year', 'Year'), ('month', 'Month'), ('status', 'Status')):
        if f.get(k):
            parts.append(f'{label}: {f[k]}')
    if f.get('member_id'):
        parts.append(f"Member ID: {f['member_id']}")
    if f.get('employer_id'):
        parts.append(f"Employer ID: {f['employer_id']}")
    return '; '.join(parts) or 'All records'


def _check_size(q):
    if q.count() > MAX_ROWS:
        raise ReportError(f'Too many records (over {MAX_ROWS}). Narrow the filters.')


def members_report(f, who):
    q = Member.query.outerjoin(Employer)
    if f.get('status'):
        q = q.filter(Member.status == f['status'])
    if f.get('employer_id'):
        q = q.filter(Member.employer_id == f['employer_id'])
    if f.get('member_id'):
        q = q.filter(Member.id == f['member_id'])
    if f.get('date_from'):
        q = q.filter(Member.registered_on >= f['date_from'])
    if f.get('date_to'):
        q = q.filter(Member.registered_on <= f['date_to'])
    _check_size(q)
    bal = {a: s for a, s in db.session.query(Transaction.account_id, func.sum(Transaction.amount))
           .group_by(Transaction.account_id)}
    rows = []
    for m in q.order_by(Member.last_name, Member.first_name):
        rows.append({'number': m.membership_number, 'name': m.full_name,
                     'employer': m.employer.name if m.employer else '', 'status': m.status,
                     'registered': m.registered_on.isoformat(),
                     'balance': Decimal(str(bal.get(m.account.id, 0))).quantize(Decimal('0.01')) if m.account else ZERO})
    total = sum((r['balance'] for r in rows), ZERO)
    return ReportData('Member Report', [
        Column('number', 'Membership No.'), Column('name', 'Name'), Column('employer', 'Employer'),
        Column('status', 'Status'), Column('registered', 'Registered', 'date'),
        Column('balance', 'Balance', 'money')], rows, _describe(f),
        [('Members', str(len(rows))), ('Combined balance (KES)', _fmt_money(total))],
        ['Balances are derived from verified ledger transactions.'], who)


def _contribution_query(f):
    q = Contribution.query.join(Contribution.account).join(PensionAccount.member)
    if f.get('status'):
        q = q.filter(Contribution.status == f['status'])
    if f.get('member_id'):
        q = q.filter(PensionAccount.member_id == f['member_id'])
    if f.get('employer_id'):
        q = q.filter(Contribution.employer_id == f['employer_id'])
    if f.get('year'):
        q = q.filter(func.extract('year', Contribution.period_start) == f['year'])
    if f.get('month'):
        q = q.filter(func.extract('month', Contribution.period_start) == f['month'])
    if f.get('date_from'):
        q = q.filter(Contribution.period_start >= f['date_from'])
    if f.get('date_to'):
        q = q.filter(Contribution.period_start <= f['date_to'])
    return q


def contributions_report(f, who):
    q = _contribution_query(f)
    _check_size(q)
    items = q.order_by(Contribution.period_start.desc(), Contribution.id.desc()).all()
    rows = [{'ref': c.reference_code, 'number': c.account.member.membership_number,
             'name': c.account.member.full_name, 'period': f'{c.period_start:%Y-%m}', 'status': c.status,
             'employee': c.employee_amount, 'employer': c.employer_amount, 'total': c.total_amount}
            for c in items]
    ver = [c for c in items if c.status == 'verified']
    cnt = defaultdict(int)
    for c in items:
        cnt[c.status] += 1
    return ReportData('Contribution Report', [
        Column('ref', 'Reference'), Column('number', 'Membership No.'), Column('name', 'Member'),
        Column('period', 'Period'), Column('status', 'Status'), Column('employee', 'Employee', 'money'),
        Column('employer', 'Employer', 'money'), Column('total', 'Total', 'money')], rows, _describe(f),
        [('Records', f"{len(items)} (verified {cnt['verified']}, pending {cnt['pending']}, rejected {cnt['rejected']})"),
         ('Verified employee total (KES)', _fmt_money(sum((c.employee_amount for c in ver), ZERO))),
         ('Verified employer total (KES)', _fmt_money(sum((c.employer_amount for c in ver), ZERO))),
         ('Verified grand total (KES)', _fmt_money(sum((c.total_amount for c in ver), ZERO)))],
        ['Only verified contributions are included in the ledger and in member balances.'], who)


def employer_report(f, who):
    f = dict(f, status='verified')
    q = _contribution_query(f)
    _check_size(q)
    groups = defaultdict(lambda: {'members': set(), 'records': 0, 'ee': ZERO, 'er': ZERO})
    names = {e.id: e.name for e in Employer.query.all()}
    for c in q.all():
        g = groups[c.employer_id]
        g['members'].add(c.account.member_id)
        g['records'] += 1
        g['ee'] += c.employee_amount
        g['er'] += c.employer_amount
    rows = [{'employer': names.get(k, 'Unassigned'), 'members': len(g['members']), 'records': g['records'],
             'employee': g['ee'], 'employer_amt': g['er'], 'total': g['ee'] + g['er']}
            for k, g in sorted(groups.items(), key=lambda kv: names.get(kv[0], 'zzz'))]
    return ReportData('Employer Contribution Report', [
        Column('employer', 'Employer'), Column('members', 'Members', 'int'), Column('records', 'Records', 'int'),
        Column('employee', 'Employee', 'money'), Column('employer_amt', 'Employer', 'money'),
        Column('total', 'Total', 'money')], rows, _describe(f),
        [('Employers', str(len(rows))), ('Grand total (KES)', _fmt_money(sum((r['total'] for r in rows), ZERO)))],
        ['Verified contributions only.'], who)


def monthly_summary_report(f, who):
    year = f.get('year') or date.today().year
    items = Contribution.query.filter(func.extract('year', Contribution.period_start) == year).all()
    agg = {m: {'ver': 0, 'pen': 0, 'rej': 0, 'ee': ZERO, 'er': ZERO} for m in range(1, 13)}
    for c in items:
        a = agg[c.period_start.month]
        key = {'verified': 'ver', 'pending': 'pen', 'rejected': 'rej'}[c.status]
        a[key] += 1
        if c.status == 'verified':
            a['ee'] += c.employee_amount
            a['er'] += c.employer_amount
    rows = [{'month': f'{MONTHS[m - 1]} {year}', 'verified': a['ver'], 'pending': a['pen'], 'rejected': a['rej'],
             'employee': a['ee'], 'employer': a['er'], 'total': a['ee'] + a['er']} for m, a in agg.items()]
    total = sum((r['total'] for r in rows), ZERO)
    return ReportData('Monthly Financial Summary', [
        Column('month', 'Month'), Column('verified', 'Verified', 'int'), Column('pending', 'Pending', 'int'),
        Column('rejected', 'Rejected', 'int'), Column('employee', 'Employee', 'money'),
        Column('employer', 'Employer', 'money'), Column('total', 'Total', 'money')], rows, f'Year: {year}',
        [('Verified total for year (KES)', _fmt_money(total))],
        ['Amounts count verified contributions only, by contribution period.'], who)


def statement_report(f, member, who):
    acct = member.account
    opening = ZERO
    if f.get('date_from'):
        opening = Decimal(str(db.session.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
            Transaction.account_id == acct.id, func.date(Transaction.posted_at) < f['date_from']).scalar()))
    q = Transaction.query.filter(Transaction.account_id == acct.id)
    if f.get('date_from'):
        q = q.filter(func.date(Transaction.posted_at) >= f['date_from'])
    if f.get('date_to'):
        q = q.filter(func.date(Transaction.posted_at) <= f['date_to'])
    txs = q.order_by(Transaction.posted_at, Transaction.id).all()
    balances = running_balance(opening, [t.amount for t in txs])
    rows = [{'date': t.posted_at.strftime('%Y-%m-%d'), 'reference': t.reference, 'description': t.description or '',
             'source': t.source, 'amount': t.amount, 'balance': b} for t, b in zip(txs, balances)]
    closing = balances[-1] if balances else opening
    by = defaultdict(lambda: ZERO)
    for t in txs:
        by[t.source] += t.amount
    return ReportData('Pension Statement', [
        Column('date', 'Date', 'date'), Column('reference', 'Reference'), Column('description', 'Description'),
        Column('source', 'Source'), Column('amount', 'Amount', 'money'), Column('balance', 'Balance', 'money')],
        rows, _describe({k: v for k, v in f.items() if k in ('date_from', 'date_to')}),
        [('Member', f'{member.full_name} ({member.membership_number})'), ('Account', acct.account_number),
         ('Opening balance (KES)', _fmt_money(opening)),
         ('Employee contributions (KES)', _fmt_money(by['employee'])),
         ('Employer contributions (KES)', _fmt_money(by['employer'])),
         ('Adjustments (KES)', _fmt_money(by['adjustment'])),
         ('Interest credited (KES)', _fmt_money(by['interest'])),
         ('Benefits paid (KES)', _fmt_money(by['benefit'])),
         ('Closing balance (KES)', _fmt_money(closing))],
        ['Actual account activity from verified transactions.'], who)


def projection_report(f, member, who, overrides):
    inputs, r = run_projection(member, {k: overrides.get(k) for k in OVERRIDABLE})
    rows = [{'year': y.year, 'balance': y.balance, 'paid_in': y.total_contributed, 'growth': y.growth}
            for y in r.schedule]
    pct = f"{inputs['annual_return'] * 100:.2f}%"
    return ReportData('Retirement Projection (Simulation)', [
        Column('year', 'Year', 'int'), Column('balance', 'Projected balance', 'money'),
        Column('paid_in', 'Paid in (incl. opening)', 'money'), Column('growth', 'Simulated growth', 'money')],
        rows, f'{member.full_name} ({member.membership_number})',
        [('Starting verified balance (KES)', _fmt_money(inputs['current_balance'])),
         ('Monthly contribution (KES)', _fmt_money(inputs['monthly_employee'] + inputs['monthly_employer'])),
         ('Years to retirement', str(inputs['years_to_retirement'])), ('Assumed annual return', pct),
         ('Projected balance at retirement (KES)', _fmt_money(r.projected_balance)),
         (f"Estimated monthly income over {inputs['payout_years']} years (KES)", _fmt_money(r.estimated_monthly_benefit))],
        r.explanation + [r.disclaimer], who)
