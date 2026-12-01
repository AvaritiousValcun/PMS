import uuid
from datetime import datetime, timedelta
from flask import request, g, current_app
from flask_restx import Namespace, Resource, abort
from .. import db
from ..models import AIConversation, AIMessage
from ..auth.decorators import permission_required
from ..services.ai.providers import get_provider
from ..services.ai.service import answer
from ..services.ai_context import build_member_context
from ..services.audit import log_action

ns = Namespace('ai', description='AI pension assistant (read-only, no tools)')
LABELS = {'general': 'General information', 'account': 'Your account data (actual records)',
          'projection': 'Simulated estimate - not guaranteed', 'navigation': 'System help'}


def _own_conversation(session_id):
    c = AIConversation.query.filter_by(session_id=session_id, user_id=g.current_user.id).first()
    if c is None:
        abort(404, 'Conversation not found')
    return c


@ns.route('/chat')
class Chat(Resource):
    @permission_required('ai:use')
    def post(self):
        data = request.get_json(silent=True) or {}
        question = data.get('message')
        if not isinstance(question, str):
            abort(400, 'message is required')

        hour_ago = datetime.utcnow() - timedelta(hours=1)
        used = (AIMessage.query.join(AIConversation).filter(
            AIConversation.user_id == g.current_user.id, AIMessage.role == 'user',
            AIMessage.created_at >= hour_ago).count())
        if used >= current_app.config['AI_MESSAGES_PER_HOUR']:
            abort(429, 'Message limit reached. Please try again later.')

        if data.get('session_id'):
            conv = _own_conversation(str(data['session_id']))
        else:
            conv = AIConversation(user_id=g.current_user.id, session_id=uuid.uuid4().hex)
            db.session.add(conv)
            db.session.flush()
        history = [{'role': m.role, 'content': m.content} for m in conv.messages]

        cfg = current_app.config
        provider = get_provider(cfg['AI_PROVIDER'], cfg['AI_API_KEY'], cfg['AI_MODEL'])
        # context is built from the CURRENT user's own member record only
        context = build_member_context(g.current_user.member_profile)
        try:
            result = answer(question, context, history, 'member', provider)
        except ValueError as e:
            abort(400, str(e))

        db.session.add(AIMessage(conversation_id=conv.id, role='user', content=question.strip()))
        db.session.add(AIMessage(conversation_id=conv.id, role='assistant', content=result['text'],
                                 answer_type=result['answer_type'], provider=result['provider']))
        log_action('ai_query', 'ai_conversation', conv.id,
                   {'answer_type': result['answer_type'], 'provider': result['provider']},
                   user_id=g.current_user.id)
        db.session.commit()
        return {'session_id': conv.session_id, 'reply': result['text'], 'answer_type': result['answer_type'],
                'label': LABELS.get(result['answer_type'], ''), 'provider': result['provider']}, 200


@ns.route('/conversations/<string:session_id>')
class Conversation(Resource):
    @permission_required('ai:use')
    def get(self, session_id):
        c = _own_conversation(session_id)
        return {'session_id': c.session_id,
                'messages': [{'role': m.role, 'content': m.content, 'answer_type': m.answer_type,
                              'created_at': m.created_at.isoformat()} for m in c.messages]}, 200
