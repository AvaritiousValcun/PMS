from flask import request, g
from flask_restx import Namespace, Resource, abort
from ..auth.decorators import permission_required
from ..services.interest import credit_interest, InterestError

ns = Namespace('interest', description='Monthly interest crediting')


@ns.route('/credit')
class CreditInterest(Resource):
    @permission_required('interest:post')
    def post(self):
        data = request.get_json(silent=True) or {}
        try:
            return credit_interest(data.get('year'), data.get('month'), g.current_user.id,
                                   dry_run=bool(data.get('dry_run'))), 200
        except (ValueError, InterestError) as e:
            abort(400, str(e))
