"""T3: Codex via `codex exec` on a ChatGPT login (one CODEX_HOME per account).

Always `--sandbox read-only --ephemeral --skip-git-repo-check`: the local Codex config runs
danger-full-access + approval never, so without the explicit flag a job could write anywhere.
No device-code login, no OPENAI_API_KEY in the child (no API billing).
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from box.providers import ProviderError, Reply, Unavailable, clean_env

# same list as duocodex core.account_env: keys and endpoint overrides that bypass the ChatGPT login
DROP_PREFIXES = ('OPENAI_', 'CODEX_API_', 'ANTHROPIC_', 'AWS_', 'GOOGLE_', 'AZURE_', 'GEMINI_', 'OPENROUTER_')
DROP_NAMES = ('CODEX_ACCESS_TOKEN', 'CHATGPT_BASE_URL', 'MODEL_PROVIDER')
FORBIDDEN = ('danger-full-access', 'workspace-write', '--dangerously-bypass-approvals-and-sandbox',
             '--full-auto', '--approve-for-me')


def subprocess_runner(args, stdin, env, cwd, timeout):
    p = subprocess.run(args, input=stdin, env=env, cwd=cwd, timeout=timeout, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def check_args(args):
    """Refuse to start unless the sandbox is explicitly read-only."""
    pairs = list(zip(args, args[1:]))
    if ('--sandbox', 'read-only') not in pairs:
        raise ProviderError('codex: argomenti senza "--sandbox read-only", avvio rifiutato', code='local_error')
    bad = [a for a in args if a in FORBIDDEN]
    if bad or '--ephemeral' not in args or '--skip-git-repo-check' not in args:
        raise ProviderError(f'codex: argomenti non sicuri {bad or args}', code='local_error')


def find_rate_limits(obj):
    """First `rate_limits` dict anywhere in an event (shape seen in Codex session logs)."""
    if isinstance(obj, dict):
        if isinstance(obj.get('rate_limits'), dict):
            return obj['rate_limits']
        for v in obj.values():
            r = find_rate_limits(v)
            if r:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = find_rate_limits(v)
            if r:
                return r
    return None


def parse_events(stdout):
    """-> (last agent message, tokens_in, tokens_out, error message or None, rate_limits or None)."""
    text, tin, tout, err, limits = '', 0, 0, None, None
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith('{'):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        t = ev.get('type')
        if t == 'turn.completed':
            u = ev.get('usage') or {}
            tin += int(u.get('input_tokens') or 0)
            tout += int(u.get('output_tokens') or 0)
        elif t == 'item.completed' and (ev.get('item') or {}).get('type') == 'agent_message':
            text = (ev['item'].get('text') or '').strip()
        elif t == 'error':
            err = str(ev.get('message') or 'codex error')
        elif t == 'turn.failed':
            err = str((ev.get('error') or {}).get('message') or err or 'codex turn failed')
        limits = find_rate_limits(ev) or limits
    return text, tin, tout, err, limits


def to_error(message):
    """A Codex error string (often a JSON body) -> ProviderError the classifier understands."""
    body = None
    s = message.strip()
    i = s.find('{')
    if i >= 0:
        try:
            body = json.loads(s[i:])
        except ValueError:
            body = None
    status = None
    e = body.get('error', body) if isinstance(body, dict) else {}
    if isinstance(e, dict) and e.get('type') == 'usage_limit_reached':
        status = 429
    return ProviderError('codex: ' + s[:400], status=status, body=body if isinstance(body, dict) else None)


class Codex:
    def __init__(self, bin='codex', timeout_s=300, runner=subprocess_runner):
        self.bin = bin
        self.timeout_s = timeout_s
        self.runner = runner

    def build_args(self, model, out_file):
        args = [self.bin, 'exec', '--sandbox', 'read-only', '--skip-git-repo-check', '--ephemeral',
                '--json', '-o', out_file]
        if model:
            args += ['-m', model]
        return args + ['-']

    def env(self, home):
        env = clean_env(DROP_PREFIXES, DROP_NAMES)
        env['CODEX_HOME'] = str(home)
        return env

    def call(self, home, system, prompt, model=''):
        home = Path(os.path.expanduser(home))
        if not home.is_dir():
            raise Unavailable(f'home Codex non trovata: {home.name}')
        with tempfile.TemporaryDirectory(prefix='box-codex-') as cwd:
            out_file = os.path.join(cwd, 'last.txt')
            args = self.build_args(model, out_file)
            check_args(args)
            stdin = f'{system}\n\n---\n\n{prompt}' if system else prompt
            try:
                rc, stdout, stderr = self.runner(args, stdin, self.env(home), cwd, self.timeout_s)
            except FileNotFoundError:
                raise Unavailable(f'CLI "{self.bin}" non installata')
            except subprocess.TimeoutExpired:
                raise ProviderError('codex exec timed out', code='ETIMEDOUT')
            text, tin, tout, err, limits = parse_events(stdout)
            try:
                final = Path(out_file).read_text().strip()
            except OSError:
                final = ''
        if err or rc != 0:
            e = to_error(err or (stderr or '').strip()[-400:] or f'codex exited {rc}')
            e.quota = limits
            raise e
        return Reply(text=final or text, tokens_in=tin, tokens_out=tout, model=model, quota=limits)
