from flask import request, g
from flask_restx import Namespace, Resource, abort
from sqlalchemy.exc import IntegrityError
from .. import db
from ..models import User, Role, UserRole, Member
from ..auth.decorators import permission_required
from ..auth.permissions import ALL_ROLES
from ..services.audit import log_action
from ..services.validators import validate_email, validate_password

ns = Namespace('users', description='User administration (admin only)')


def serialize(u):
    return {'id': u.id, 'email': u.email, 'roles': u.role_names, 'status': u.status, 'must_change_password': bool(u.must_change_password),
            'last_login_at': u.last_login_at.isoformat() if u.last_login_at else None,
            'created_at': u.created_at.isoformat() if u.created_at else None}


def _set_role(user, role_name):
    if role_name not in ALL_ROLES:
        abort(400, f'Role must be one of: {", ".join(ALL_ROLES)}')
    role = Role.query.filter_by(name=role_name).one()
    user.roles.clear()
    user.roles.append(UserRole(role_id=role.id))


@ns.route('')
class UserList(Resource):
    method_decorators = [permission_required('users:manage')]

    def get(self):
        q = User.query.order_by(User.id)
        return [serialize(u) for u in q.all()], 200

    def post(self):
        data = request.get_json(silent=True) or {}
        try:
            email = validate_email(data.get('email'))
            password = validate_password(data.get('password'))
        except ValueError as e:
            abort(400, str(e))
        user = User(email=email, status='active', must_change_password=True)
        user.set_password(password)
        try:
            _set_role(user, data.get('role'))
            db.session.add(user)
            db.session.flush()
            if data.get('member_id'):
                member = db.session.get(Member, data['member_id'])
                if member is None or member.user_id is not None:
                    abort(400, 'Member not found or already linked to a login')
                member.user_id = user.id
            log_action('user_created', 'user', user.id,
                       {'email': email, 'role': data.get('role')}, user_id=g.current_user.id)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(409, 'A user with that email already exists')
        return serialize(user), 201


@ns.route('/<int:user_id>')
class UserDetail(Resource):
    method_decorators = [permission_required('users:manage')]

    def patch(self, user_id):
        user = db.session.get(User, user_id)
        if user is None:
            abort(404, 'User not found')
        data = request.get_json(silent=True) or {}
        changes = {}
        if 'status' in data:
            if data['status'] not in ('active', 'disabled'):
                abort(400, 'Status must be active or disabled')
            if user.id == g.current_user.id and data['status'] != 'active':
                abort(400, 'You cannot deactivate your own account')
            user.status = data['status']
            changes['status'] = data['status']
        if 'password' in data:
            try:
                user.set_password(validate_password(data['password']))
            except ValueError as e:
                abort(400, str(e))
            user.must_change_password = True
            changes['password_reset'] = True
        if 'role' in data:
            if user.id == g.current_user.id:
                abort(400, 'You cannot change your own role')
            _set_role(user, data['role'])
            changes['role'] = data['role']
        if not changes:
            abort(400, 'Nothing to update')
        log_action('user_updated', 'user', user.id, changes, user_id=g.current_user.id)
        db.session.commit()
        return serialize(user), 200
