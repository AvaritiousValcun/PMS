"""Provider-independent LLM layer. Add a provider by subclassing Provider."""
import json
import urllib.request
import urllib.error


class AIProviderError(Exception):
    pass


class Provider:
    name = 'base'

    def complete(self, system: str, messages: list) -> str:
        raise NotImplementedError


def _urllib_post(url, headers, body: bytes, timeout):
    req = urllib.request.Request(url, data=body, headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:                       # network, DNS, timeout
        raise AIProviderError(f'Request failed: {type(e).__name__}')


class AnthropicProvider(Provider):
    name = 'anthropic'
    URL = 'https://api.anthropic.com/v1/messages'

    def __init__(self, api_key: str, model: str, timeout: int = 20, http_post=None):
        self.api_key, self.model, self.timeout = api_key, model, timeout
        self._post = http_post or _urllib_post

    def build_request(self, system, messages):
        headers = {'x-api-key': self.api_key, 'anthropic-version': '2023-06-01',
                   'content-type': 'application/json'}
        body = json.dumps({'model': self.model, 'max_tokens': 600, 'system': system,
                           'messages': messages}).encode()
        return self.URL, headers, body

    def complete(self, system, messages):
        url, headers, body = self.build_request(system, messages)
        status, raw = self._post(url, headers, body, self.timeout)
        if status != 200:
            raise AIProviderError(f'Provider returned HTTP {status}')   # never echo the body/key
        try:
            blocks = json.loads(raw)['content']
            text = ''.join(b.get('text', '') for b in blocks if b.get('type') == 'text').strip()
        except (ValueError, KeyError, TypeError):
            raise AIProviderError('Malformed provider response')
        if not text:
            raise AIProviderError('Empty provider response')
        return text


def get_provider(name: str, api_key: str, model: str):
    """Returns a Provider, or None meaning 'use the built-in fallback'."""
    if name == 'anthropic' and api_key:
        return AnthropicProvider(api_key, model or 'claude-sonnet-5-5')
    return None
