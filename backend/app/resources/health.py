from flask_restx import Namespace, Resource

ns = Namespace('health', description='Health check')

@ns.route('/health')
class HealthCheck(Resource):
    def get(self):
        return {'status': 'ok'}, 200
