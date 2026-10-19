"""Native Codex JSON-RPC bridge with managed-account routing; never logs payloads."""
import asyncio
import json
from pathlib import Path
import sys
import time
from websockets.exceptions import ConnectionClosed

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import account_env, private_dir, save
from quota import normalize, select_account
from storage import atomic_auth, managed_credentials, reconcile_auth
from supervisor import close_process

MAX_MESSAGE = 4 * 1024 * 1024
PROBE_TIMEOUT = 3
UNSUPPORTED = {'thread/realtime/start', 'thread/realtime/appendAudio', 'thread/realtime/appendText', 'thread/goal/set', 'thread/goal/resume'}
PRIVATE_ID = 'duocodex/internal/'
METHODS = json.loads((Path(__file__).parent / 'methods.json').read_text())['methods']
INFERENCE = {method for method, kind in METHODS.items() if kind == 'admission'}
PREPARATION = {'thread/start', 'thread/resume', 'thread/fork'}


class Backend:
    def __init__(self, binary, home, notify, cwd=None):
        self.binary, self.home, self.notify = str(binary), home, notify
        self.cwd = str(cwd) if cwd else None
        self.pending, self.sequence = {}, 0
        self.process = None
        self.reader = None
        self.write_lock = asyncio.Lock()

    async def start(self):
        env = account_env(self.home)
        # Ordinary account/read must never reload a different owner.
        log_path = self.home / 'backend.log'
        self.log = log_path.open('ab')
        log_path.chmod(0o600)
        self.process = await asyncio.create_subprocess_exec(
            self.binary, 'app-server', '--stdio', env=env,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=self.log, limit=MAX_MESSAGE, cwd=self.cwd, start_new_session=True)
        self.reader = asyncio.create_task(self.read())

    async def read(self):
        try:
            while raw := await self.process.stdout.readline():
                message = json.loads(raw)
                request_id = message.get('id')
                if 'method' not in message and isinstance(request_id, str) and request_id.startswith(PRIVATE_ID):
                    future = self.pending.get(request_id)
                    if future is not None and not future.done():
                        if 'error' in message:
                            future.set_exception(RuntimeError('Backend RPC rejected: ' + str(message['error'].get('code', 'unknown'))))
                        else:
                            future.set_result(message.get('result'))
                else:
                    await self.notify(message)
        finally:
            for future in self.pending.values():
                if not future.done():
                    future.set_exception(RuntimeError('Backend Codex disconnesso; nessun retry.'))
            await self.notify(None)

    async def send(self, message):
        if self.process.returncode is not None:
            raise RuntimeError('Backend Codex chiuso.')
        try:
            async with asyncio.timeout(PROBE_TIMEOUT):
                async with self.write_lock:
                    self.process.stdin.write((json.dumps(message) + '\n').encode())
                    await self.process.stdin.drain()
        except asyncio.TimeoutError:
            raise RuntimeError('Timeout backend transport send; outcome unknown, no automatic replay.') from None

    async def call(self, method, params=None, timeout=PROBE_TIMEOUT):
        self.sequence += 1
        request_id = PRIVATE_ID + str(self.sequence)
        future = asyncio.get_running_loop().create_future()
        self.pending[request_id] = future
        deadline = time.monotonic() + timeout
        try:
            await asyncio.wait_for(self.send({'id': request_id, 'method': method, 'params': params or {}}), timeout=timeout)
            return await asyncio.wait_for(future, timeout=max(0, deadline - time.monotonic()))
        except asyncio.TimeoutError:
            raise RuntimeError(f'Timeout backend operation {method}; no automatic replay.') from None
        finally:
            self.pending.pop(request_id, None)

    async def close(self):
        if self.process is None:
            if hasattr(self, 'log') and not self.log.closed:
                self.log.close()
            return
        if self.process.stdin:
            self.process.stdin.close()
        await close_process(self.process)
        if self.reader:
            self.reader.cancel()
            await asyncio.gather(self.reader, return_exceptions=True)
        if not self.log.closed:
            self.log.close()


