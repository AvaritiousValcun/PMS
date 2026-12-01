from datetime import date, datetime
from flask import request, g
from flask_restx import abort
from .. import db
from ..models import Member
from ..auth.permissions import can_access_member


def paginate(query, serializer):
    try:
        page = max(1, int(request.args.get('page', 1)))
        per_page = min(100, max(1, int(request.args.get('per_page', 20))))
    except ValueError:
        abort(400, 'page and per_page must be integers')
    p = query.paginate(page=page, per_page=per_page, error_out=False)
    return {'items': [serializer(i) for i in p.items], 'page': page,
            'per_page': per_page, 'total': p.total, 'pages': p.pages}


def parse_date_arg(name):
    v = request.args.get(name)
    if not v:
        return None
    try:
        return datetime.strptime(v, '%Y-%m-%d').date()
    except ValueError:
        abort(400, f'{name} must be YYYY-MM-DD')


def money(v):
    return None if v is None else str(v)


def iso(v):
    return v.isoformat() if v else None


def member_or_404(member_id):
    """Loads a member the CURRENT user may see. A plain member asking for
    someone else's record gets 404 (not 403) so IDs cannot be probed."""
    m = db.session.get(Member, member_id)
    own = g.current_user.member_profile.id if g.current_user.member_profile else None
    if m is None or not can_access_member(g.roles, own, member_id):
        abort(404, 'Member not found')
    return m


def member_dict(m):
    return {
        'id': m.id, 'membership_number': m.membership_number, 'first_name': m.first_name,
        'last_name': m.last_name, 'full_name': m.full_name, 'dob': iso(m.dob),
        'national_id': m.national_id, 'email': m.email, 'phone': m.phone,
        'job_title': m.job_title, 'monthly_salary': money(m.monthly_salary),
        'employment_start_date': iso(m.employment_start_date), 'status': m.status,
        'employer_id': m.employer_id, 'employer_name': m.employer.name if m.employer else None,
        'registered_on': iso(m.registered_on),
        'account_number': m.account.account_number if m.account else None,
    }


def contribution_dict(c):
    return {
        'id': c.id, 'reference_code': c.reference_code, 'account_id': c.account_id,
        'member_id': c.account.member_id, 'member_name': c.account.member.full_name,
        'membership_number': c.account.member.membership_number,
        'employer_id': c.employer_id, 'contribution_date': iso(c.contribution_date),
        'period_start': iso(c.period_start), 'period_end': iso(c.period_end),
        'employee_amount': money(c.employee_amount), 'employer_amount': money(c.employer_amount),
        'total_amount': money(c.total_amount), 'status': c.status,
        'recorded_by': c.recorded_by, 'verified_by': c.verified_by,
        'verified_at': iso(c.verified_at), 'rejection_reason': c.rejection_reason,
    }


def tx_dict(t):
    return {'id': t.id, 'reference': t.reference, 'type': t.type, 'source': t.source,
            'amount': money(t.amount), 'description': t.description, 'posted_at': iso(t.posted_at)}
