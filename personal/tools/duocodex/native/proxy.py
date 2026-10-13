"""Native Codex JSON-RPC bridge with managed-account routing; never logs payloads."""
import asyncio
import datetime
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from duocodex import Server, account_env, private_dir, save, select_account, windows

MAX_MESSAGE = 128 * 1024 * 1024
PRIVATE_ID = 'duocodex/internal/'
INFERENCE = {'turn/start', 'turn/steer', 'thread/compact/start', 'review/start', 'thread/queue/start'}


def managed_credentials(path):
    """Validate a private local auth file without ever interpolating its contents."""
    try:
        raw = path.read_bytes()
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get('auth_mode') not in (None, 'chatgpt'):
            raise ValueError
        tokens = data.get('tokens')
        if not isinstance(tokens, dict) or any(not isinstance(tokens.get(k), str) or not tokens[k]
                                               for k in ('account_id', 'access_token')):
            raise ValueError
        return raw, tokens['account_id'], data.get('last_refresh')
    except (OSError, ValueError, TypeError):
        raise RuntimeError('Credenziali ChatGPT gestite mancanti o non valide; ripeti il login.') from None


def atomic_auth(path, raw):
    temp = path.with_suffix('.tmp')
    with temp.open('wb') as stream:
        temp.chmod(0o600)
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    temp.replace(path)


def refresh_epoch(value):
    try:
        return datetime.datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp()
    except (ValueError, TypeError, AttributeError):
        return 0


class Backend:
    def __init__(self, binary, home, notify, cwd=None):
        self.binary, self.home, self.notify = str(binary), home, notify
        self.cwd = str(cwd) if cwd else None
        self.pending, self.sequence = {}, 0
        self.process = None
        self.reader = None

    async def start(self):
        env = account_env(self.home)
        env['DUOCODEX_MANAGED_AUTH_RELOAD'] = '1'
        log_path = self.home / 'backend.log'
        self.log = log_path.open('ab')
        log_path.chmod(0o600)
        self.process = await asyncio.create_subprocess_exec(
            self.binary, 'app-server', '--stdio', env=env,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=self.log, limit=MAX_MESSAGE, cwd=self.cwd)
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
                            future.set_exception(RuntimeError(message['error'].get('message', 'Errore Codex')))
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
        self.process.stdin.write((json.dumps(message) + '\n').encode())
        await self.process.stdin.drain()

    async def call(self, method, params=None):
        self.sequence += 1
        request_id = PRIVATE_ID + str(self.sequence)
        future = asyncio.get_running_loop().create_future()
        self.pending[request_id] = future
        try:
            await self.send({'id': request_id, 'method': method, 'params': params or {}})
            return await asyncio.wait_for(future, timeout=45)
        finally:
            self.pending.pop(request_id, None)

    async def close(self):
        if self.process is None:
            return
        self.process.stdin.close()
        try:
            await asyncio.wait_for(self.process.wait(), 15)
        except asyncio.TimeoutError:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), 5)
            except asyncio.TimeoutError:
                self.process.kill()
                await self.process.wait()
        if self.reader:
            await asyncio.gather(self.reader, return_exceptions=True)
        self.log.close()


