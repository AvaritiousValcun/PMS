import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_restx import Api

db = SQLAlchemy()
migrate = Migrate()
api = Api(title='Pension Management System API', version='1.0', doc='/api/v1/docs')


def create_app(config_object='app.config.Config'):
    app = Flask(__name__)
    app.config.from_object(config_object)

    if os.getenv('PMS_ENV') == 'production':
        weak = [k for k in ('SECRET_KEY', 'JWT_SECRET_KEY')
                if str(app.config[k]).startswith(('dev-only', 'change-me'))]
        if weak:
            raise RuntimeError(f"Refusing to start in production with default {', '.join(weak)}. Set real secrets.")

    db.init_app(app)
    migrate.init_app(app, db)
    api.init_app(app)
    CORS(app, resources={r'/api/*': {'origins': app.config['CORS_ORIGINS']}})

    from . import models  # noqa: F401  (register tables for migrations)
    from .resources.health import ns as health_ns
    from .resources.auth import ns as auth_ns
    from .resources.users import ns as users_ns
    from .resources.employers import ns as employers_ns
    from .resources.members import ns as members_ns
    from .resources.contributions import ns as contributions_ns
    from .resources.calculator import ns as calculator_ns
    from .resources.rules import ns as rules_ns
    from .resources.audit_logs import ns as audit_ns
    from .resources.dashboard import ns as dashboard_ns
    from .resources.reports import ns as reports_ns
    from .resources.ai import ns as ai_ns
    from .resources.benefits import ns as benefits_ns
    from .resources.interest import ns as interest_ns
    api.add_namespace(health_ns, path='/api/v1')
    api.add_namespace(calculator_ns, path='/api/v1/calculator')
    api.add_namespace(rules_ns, path='/api/v1/rules')
    api.add_namespace(audit_ns, path='/api/v1/audit-logs')
    api.add_namespace(dashboard_ns, path='/api/v1/dashboard')
    api.add_namespace(reports_ns, path='/api/v1/reports')
    api.add_namespace(ai_ns, path='/api/v1/ai')
    api.add_namespace(benefits_ns, path='/api/v1/benefits')
    api.add_namespace(interest_ns, path='/api/v1/interest')
    api.add_namespace(employers_ns, path='/api/v1/employers')
    api.add_namespace(members_ns, path='/api/v1/members')
    api.add_namespace(contributions_ns, path='/api/v1/contributions')
    api.add_namespace(auth_ns, path='/api/v1/auth')
    api.add_namespace(users_ns, path='/api/v1/users')

    @app.after_request
    def security_headers(resp):
        resp.headers.setdefault('X-Content-Type-Options', 'nosniff')
        resp.headers.setdefault('X-Frame-Options', 'DENY')
        resp.headers.setdefault('Referrer-Policy', 'no-referrer')
        resp.headers.setdefault('Cache-Control', 'no-store')
        return resp

    from .cli import register_cli
    register_cli(app)
    return app
