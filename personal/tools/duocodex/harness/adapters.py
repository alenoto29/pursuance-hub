"""Native Codex JSON-RPC and official Gemini CLI ACP v1 transports.

No credentials are read. Every engine has explicit isolated state. Protocol errors
and timeouts are redacted and never cause replay or provider/model substitution.
"""
import asyncio
import json
import os
from pathlib import Path
import signal

from .coordinator import AdmissionError, Policy, QuotaDenied
from quota import normalize

MAX_FRAME = 1024 * 1024


class StdioRPC:
    def __init__(self, argv, cwd, env, *, approval=None, events=None, timeout=30):
        self.argv, self.cwd, self.env = argv, cwd, env
        self.approval, self.events, self.timeout = approval, events, timeout
        self.pending, self.handlers, self.sequence = {}, set(), 0
        self.process, self.reader = None, None
        self.write_lock = asyncio.Lock()

    async def start(self):
        self.process = await asyncio.create_subprocess_exec(*self.argv, cwd=str(self.cwd), env=self.env,
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL, limit=MAX_FRAME, start_new_session=True)
        self.reader = asyncio.create_task(self.read())

    async def send(self, message):
        raw = (json.dumps(message) + '\n').encode()
        if len(raw) > MAX_FRAME:
            raise AdmissionError('Provider frame exceeds limit')
        async with asyncio.timeout(self.timeout):
            async with self.write_lock:
                self.process.stdin.write(raw)
                await self.process.stdin.drain()

    async def call(self, method, params=None):
        if len(self.pending) >= 64:
            raise AdmissionError('Provider request budget exceeded')
        self.sequence += 1
        request_id = self.sequence
        future = asyncio.get_running_loop().create_future()
        self.pending[request_id] = future
        try:
            async with asyncio.timeout(self.timeout):
                await self.send({'jsonrpc': '2.0', 'id': request_id, 'method': method, 'params': params or {}})
                return await future
        except asyncio.TimeoutError:
            raise AdmissionError(f'Provider timeout: {method}; no replay') from None
        finally:
            self.pending.pop(request_id, None)

    async def reply(self, message):
        try:
            if not self.approval:
                raise AdmissionError('Unsupported provider request')
            result = await asyncio.wait_for(self.approval(message), self.timeout)
            await self.send({'jsonrpc': '2.0', 'id': message['id'], 'result': result})
        except (Exception, asyncio.CancelledError):
            try:
                await self.send({'jsonrpc': '2.0', 'id': message['id'], 'error': {
                    'code': -32601, 'message': 'Request denied by session policy'}})
            except Exception:
                pass

    async def read(self):
        try:
            while raw := await self.process.stdout.readline():
                if len(raw) > MAX_FRAME:
                    raise ValueError('Oversize provider frame')
                message = json.loads(raw)
                if not isinstance(message, dict):
                    raise ValueError('Invalid provider frame')
                if 'method' in message:
                    if 'id' in message:
                        if len(self.handlers) >= 16:
                            raise ValueError('Provider request flood')
                        task = asyncio.create_task(self.reply(message))
                        self.handlers.add(task)
                        task.add_done_callback(self.handlers.discard)
                    elif self.events:
                        # Event callbacks must be immediate; no I/O is awaited here.
                        self.events(message)
                else:
                    future = self.pending.get(message.get('id'))
                    if future is not None and not future.done():
                        if 'error' in message:
                            info = message['error'].get('data', {})
                            error_type = info.get('codexErrorInfo') if isinstance(info, dict) else None
                            failure = QuotaDenied if error_type == 'usageLimitExceeded' else AdmissionError
                            future.set_exception(failure('Provider rejected request; private payload redacted'))
                        else:
                            future.set_result(message.get('result', {}))
        except (Exception, asyncio.CancelledError):
            pass
        finally:
            for future in self.pending.values():
                if not future.done():
                    future.set_exception(AdmissionError('Provider disconnected; outcome may be unknown; no replay'))

    async def close(self):
        if not self.process:
            return
        # Kill the owned group even when the leader has exited (descendants may remain).
        for signum in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(self.process.pid, signum)
            except ProcessLookupError:
                break
            try:
                await asyncio.wait_for(self.process.wait(), 1)
            except asyncio.TimeoutError:
                continue
            if signum == signal.SIGTERM:
                # A leader exiting is not proof all descendants have exited.
                continue
        for task in self.handlers:
            task.cancel()
        if self.handlers:
            await asyncio.gather(*list(self.handlers), return_exceptions=True)
        if self.reader:
            self.reader.cancel()
            await asyncio.gather(self.reader, return_exceptions=True)
        if self.process.stdin:
            self.process.stdin.close()
        self.process = None