class Router:
    def __init__(self, binary, root, home, state_dir, bucket='codex', workspace=None):
        self.binary, self.root, self.home, self.state_dir = binary, root, home, state_dir
        self.workspace = str(workspace) if workspace else None
        self.bucket = bucket
        self.frontend = None
        self.backend = Backend(binary, home, self.on_backend, cwd=workspace)
        self.current = None
        self.switching_to = None
        self.routed_once = False
        self.accounts, self.available, self.errors = {}, {}, {}
        self.active_threads, self.waiting_requests, self.starting_requests = set(), {}, {}
        self.snapshots = {}
        self.quota_revisions = {}
        self.quota_unverified = set()
        self.starting_details = {}
        self.activity_version = 0
        self.thread_activity = {}
        self.thread_workspaces = {}
        self.preparing_requests = {}
        self.admission_lock = asyncio.Lock()
        self.frontend_queue = asyncio.Queue(maxsize=64)
        self.admission_tasks = set()
        self.frontend_closer = None
        self.cancelled_requests = set()
        self.admission_threads = {}
        self.blocked = False
        self.closing = False

    def profile(self, name):
        return self.root / 'accounts' / name

    def credential_recovery_failed(self):
        save(self.state_dir / 'credential-recovery.json', {
            'required': True, 'reason': 'credential_version_or_owner_conflict'})

    def export_refreshed_credentials(self):
        if not self.current:
            return
        if self.backend.process is not None and self.backend.process.returncode is None:
            raise RuntimeError('Stop the owned engine before credential export.')
        target = self.profile(self.current) / 'auth.json'
        _, engine_owner, _ = managed_credentials(self.home / 'auth.json')
        _, profile_owner, _ = managed_credentials(target)
        if profile_owner != engine_owner:
            raise RuntimeError('Il profilo selezionato è cambiato esternamente; nessuna credenziale sovrascritta.')
        reconcile_auth(self.home / 'auth.json', target, engine_owner)

    def install_initial_credentials(self):
        # Recover a newer engine refresh before selecting a profile on restart.
        engine = self.home / 'auth.json'
        if engine.exists():
            _, owner, _ = managed_credentials(engine)
            for name in ('A', 'B'):
                try:
                    _, profile_owner, _ = managed_credentials(self.profile(name) / 'auth.json')
                except RuntimeError:
                    continue
                if owner == profile_owner:
                    reconcile_auth(engine, self.profile(name) / 'auth.json', owner)
                    self.current = name
                    break
            else:
                raise RuntimeError('Engine credential owner is not managed; recovery required.')
        preferred = self.forced_account()
        order = (preferred,) if preferred else (self.current,) if self.current else ('A', 'B')
        for name in order:
            try:
                raw, _, _ = managed_credentials(self.profile(name) / 'auth.json')
            except RuntimeError:
                continue
            atomic_auth(engine, raw)
            self.current = name
            save(self.state_dir / 'credential-recovery.json', {'required': False})
            return
        raise RuntimeError('Accedi ai profili con duocodex login A/B.')

    async def send_frontend(self, message):
        if self.frontend is not None:
            try:
                self.frontend_queue.put_nowait(json.dumps(message))
            except asyncio.QueueFull:
                self.blocked = True
                if self.frontend_closer is None:
                    self.frontend_closer = asyncio.create_task(self.frontend.close(code=1011, reason='Frontend output overflow; outcome unknown; no replay.'))

    async def frontend_writer(self):
        while True:
            raw = await self.frontend_queue.get()
            await self.frontend.send(raw)

    async def on_backend(self, message):
        if message is None:
            if self.frontend is not None:
                await self.frontend.close(code=1011, reason='Backend Codex disconnesso; nessun retry.')
            return
        method, p = message.get('method'), message.get('params', {})
        request_id = message.get('id')
        if method and 'id' in message:
            self.waiting_requests[request_id] = p.get('threadId')
        elif method == 'serverRequest/resolved':
            self.waiting_requests.pop(p.get('requestId'), None)
        if method == 'turn/started':
            self.active_threads.add(p['threadId'])
        elif method == 'turn/completed':
            self.active_threads.discard(p['threadId'])
        elif method == 'thread/status/changed':
            kind = p.get('status', {}).get('type')
            if kind == 'active':
                self.active_threads.add(p['threadId'])
            elif kind in ('idle', 'notLoaded', 'systemError'):
                self.active_threads.discard(p['threadId'])
        elif method == 'thread/started':
            thread = p.get('thread', {})
            if thread.get('status', {}).get('type') == 'active':
                self.active_threads.add(thread['id'])
        if method in ('turn/started', 'turn/completed', 'thread/status/changed', 'thread/started'):
            thread_id = p.get('threadId', p.get('thread', {}).get('id'))
            if thread_id:
                self.activity_version += 1
                self.thread_activity[thread_id] = (self.activity_version, thread_id in self.active_threads)
        if method == 'account/rateLimits/updated' and self.current:
            name = self.current
            self.quota_revisions[name] = self.quota_revisions.get(name, 0) + 1
            try:
                owner = managed_credentials(self.profile(name) / 'auth.json')[1]
                snapshot = normalize(p, self.bucket, owner, self.snapshots.get(name), sparse=True)
                self.snapshots[name] = snapshot
                windows = snapshot.windows
                if name not in self.quota_unverified:
                    self.available[name] = windows
                self.persist_status()
            except (ValueError, RuntimeError):
                self.quota_unverified.add(name)
                self.available.pop(name, None)
                self.errors[name] = 'quota_notification_invalid'
                self.persist_status()
        if 'method' not in message and request_id in self.starting_requests:
            thread_id, already_active = self.starting_requests.pop(request_id)
            request_method, since = self.starting_details.pop(request_id, (None, self.activity_version))
            # Removing a reservation must not erase independently observed work.
            if 'error' not in message:
                result = message.get('result') or {}
                confirmed = result.get('reviewThreadId', thread_id)
                turn_status = result.get('turn', {}).get('status')
                last_revision, last_active = self.thread_activity.get(confirmed, (0, False))
                if (confirmed and (request_method == 'review/start' or turn_status in ('inProgress', 'running'))
                        and (last_revision <= since or last_active)):
                    self.active_threads.add(confirmed)
        if 'method' not in message and request_id in self.preparing_requests:
            cwd = self.preparing_requests.pop(request_id)
            thread_id = (message.get('result') or {}).get('thread', {}).get('id')
            if 'error' not in message and thread_id:
                self.thread_workspaces[thread_id] = cwd
        await self.send_frontend(message)

    async def other_quota(self, name):
        # Isolated monitor owns only that profile's refresh while lifecycle lock is held.
        monitor = Backend(self.binary, self.profile(name), lambda _: asyncio.sleep(0))
        try:
            await monitor.start()
            await monitor.call('initialize', {'clientInfo': {'name': 'duocodex_quota', 'version': '1'}})
            await monitor.send({'method': 'initialized', 'params': {}})
            account = (await monitor.call('account/read', {'refreshToken': False})).get('account')
            quota = await monitor.call('account/rateLimits/read')
            return account, quota
        finally:
            await monitor.close()

    async def refresh_quotas(self):
        self.errors = dict.fromkeys(self.quota_unverified, 'quota_notification_invalid')
        names = (self.current,) if self.active_threads or self.waiting_requests or self.starting_requests else ('A', 'B')
        for name in names:
            try:
                owner = managed_credentials(self.profile(name) / 'auth.json')[1]
                revision = self.quota_revisions.get(name, 0)
                if name == self.current:
                    account = (await self.backend.call('account/read', {'refreshToken': False})).get('account')
                    quota = await self.backend.call('account/rateLimits/read')
                else:
                    account, quota = await self.other_quota(name)
                if not account or account.get('type') != 'chatgpt':
                    raise RuntimeError('ChatGPT login missing.')
                if quota.get('accountId') != owner:
                    raise ValueError('Backend did not attest quota owner.')
                self.accounts[name] = account
                if self.quota_revisions.get(name, 0) == revision:
                    snapshot = normalize(quota, self.bucket, owner)
                    self.snapshots[name] = snapshot
                    self.available[name] = snapshot.windows
                    self.quota_unverified.discard(name)
                    self.errors.pop(name, None)
            except (RuntimeError, ValueError, OSError, asyncio.TimeoutError):
                self.available.pop(name, None)
                self.errors[name] = 'quota_unavailable_or_owner_mismatch'
        owners = [s.owner for name, s in self.snapshots.items() if name in self.available]
        if len(owners) == 2 and owners[0] == owners[1]:
            self.available = {}
            self.errors = dict.fromkeys(('A', 'B'), 'duplicate_quota_owner')
        self.persist_status()

    def persist_status(self):
        save(self.state_dir / 'account-status.json', {
            'updatedAt': time.time(), 'selectedAccount': self.current,
            'preferredAccount': self.forced_account() or 'auto',
            'deferralReason': 'session_owner_pinned' if self.forced_account() not in (None, self.current) else None,
            'freshness': ('unknown' if not self.available else 'fresh' if all(time.time()-self.snapshots[name].observed_at <= 30 for name in self.available) else 'stale'), 'switchingSupported': False,
            'accounts': {name: {'email': self.accounts.get(name, {}).get('email'),
                               'windows': self.available.get(name, []), 'bucket': self.bucket,
                               'error': self.errors.get(name),
                               'permission': self.snapshots[name].permission if name in self.snapshots else None,
                               'observedAt': self.snapshots[name].observed_at if name in self.snapshots else None} for name in ('A', 'B')}})

    def forced_account(self):
        path = self.state_dir / 'routing.json'
        data = json.loads(path.read_text()) if path.exists() else {}
        name = data.get('account', 'auto')
        if name not in ('auto', 'A', 'B'):
            raise RuntimeError('Preferenza account non valida; usa A, B oppure auto.')
        return None if name == 'auto' else name

    async def switch(self, name):
        if name != self.current:
            raise RuntimeError('Live owner switching disabled: atomic engine admission is unverified. Select the account before opening a new session.')

    async def preflight(self, cwd=None):
        if self.blocked:
            raise RuntimeError('Ripristino autenticazione fallito: chiudi e riapri DuoCodex.')
        await self.verify_provider(cwd)
        await self.refresh_quotas()
        busy = bool(self.active_threads or self.waiting_requests or self.starting_requests)
        forced = self.current  # Each engine stays pinned until atomic switching is demonstrated.
        if self.current not in self.snapshots or self.snapshots[self.current].permission is not True:
            self.errors[self.current] = 'included_permission_unknown_or_denied'
            self.persist_status()
            raise RuntimeError('Included quota permission unknown or denied; inference paused, no paid fallback.')
        selected = select_account(self.available, self.current if self.routed_once or busy else None, forced)
        if selected is None:
            detail = 'Un agente è ancora attivo: non posso cambiare account.' if busy else 'Quote esaurite o non verificabili.'
            raise RuntimeError(detail + ' Usa AccountStatus per i dettagli e i reset; nessun retry automatico.')
        if selected != self.current:
            await self.switch(selected)

    @staticmethod
    def safe_provider_config(config):
        return (isinstance(config, dict)
                and config.get('model_provider', config.get('modelProvider')) in (None, 'openai')
                and config.get('forced_login_method', config.get('forcedLoginMethod')) in (None, 'chatgpt')
                and not any(config.get(key) for key in (
                    'model_providers', 'modelProviders', 'openai_base_url', 'openaiBaseUrl',
                    'chatgpt_base_url', 'chatgptBaseUrl'))
                and not any(key.startswith(('model_providers.', 'modelProviders.'))
                            or key.endswith(('.model_provider', '.modelProvider', '.base_url', '.baseUrl'))
                            for key in config))

    async def verify_provider(self, cwd=None):
        result = await self.backend.call('config/read', {'cwd': cwd or self.workspace, 'includeLayers': False})
        if not self.safe_provider_config(result.get('config')):
            raise RuntimeError('Custom provider or endpoint unsupported; no paid fallback.')

    async def on_frontend(self, message):
        request_id, method = message.get('id'), message.get('method')
        if isinstance(request_id, str) and request_id.startswith(PRIVATE_ID):
            raise ValueError('ID riservato al router.')
        if not method:
            self.waiting_requests.pop(request_id, None)
            await self.backend.send(message)
            return
        if method not in METHODS and method not in ('initialized', 'thread/goal/pause'):
            await self.send_frontend({'id': request_id, 'error': {'code': -32601, 'message': 'Method not classified for pinned upstream; unsupported.'}})
            return
        if method in UNSUPPORTED or METHODS.get(method) == 'unsupported':
            await self.send_frontend({'id': request_id, 'error': {'code': -32001, 'message': 'Autonomous/realtime mode unsupported by managed admission.'}})
            return
        params = message.get('params') or {}
        if method in INFERENCE or method in PREPARATION:
            if (params.get('modelProvider') not in (None, 'openai')
                    or params.get('allowProviderModelFallback') is True
                    or not self.safe_provider_config(params.get('config') or {})):
                await self.send_frontend({'id': request_id, 'error': {
                    'code': -32001, 'message': 'Custom provider or fallback unsupported by included-usage routing.'}})
                return
            if method in PREPARATION:
                try:
                    await self.verify_provider(params.get('cwd'))
                except (RuntimeError, ValueError, OSError):
                    await self.send_frontend({'id': request_id, 'error': {
                        'code': -32001, 'message': 'Provider configuration unverified; no paid fallback.'}})
                    return
                message = {**message, 'params': {**params, 'modelProvider': 'openai'}}
                if method == 'thread/start':
                    message['params']['allowProviderModelFallback'] = False
                self.preparing_requests[request_id] = params.get('cwd') or self.workspace
        if method == 'turn/interrupt':
            thread = message.get('params', {}).get('threadId')
            self.cancelled_requests.update(request for request, pending_thread in self.admission_threads.items() if pending_thread == thread)
        if method in INFERENCE:
            try:
                await self.preflight(params.get('cwd') or self.thread_workspaces.get(params.get('threadId')))
            except (RuntimeError, ValueError, OSError, asyncio.TimeoutError):
                await self.send_frontend({'id': request_id, 'error': {'code': -32001, 'message': 'Admission unavailable or denied; inspect AccountStatus. No automatic replay.'}})
                return
            thread_id = message.get('params', {}).get('threadId')
            if request_id in self.cancelled_requests:
                await self.send_frontend({'id': request_id, 'error': {'code': -32001, 'message': 'Admission cancelled before submission; no replay.'}})
                return
            if thread_id:
                self.starting_requests[request_id] = (thread_id, thread_id in self.active_threads)
                self.starting_details[request_id] = (method, self.activity_version)
            self.routed_once = True
        # Auth changes are owned by the router; use dedicated login commands.
        if METHODS.get(method) == 'owner_mutation':
            await self.send_frontend({'id': request_id, 'error': {
                'code': -32001, 'message': 'Usa duocodex login A/B fuori dalla chat; autenticazione gestita dal router.'}})
            return
        await self.backend.send(message)

    async def admitted(self, message):
        try:
            async with self.admission_lock:
                await self.on_frontend(message)
        finally:
            self.admission_threads.pop(message.get('id'), None)
            self.cancelled_requests.discard(message.get('id'))

    async def serve(self, connection):
        if self.frontend is not None or self.closing:
            await connection.close(code=1008, reason='Un solo terminale per harness.')
            return
        self.frontend = connection
        writer = asyncio.create_task(self.frontend_writer())
        try:
            await self.backend.start()
            async for raw in connection:
                message = json.loads(raw)
                if message.get('method') in INFERENCE | PREPARATION:
                    if len(self.admission_tasks) >= 32:
                        await self.send_frontend({'id': message.get('id'), 'error': {'code': -32001, 'message': 'Admission queue full.'}})
                        continue
                    self.admission_threads[message.get('id')] = message.get('params', {}).get('threadId')
                    task = asyncio.create_task(self.admitted(message))
                    self.admission_tasks.add(task)
                    task.add_done_callback(self.admission_tasks.discard)
                else:
                    await self.on_frontend(message)
        except ConnectionClosed:
            pass  # Disconnect has unknown outcome; cleanup never resubmits work.
        finally:
            self.closing = True
            for task in self.admission_tasks:
                task.cancel()
            await asyncio.gather(*self.admission_tasks, return_exceptions=True)
            writer.cancel()
            await asyncio.gather(writer, return_exceptions=True)
            self.frontend = None
            if self.frontend_closer:
                self.frontend_closer.cancel()
                await asyncio.gather(self.frontend_closer, return_exceptions=True)
            await self.backend.close()
            try:
                self.export_refreshed_credentials()
            except RuntimeError:
                self.credential_recovery_failed()
                print('DuoCodex: credential recovery required; existing stores retained.', file=sys.stderr)
