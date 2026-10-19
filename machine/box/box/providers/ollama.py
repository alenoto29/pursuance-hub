"""T1 + router: local Ollama over HTTP (urllib). num_ctx is always explicit."""
import json
import re
import socket
import urllib.error
import urllib.request

from box.providers import ProviderError, Reply, Unavailable

OOM_RE = re.compile(r'out of memory|requires more system memory|insufficient memory|failed to allocate|unable to allocate|cudamalloc', re.I)
THINK_RE = re.compile(r'<think>.*?</think>', re.S)


def urllib_transport(url, payload, timeout):
    """POST json (or GET when payload is None) -> parsed json. Maps failures to box errors."""
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors='replace')
        try:
            body = json.loads(raw)
        except ValueError:
            body = {'error': raw}
        msg = body['error'] if isinstance(body, dict) and isinstance(body.get('error'), str) else raw
        raise ProviderError(f'ollama http {e.code}: {msg}'[:500], status=e.code,
                            body={'error': {'message': msg}}, local_memory=bool(OOM_RE.search(msg or '')))
    except urllib.error.URLError as e:
        if isinstance(e.reason, (socket.timeout, TimeoutError)):
            raise ProviderError('ollama timed out', code='ETIMEDOUT')
        raise Unavailable(f'Ollama non raggiungibile a {url} ({e.reason})')
    except (socket.timeout, TimeoutError):
        raise ProviderError('ollama timed out', code='ETIMEDOUT')
    except ConnectionError as e:
        raise Unavailable(f'Ollama non raggiungibile a {url} ({e})')


class Ollama:
    def __init__(self, url, timeout_s=180, timeout_think_s=300, transport=urllib_transport):
        self.url = url.rstrip('/')
        self.timeout_s = timeout_s
        self.timeout_think_s = timeout_think_s
        self.transport = transport

    def chat(self, model, num_ctx, system, prompt, think=False, want_json=False):
        if not isinstance(num_ctx, int) or num_ctx <= 0:
            raise ProviderError('num_ctx mancante per il modello Ollama', code='local_error')
        payload = {
            'model': model,
            'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': prompt}],
            'stream': False,
            'think': bool(think),
            'options': {'num_ctx': num_ctx},
        }
        if want_json:
            payload['format'] = 'json'
        r = self.transport(self.url + '/api/chat', payload, self.timeout_think_s if think else self.timeout_s)
        if isinstance(r, dict) and r.get('error'):
            msg = str(r['error'])
            raise ProviderError('ollama: ' + msg, local_memory=bool(OOM_RE.search(msg)))
        text = THINK_RE.sub('', ((r.get('message') or {}).get('content') or '')).strip()
        return Reply(text=text, tokens_in=int(r.get('prompt_eval_count') or 0),
                     tokens_out=int(r.get('eval_count') or 0), model=model)

    def decide(self, model, num_ctx, state, question, criteria, instructions):
        """Decision model via /v1/systemone -> (choice, confidence, tokens_in)."""
        payload = {
            'model': model,
            'options': {'num_ctx': num_ctx},
            'state': state,
            'questions': {question: {'type': 'choice', 'instructions': instructions, 'criteria': criteria}},
        }
        r = self.transport(self.url + '/v1/systemone', payload, self.timeout_s)
        if isinstance(r, dict) and r.get('error'):
            raise ProviderError('ollama systemone: ' + str(r['error']))
        a = ((r.get('answers') or {}).get(question) or {})
        return a.get('choice'), float(a.get('confidence') or 0.0), int((r.get('usage') or {}).get('input_tokens') or 0)

    def version(self):
        return self.transport(self.url + '/api/version', None, 5).get('version')

    def installed(self):
        return [m.get('name') for m in self.transport(self.url + '/api/tags', None, 5).get('models', [])]