def engine_env(home):
    # Do not inherit provider keys, endpoint overrides, proxy tokens, shell startup,
    # plugin credentials or paid cloud auth. Native auth remains engine-owned.
    return {'PATH': os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': str(home),
            'LANG': 'en_US.UTF-8', 'TMPDIR': str(home / 'tmp')}


class CodexAdapter:
    provider = 'codex'
    capabilities = ('native-policy', 'checkpoint', 'approval', 'cancel')

    def __init__(self, binary, home, workspace, owner, model, policy=Policy(), *, approval=None, timeout=30):
        self.binary, self.home = str(binary), Path(home).resolve()
        self.workspace = Path(workspace).resolve(strict=True)
        self.owner, self.model, self.policy = owner, model, policy
        self.approval, self.timeout = approval, timeout
        self.rpc, self.thread, self.turn = None, None, None
        self.running = False
        self.completions = {}
        self.quota = None
        self.quota_unverified = False

    def check_quota(self):
        if self.quota_unverified:
            raise AdmissionError('Quota update unverified; refresh before admission')
        if self.quota is None or self.quota.permission is not True:
            if self.quota and self.quota.permission is False:
                raise QuotaDenied('Authoritative included quota denial')
            raise AdmissionError('Ordinary included quota permission unavailable')
        if any(w['remaining'] <= 0 or w['blocked'] for w in self.quota.windows):
            raise QuotaDenied('Required included quota window denied')

    def validate_policy(self):
        if self.policy.network or self.model == 'auto' or not self.model:
            raise AdmissionError('Codex adapter supports explicit model and native restricted network policy')
        if self.home.is_relative_to(self.workspace):
            raise AdmissionError('Engine state must be outside workspace')

    async def on_approval(self, message):
        if message['method'] not in ('item/commandExecution/requestApproval', 'item/fileChange/requestApproval'):
            raise AdmissionError('Unsupported native request')
        params = message.get('params', {})
        if (not self.running or not self.thread or not self.turn
                or params.get('threadId') != self.thread or params.get('turnId') != self.turn):
            raise AdmissionError('Approval belongs to another session')
        if self.policy.approvals == 'never' or not self.approval:
            return {'decision': 'decline'}
        decision = await self.approval(message)
        if decision not in ('accept', 'decline', 'cancel'):
            raise AdmissionError('Invalid native approval decision')
        return {'decision': decision}

    def on_event(self, message):
        if message.get('method') == 'account/rateLimits/updated':
            try:
                self.quota = normalize(message.get('params', {}), 'codex', self.owner,
                                       previous=self.quota, sparse=True)
                # A sparse notification cannot repair uncertainty introduced by
                # foreign/malformed state; only a full authoritative open can.
            except (ValueError, TypeError, AttributeError):
                # Retain known denial through malformed/foreign notifications.
                self.quota_unverified = True
            return
        if message.get('method') == 'turn/started' and self.running and self.turn is None:
            p = message.get('params', {})
            if p.get('threadId') == self.thread:
                turn_id = p.get('turn', {}).get('id')
                if isinstance(turn_id, str) and turn_id:
                    self.turn = turn_id
        if message.get('method') == 'turn/completed' and self.running:
            p = message.get('params', {})
            if p.get('threadId') == self.thread and len(self.completions) < 32:
                turn = p['turn']
                self.completions[turn['id']] = turn

    async def open(self):
        self.validate_policy()
        self.home.mkdir(parents=True, exist_ok=True, mode=0o700)
        (self.home / 'tmp').mkdir(exist_ok=True, mode=0o700)
        env = engine_env(self.home)
        env['CODEX_HOME'] = str(self.home)
        self.rpc = StdioRPC([self.binary, 'app-server', '--stdio'], self.workspace, env,
                            approval=self.on_approval, events=self.on_event, timeout=self.timeout)
        await self.rpc.start()
        await self.rpc.call('initialize', {'clientInfo': {'name': 'duocodex_coordinator', 'version': '0.2'}})
        await self.rpc.send({'method': 'initialized', 'params': {}})
        config = (await self.rpc.call('config/read', {'cwd': str(self.workspace), 'includeLayers': False})).get('config')
        providers = config.get('model_providers') if isinstance(config, dict) else None
        if (not isinstance(config, dict)
                or any(config.get(key) for key in ('openai_base_url', 'chatgpt_base_url'))
                or (providers is not None and (not isinstance(providers, dict) or 'openai' in providers))):
            raise AdmissionError('Customized provider endpoint or configuration unverified; no paid fallback')
        result = await self.rpc.call('account/read', {'refreshToken': False})
        if result.get('account', {}).get('type') != 'chatgpt':
            raise AdmissionError('ChatGPT native sign-in required; paid API fallback forbidden')
        limits = await self.rpc.call('account/rateLimits/read')
        if limits.get('accountId') != self.owner:
            raise AdmissionError('Authoritative quota owner missing or mismatched')
        if limits.get('ordinaryUsageAllowed') is False:
            raise QuotaDenied('Authoritative included quota denial')
        try:
            self.quota = normalize(limits, 'codex', self.owner)
            self.quota_unverified = False
            self.check_quota()
        except (ValueError, TypeError):
            raise AdmissionError('Required included quota window unavailable') from None
        # Native thread configuration, preserving native shell/files/approvals.
        response = await self.rpc.call('thread/start', {'cwd': str(self.workspace), 'model': self.model,
                    'modelProvider': 'openai', 'allowProviderModelFallback': False,
                    'sandbox': self.policy.sandbox, 'approvalPolicy': self.policy.approvals,
                    'approvalsReviewer': 'user'})
        self.thread = response['thread']['id']
        if response.get('model') != self.model or response.get('modelProvider') != 'openai':
            raise AdmissionError('Engine selected another model; no silent substitution')
        sandbox = response.get('sandbox', {})
        expected = 'readOnly' if self.policy.sandbox == 'read-only' else 'workspaceWrite'
        if (not isinstance(sandbox, dict) or sandbox.get('type') != expected
                or sandbox.get('networkAccess') is not False
                or response.get('approvalPolicy') != self.policy.approvals
                or response.get('approvalsReviewer') != 'user'
                or response.get('cwd') != str(self.workspace)):
            raise AdmissionError('Effective native policy differs from admitted session')
        roots = sandbox.get('writableRoots', [])
        if (not isinstance(roots, list) or any(not isinstance(root, str)
                or not Path(root).is_absolute() or Path(root).resolve() != self.workspace for root in roots)):
            raise AdmissionError('Unreviewed native writable roots')

    async def run(self, prompt):
        self.check_quota()
        if self.running:
            raise AdmissionError('Native turn already active')
        self.running, self.turn = True, None
        self.completions.clear()
        try:
            response = await self.rpc.call('turn/start', {'threadId': self.thread, 'model': self.model,
                           'input': [{'type': 'text', 'text': prompt}]})
            turn_id = response['turn']['id']
            if not isinstance(turn_id, str) or not turn_id or (self.turn is not None and self.turn != turn_id):
                raise AdmissionError('Native turn identity unverified; no replay')
            self.turn = turn_id
            deadline = asyncio.get_running_loop().time() + self.timeout
            while self.turn not in self.completions:
                if self.rpc.process.returncode is not None or asyncio.get_running_loop().time() >= deadline:
                    raise AdmissionError('Native completion unverified; no replay')
                await asyncio.sleep(.01)
            result = self.completions.pop(self.turn)
            if result.get('status') != 'completed':
                raise AdmissionError('Native turn incomplete; reconcile effects before continuing')
            return {'threadId': self.thread, 'turnId': self.turn, 'status': 'completed'}
        finally:
            self.running = False

    async def cancel(self):
        if self.thread and self.turn:
            await self.rpc.call('turn/interrupt', {'threadId': self.thread, 'turnId': self.turn})

    async def close(self):
        if self.rpc:
            await self.rpc.close()


