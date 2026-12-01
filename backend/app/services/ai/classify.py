"""Decide what KIND of question this is (pure). The result controls both the
answer label and which data may be shown to a provider (data minimisation)."""
import re

PROJECTION = re.compile(r'\b(project|projection|projected|retire|retirement|future|estimate|'
                        r'will i (get|have|receive)|how much will|simulat|forecast|what if|'
                        r'when i (stop|am) (working|old)|in \d+ years)', re.I)
NAVIGATION = re.compile(r'\b(where (do|can|is|are)|how (do|can|to) i? ?(find|see|view|download|get|change|log|open|update|edit|reset)|'
                        r'navigate|which page|which tab|menu|button|log ?in|password|download|export|pdf|excel)', re.I)
ACCOUNT = re.compile(
    r"\bmy\s+(?:\w+\s+){0,2}(balance|account|contributions?|statement|pension|deposits?|history|"
    r"transactions?|savings|pot|money|funds?)\b"
    r"|\bhow much\b.*\b(i have|i've|do i have|have i|saved|in my|is my|is in)\b"
    r"|\b(current|check|show|view|see|tell me|what('s| is)( the)?)\b.*\bbalance\b.*\b(my|me|now|today|current)\b"
    r"|\b(current|my|check|show|tell me)\b.*\bbalance\b"
    r"|\bam i up to date\b|\b(missing|pending|unverified)\b.*\bcontribution|\b(latest|last|recent) contribution", re.I)
# questions about someone else's data are never answered (and never get account data)
_OTHERS_NAME = re.compile(r"\b[A-Z][a-z]+'?s\s+(balance|account|salary|pension|contributions?)\b"
                          r"|\b[A-Z][a-z]+ [A-Z][a-z]+\b.*\b(balance|account|salary|pension)\b")   # case-sensitive
ACTION = re.compile(r"\b(withdraw|transfer|send|move|pay out|cash out|deposit|top ?up|add|change|edit|delete|"
                    r"reset|approve|verify|reject)\b.*\b(money|funds?|balance|contribution|account|pension|"
                    r"salary|my details|rules?)\b", re.I)
FOLLOW_UP = re.compile(r"\b(it|that|this|those|them|again|more|why|how much|and|what about|explain|details|"
                       r"breakdown|really|exactly|so)\b", re.I)


def asks_about_others(text: str) -> bool:
    t = text or ''
    if re.search(r'\bmy\b', t, re.I) and not re.search(r'\b(all|every|list)\b', t, re.I):
        return False
    return bool(_OTHERS_NAME.search(t) or re.search(
        r"\b(all|every|other|another|someone|somebody|everyone)\b.*\b(members?|people|users?|employees?|balances?|salar(y|ies))\b"
        r"|\b(his|her|their)\s+(balance|account|salary|pension|contributions?)\b|\blist (all|every)\b", t, re.I))


def _classify_one(t: str) -> str:
    if asks_about_others(t):
        return 'general'
    if PROJECTION.search(t):
        return 'projection'
    if NAVIGATION.search(t):
        return 'navigation'
    if ACTION.search(t):
        return 'general'          # requests to change things are refused by the fallback/provider rules
    if ACCOUNT.search(t):
        return 'account'
    return 'general'


def classify_question(text: str, history=None) -> str:
    t = text or ''
    kind = _classify_one(t)
    # Short follow-ups ("how much is it?", "why?") inherit the topic of the previous question.
    if kind == 'general' and history and len(t.split()) <= 7 and FOLLOW_UP.search(t) \
            and not asks_about_others(t):
        for m in reversed(history):
            if m.get('role') == 'user':
                prev = _classify_one(m.get('content') or '')
                if prev in ('account', 'projection'):
                    return prev
                break
    return kind
