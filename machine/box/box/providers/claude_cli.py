# Flags and stream-json parsing ported from androoAGI/starnet sidecar/providers/claude-cli.js
# (commit d540d50, MIT, (c) 2026 Andrew Sims). See ../../NOTICE.
"""T4: Claude via `claude -p` on the Pro subscription login, tools/MCP/slash/settings all off.

Stops with `billing` unless the init line proves a subscription login (apiKeySource == "none").
"""
import json
import os
import subprocess
import tempfile

from box.errorclass import is_quota_exhausted
from box.providers import ProviderError, Reply, Unavailable, clean_env
from box.providers.codex_exec import subprocess_runner

# API keys, endpoint overrides and cloud-provider switches (Bedrock/Vertex bill outside the Pro login)
DROP_PREFIXES = ('ANTHROPIC_', 'CLAUDE_CODE_USE_', 'AWS_BEARER_TOKEN_BEDROCK')
NO_TOOLS_ARGS = ['--tools', '', '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
                 '--disable-slash-commands', '--setting-sources', '', '--no-session-persistence']


def check_args(args):
    n = len(NO_TOOLS_ARGS)
    if not any(args[i:i + n] == NO_TOOLS_ARGS for i in range(len(args))):
        raise ProviderError('claude: argomenti senza i flag "nessun tool", avvio rifiutato', code='local_error')


def parse_stream(stdout):
    """-> dict(api_key_source, api_error, result, quota)."""
    st = {'api_key_source': None, 'api_error': '', 'result': None, 'quota': None}
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith('{'):
            continue
        try:
            j = json.loads(line)
        except ValueError:
            continue
        t = j.get('type')
        if t == 'system' and j.get('subtype') == 'init':
            st['api_key_source'] = None if j.get('apiKeySource') is None else str(j['apiKeySource'])
        elif t == 'assistant' and j.get('error'):
            st['api_error'] = str(j['error'])
        elif t == 'rate_limit_event' and isinstance(j.get('rate_limit_info'), dict):
            st['quota'] = j['rate_limit_info']
        elif t == 'result':
            st['result'] = j
    return st


def failure(st, message, detail=''):
    if st['api_error'] == 'authentication_failed':
        return ProviderError('Claude Code non loggato: ' + str(message or '')[:200], status=401)
    if st['api_error'] == 'rate_limit':
        return ProviderError('Claude Code usage limit reached: ' + str(message or 'rate limited')[:300],
                             status=429, code='usage_limit_reached')
    text = str(message or '')
    if is_quota_exhausted(text.lower()):   # limit wording is needed by the classifier, not content
        return ProviderError('Claude Code usage limit reached: ' + text[:200])
    return ProviderError(f'Claude Code error ({detail or "unknown"})')


class Claude:
    def __init__(self, bin='claude', timeout_s=300, runner=subprocess_runner):
        self.bin = bin
        self.timeout_s = timeout_s
        self.runner = runner

    def build_args(self, model, sys_file):
        args = [self.bin, '-p', '--output-format', 'stream-json', '--verbose'] + NO_TOOLS_ARGS
        if model:
            args += ['--model', model]
        return args + ['--system-prompt-file', sys_file]

    def call(self, system, prompt, model):
        with tempfile.TemporaryDirectory(prefix='box-claude-') as cwd:
            sys_file = os.path.join(cwd, 'system.txt')
            with open(sys_file, 'w', encoding='utf-8') as f:
                f.write(system)
            os.chmod(sys_file, 0o600)
            args = self.build_args(model, sys_file)
            check_args(args)
            try:
                rc, stdout, stderr = self.runner(args, prompt, clean_env(DROP_PREFIXES), cwd, self.timeout_s)
            except FileNotFoundError:
                raise Unavailable(f'CLI "{self.bin}" non installata')
            except subprocess.TimeoutExpired:
                raise ProviderError('claude -p timed out', code='ETIMEDOUT')
        st = parse_stream(stdout)
        if st['api_key_source'] != 'none':
            # not a subscription login (or not provable): never use an answer billed on an API key
            raise ProviderError(f'claude: autenticazione non da abbonamento (apiKeySource={st["api_key_source"]})',
                                code='billing')
        res = st['result']
        if not res:
            tail = ' '.join((stderr or '').strip().splitlines()[-3:])[:400]
            raise ProviderError(f'claude uscito con codice {rc} senza risposta' + (f': {tail}' if tail else ''))
        u = res.get('usage') or {}
        tin = sum(int(u.get(k) or 0) for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
        tout = int(u.get('output_tokens') or 0)
        if res.get('is_error') or (res.get('subtype') and res.get('subtype') != 'success'):
            e = failure(st, res.get('result'), res.get('subtype'))
            e.tokens = (tin, tout)
            e.quota = st['quota']
            raise e
        return Reply(text=str(res.get('result') or '').strip(), tokens_in=tin, tokens_out=tout, model=model,
                     quota=st['quota'])