class GeminiAdapter:
    """Official ACP v1 integration. Inference remains gated by an unresolved
    upstream no-model-fallback contract, not by fake success or an opt-out flag.
    Native login must happen separately in the explicitly selected CLI home.
    """
    provider = 'gemini'
    capabilities = ('checkpoint', 'cancel', 'approval')
    inference_blocker = 'Gemini model fallback/policy provenance not verified for a pinned release'

    def __init__(self, binary, home, workspace, owner, model, policy=Policy(), *, approval=None, timeout=30):
        self.binary, self.home = str(binary), Path(home).resolve()
        self.workspace = Path(workspace).resolve(strict=True)
        self.owner, self.model, self.policy = owner, model, policy
        self.approval, self.timeout = approval, timeout
        self.rpc, self.session_id = None, None
        self.agent_capabilities, self.auth_methods = {}, []

    def validate_policy(self):
        # ACP permission prompts alone are not filesystem confinement. Fail closed
        # until a tested native sandbox mapping and no-fallback release exist.
        raise AdmissionError(self.inference_blocker)

    async def probe(self):
        """Protocol-only capability discovery; does not authenticate or infer.
        This explicit operation uses an isolated home, never the user's default.
        """
        if self.home.is_relative_to(self.workspace):
            raise AdmissionError('Engine state must be outside workspace')
        self.home.mkdir(parents=True, exist_ok=True, mode=0o700)
        (self.home / 'tmp').mkdir(exist_ok=True, mode=0o700)
        env = engine_env(self.home)
        env['GEMINI_CLI_HOME'] = str(self.home)
        self.rpc = StdioRPC([self.binary, '--acp', '--model', self.model], self.workspace, env,
                            approval=self.on_approval, timeout=self.timeout)
        try:
            await self.rpc.start()
            result = await self.rpc.call('initialize', {'protocolVersion': 1,
                'clientCapabilities': {'fs': {'readTextFile': False, 'writeTextFile': False}, 'terminal': False},
                'clientInfo': {'name': 'duocodex', 'version': '0.2'}})
            if result.get('protocolVersion') != 1:
                raise AdmissionError('Unsupported ACP protocol version')
            source = result.get('agentCapabilities', {})
            if not isinstance(source, dict) or not isinstance(result.get('authMethods', []), list):
                raise AdmissionError('Invalid ACP capability metadata')
            # Probe output is diagnostic data: never pass unknown provider fields
            # or arbitrary strings through to the terminal/exported diagnostics.
            self.agent_capabilities = {}
            if type(source.get('loadSession')) is bool:
                self.agent_capabilities['loadSession'] = source['loadSession']
            for group, keys in (('promptCapabilities', ('image', 'audio', 'embeddedContext')),
                                ('mcpCapabilities', ('http', 'sse'))):
                if isinstance(source.get(group), dict):
                    self.agent_capabilities[group] = {key: source[group][key] for key in keys
                                                      if type(source[group].get(key)) is bool}
            self.auth_methods = [m['id'] for m in result.get('authMethods', []) if isinstance(m, dict)
                                 and m.get('id') in ('oauth-personal', 'gemini-api-key', 'vertex-ai')]
            return {'protocolVersion': 1, 'capabilities': self.agent_capabilities,
                    'authMethods': self.auth_methods, 'quota': 'unknown', 'inferenceEnabled': False,
                    'blocker': self.inference_blocker}
        finally:
            await self.close()

    async def on_approval(self, message):
        if message['method'] != 'session/request_permission' or message.get('params', {}).get('sessionId') != self.session_id:
            raise AdmissionError('Unsupported or foreign ACP request')
        if self.policy.approvals == 'never' or not self.approval:
            return {'outcome': {'outcome': 'cancelled'}}
        options = message['params'].get('options', [])
        choice = await self.approval(message)
        if choice not in [o.get('optionId') for o in options if o.get('kind') in ('allow_once', 'reject_once')]:
            return {'outcome': {'outcome': 'cancelled'}}
        return {'outcome': {'outcome': 'selected', 'optionId': choice}}

    async def open(self):
        self.validate_policy()

    async def run(self, prompt):
        self.validate_policy()

    async def cancel(self):
        if self.rpc and self.session_id:
            await self.rpc.send({'jsonrpc': '2.0', 'method': 'session/cancel', 'params': {'sessionId': self.session_id}})

    async def close(self):
        if self.rpc:
            await self.rpc.close()


