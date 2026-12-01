from datetime import date, datetime
from decimal import Decimal
from flask import request, g, Response
from flask_restx import Namespace, Resource, abort
from .. import db
from ..models import Member, Report
from ..auth.decorators import auth_required
from ..auth.permissions import has_permission
from ..services.audit import log_action
from ..services.projection_service import OVERRIDABLE
from ..services.reporting import builders
from ..services.reporting.render_pdf import render_pdf
from ..services.reporting.render_xlsx import render_xlsx
from .common import parse_date_arg

ns = Namespace('reports', description='Reports and exports (JSON, PDF, Excel)')
DB_TYPE = {'members': 'member', 'contributions': 'contribution', 'employer-contributions': 'employer_contribution',
           'monthly-summary': 'monthly_summary', 'statement': 'statement', 'projection': 'projection'}
PERSONAL = ('statement', 'projection')
MIME = {'pdf': 'application/pdf',
        'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}


def _int_arg(name):
    v = request.args.get(name)
    if v in (None, ''):
        return None
    if not v.isdigit():
        abort(400, f'{name} must be a whole number')
    return int(v)


def _json_safe(v):
    return str(v) if isinstance(v, (Decimal, date, datetime)) else v


@ns.route('/<string:rtype>')
class ReportView(Resource):
    method_decorators = [auth_required]

    def get(self, rtype):
        if rtype not in DB_TYPE:
            abort(404, 'Unknown report type')
        fmt = request.args.get('format', 'json')
        if fmt not in ('json', 'pdf', 'xlsx'):
            abort(400, 'format must be json, pdf or xlsx')

        staff = has_permission(g.roles, 'reports:generate')
        if not staff and not (rtype in PERSONAL and has_permission(g.roles, 'self:read')):
            abort(403, 'You do not have permission to perform this action')

        f = {'date_from': parse_date_arg('from'), 'date_to': parse_date_arg('to'),
             'member_id': _int_arg('member_id'), 'employer_id': _int_arg('employer_id'),
             'year': _int_arg('year'), 'month': _int_arg('month'), 'status': request.args.get('status') or None}
        if f['status'] and f['status'] not in ('pending', 'verified', 'rejected', 'active', 'inactive', 'retired', 'deceased'):
            abort(400, 'Invalid status')
        if f['month'] and not 1 <= f['month'] <= 12:
            abort(400, 'month must be 1-12')

        who = g.current_user.email
        try:
            if rtype in PERSONAL:
                member = self._member(f['member_id'], staff)
                if rtype == 'statement':
                    rd = builders.statement_report(f, member, who)
                else:
                    rd = builders.projection_report(f, member, who, {k: request.args.get(k) for k in OVERRIDABLE})
            else:
                rd = {'members': builders.members_report, 'contributions': builders.contributions_report,
                      'employer-contributions': builders.employer_report,
                      'monthly-summary': builders.monthly_summary_report}[rtype](f, who)
        except (builders.ReportError, ValueError) as e:
            abort(400, str(e))

        params = {k: str(v) for k, v in f.items() if v is not None}
        row = Report(type=DB_TYPE[rtype], generated_by=g.current_user.id, parameters_json=dict(params, format=fmt))
        db.session.add(row)
        db.session.flush()
        log_action('report_generated', 'report', row.id, dict(params, type=rtype, format=fmt),
                   user_id=g.current_user.id)
        db.session.commit()

        if fmt == 'json':
            return {'title': rd.title, 'subtitle': rd.subtitle, 'summary': rd.summary, 'notes': rd.notes,
                    'columns': [{'key': c.key, 'label': c.label, 'kind': c.kind} for c in rd.columns],
                    'rows': [{k: _json_safe(v) for k, v in r.items()} for r in rd.rows]}, 200
        body = render_pdf(rd) if fmt == 'pdf' else render_xlsx(rd)
        name = f'{rtype}-{date.today():%Y%m%d}.{fmt}'
        return Response(body, mimetype=MIME[fmt],
                        headers={'Content-Disposition': f'attachment; filename="{name}"'})

    @staticmethod
    def _member(member_id, staff):
        if staff:
            m = db.session.get(Member, member_id) if member_id else None
            if m is None or m.account is None:
                abort(404, 'Member not found')
            return m
        own = g.current_user.member_profile
        if own is None or (member_id is not None and member_id != own.id):
            abort(404, 'Member not found')     # members can never reach another member's data
        return own