class Router:
    def __init__(self, binary, root, home, state_dir, bucket='codex', workspace=None):
        self.binary, self.root, self.home, self.state_dir = binary, root, home, state_dir
        self.bucket = bucket
        self.frontend = None
        self.backend = Backend(binary, home, self.on_backend, cwd=workspace)
        self.current = None
        self.switching_to = None
        self.routed_once = False
        self.accounts, self.available, self.errors = {}, {}, {}
        self.active_threads, self.waiting_requests, self.starting_requests = set(), {}, {}
        self.blocked = False
        self.closing = False

    def profile(self, name):
        return self.root / 'accounts' / name

    def export_refreshed_credentials(self):
        if not self.current:
            return
        target = self.profile(self.current) / 'auth.json'
        raw, engine_owner, engine_refresh = managed_credentials(self.home / 'auth.json')
        _, profile_owner, profile_refresh = managed_credentials(target)
        if profile_owner != engine_owner:
            raise RuntimeError('Il profilo selezionato è cambiato esternamente; nessuna credenziale sovrascritta.')
        if refresh_epoch(engine_refresh) > refresh_epoch(profile_refresh):
            atomic_auth(target, raw)

    def install_initial_credentials(self):
        # Never copy from ~/.codex or fall back to an API key.
        for name in ('A', 'B'):
            try:
                raw, _, _ = managed_credentials(self.profile(name) / 'auth.json')
            except RuntimeError:
                continue
            atomic_auth(self.home / 'auth.json', raw)
            self.current = name
            return
        raise RuntimeError('Accedi ai due profili con duocodex login A e duocodex login B.')

    async def send_frontend(self, message):
        if self.frontend is not None:
            await self.frontend.send(json.dumps(message))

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
        elif method == 'account/rateLimits/updated' and self.current:
            try:
                self.available[self.switching_to or self.current] = windows(p, self.bucket)
                self.persist_status()
            except ValueError:
                pass  # Notifications may be sparse; fresh reads gate every inference.
        if 'method' not in message and request_id in self.starting_requests:
            thread_id, already_active = self.starting_requests.pop(request_id)
            if 'error' in message and not already_active:
                self.active_threads.discard(thread_id)
        await self.send_frontend(message)

    def other_quota(self, name):
        # A short-lived monitor reads only the other profile; the engine owns its current auth.
        monitor = Server(self.profile(name), str(self.binary))
        try:
            account = monitor.call('account/read', {'refreshToken': False}).get('account')
            if not account or account.get('type') != 'chatgpt':
                raise RuntimeError('Login ChatGPT mancante.')
            return account, windows(monitor.call('account/rateLimits/read'), self.bucket)
        finally:
            monitor.close()

    async def refresh_quotas(self):
        self.accounts, self.available, self.errors = {}, {}, {}
        for name in ('A', 'B'):
            try:
                if name == self.current:
                    account = (await self.backend.call('account/read', {'refreshToken': False})).get('account')
                    if not account or account.get('type') != 'chatgpt':
                        raise RuntimeError('Login ChatGPT mancante.')
                    ws = windows(await self.backend.call('account/rateLimits/read'), self.bucket)
                else:
                    account, ws = await asyncio.to_thread(self.other_quota, name)
                self.accounts[name], self.available[name] = account, ws
            except (RuntimeError, ValueError, OSError) as error:
                self.errors[name] = str(error)
        identities = [a.get('email') for a in self.accounts.values()]
        if len(identities) == 2 and identities[0] and identities[0] == identities[1]:
            self.available = {}
            self.errors = dict.fromkeys(('A', 'B'), 'A e B sono lo stesso account.')
        self.persist_status()

    def persist_status(self):
        save(self.state_dir / 'account-status.json', {
            'updatedAt': time.time(), 'selectedAccount': self.current,
            'accounts': {name: {'email': self.accounts.get(name, {}).get('email'),
                               'windows': self.available.get(name, []), 'bucket': self.bucket,
                               'error': self.errors.get(name)} for name in ('A', 'B')}})

    def forced_account(self):
        path = self.state_dir / 'routing.json'
        data = json.loads(path.read_text()) if path.exists() else {}
        name = data.get('account', 'auto')
        if name not in ('auto', 'A', 'B'):
            raise RuntimeError('Preferenza account non valida; usa A, B oppure auto.')
        return None if name == 'auto' else name

    async def switch(self, name):
        if self.active_threads or self.waiting_requests or self.starting_requests:
            raise RuntimeError('Un agente è ancora attivo: account mantenuto.')
        self.export_refreshed_credentials()
        previous, previous_owner, _ = managed_credentials(self.home / 'auth.json')
        raw, expected_owner, _ = managed_credentials(self.profile(name) / 'auth.json')
        atomic_auth(self.home / 'auth.json', raw)
        self.switching_to = name
        try:
            # Public managed-auth RPC; only our source fork opts in to owner reload.
            result = await self.backend.call('account/read', {'refreshToken': False})
            account = result.get('account')
            current_owner = managed_credentials(self.home / 'auth.json')[1]
            if not account or account.get('type') != 'chatgpt' or current_owner != expected_owner:
                raise RuntimeError('Il backend non ha confermato il nuovo account.')
            if account.get('email') != self.accounts.get(name, {}).get('email'):
                raise RuntimeError('Identità del backend diversa dal profilo selezionato.')
        except BaseException:
            self.blocked = True
            self.switching_to = self.current
            try:
                atomic_auth(self.home / 'auth.json', previous)
                restored = (await self.backend.call('account/read', {'refreshToken': False})).get('account')
                if (not restored or restored.get('type') != 'chatgpt'
                        or restored.get('email') != self.accounts.get(self.current, {}).get('email')
                        or managed_credentials(self.home / 'auth.json')[1] != previous_owner):
                    raise RuntimeError('Ripristino account non confermato.')
                self.blocked = False
            except BaseException:
                pass
            self.switching_to = None
            raise
        self.current = name
        self.switching_to = None
        self.persist_status()

    async def preflight(self):
        if self.blocked:
            raise RuntimeError('Ripristino autenticazione fallito: chiudi e riapri DuoCodex.')
        await self.refresh_quotas()
        busy = bool(self.active_threads or self.waiting_requests or self.starting_requests)
        forced = self.current if busy else self.forced_account()
        selected = select_account(self.available, self.current if self.routed_once or busy else None, forced)
        if selected is None:
            detail = 'Un agente è ancora attivo: non posso cambiare account.' if busy else 'Quote esaurite o non verificabili.'
            raise RuntimeError(detail + ' Usa AccountStatus per i dettagli e i reset; nessun retry automatico.')
        if selected != self.current:
            await self.switch(selected)

    async def on_frontend(self, message):
        request_id, method = message.get('id'), message.get('method')
        if isinstance(request_id, str) and request_id.startswith(PRIVATE_ID):
            raise ValueError('ID riservato al router.')
        if not method:
            self.waiting_requests.pop(request_id, None)
            await self.backend.send(message)
            return
        if method in INFERENCE:
            try:
                await self.preflight()
            except (RuntimeError, ValueError, OSError, asyncio.TimeoutError) as error:
                await self.send_frontend({'id': request_id, 'error': {'code': -32001, 'message': str(error)}})
                return
            thread_id = message.get('params', {}).get('threadId')
            if thread_id:
                self.starting_requests[request_id] = (thread_id, thread_id in self.active_threads)
                self.active_threads.add(thread_id)
            self.routed_once = True
        # Auth changes are owned by the router; use dedicated login commands.
        if method in ('account/login/start', 'account/logout', 'account/login/cancel'):
            await self.send_frontend({'id': request_id, 'error': {
                'code': -32001, 'message': 'Usa duocodex login A/B fuori dalla chat; autenticazione gestita dal router.'}})
            return
        await self.backend.send(message)

    async def serve(self, connection):
        if self.frontend is not None or self.closing:
            await connection.close(code=1008, reason='Un solo terminale per harness.')
            return
        self.frontend = connection
        try:
            await self.backend.start()
            async for raw in connection:
                await self.on_frontend(json.loads(raw))
        finally:
            self.closing = True
            self.frontend = None
            await self.backend.close()
            try:
                self.export_refreshed_credentials()
            except RuntimeError:
                pass  # Do not replace a profile changed externally during the session.