class SimulatedAdapter:
    provider = 'simulated'
    capabilities = ('native-policy', 'checkpoint', 'approval', 'cancel')

    def __init__(self, home, workspace, owner, model='simulated-v1', policy=Policy(), *, scenario='complete', approval=None):
        self.home, self.workspace = Path(home), Path(workspace).resolve(strict=True)
        self.owner, self.model, self.policy = owner, model, policy
        self.scenario, self.approval = scenario, approval
        self.attempts, self.closed = 0, False
        self.cancelled = asyncio.Event()

    def validate_policy(self):
        if self.scenario == 'unsupported-policy':
            raise AdmissionError('Unsupported session policy')

    async def open(self):
        if self.scenario == 'process-loss-before-submit':
            raise AdmissionError('Engine unavailable')

    async def run(self, prompt):
        self.attempts += 1
        if self.scenario in ('outcome-unknown', 'process-loss'):
            raise AdmissionError('Disconnected after possible effects')
        if self.scenario == 'quota-exhausted':
            raise QuotaDenied('Quota denied after admission')
        if self.scenario == 'approval-wait':
            if self.policy.approvals == 'never' or not self.approval:
                return {'status': 'completed', 'approval': 'denied'}
            approved = await self.approval({'owner': self.owner, 'workspace': str(self.workspace)})
            if not approved:
                return {'status': 'completed', 'approval': 'denied'}
        if self.scenario == 'cancel-wait':
            await self.cancelled.wait()
            raise AdmissionError('Cancelled; effects unverified')
        return {'status': 'completed', 'workspace': str(self.workspace)}

    async def cancel(self):
        self.cancelled.set()

    async def close(self):
        self.closed = True
