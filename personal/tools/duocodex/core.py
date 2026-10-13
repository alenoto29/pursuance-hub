"""Shared local transport/storage; contains no interactive client."""
import json
import os
from pathlib import Path
import queue
import subprocess
import threading
import time
import tempfile

def private_dir(path):
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.chmod(0o700)
    return path


def save(path, data):
    private_dir(path.parent)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + '.', dir=path.parent)
    os.close(fd)
    temp = Path(temp_name)
    try:
        with temp.open('w', encoding='utf-8') as stream:
            temp.chmod(0o600)
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def account_home(root, name):
    home = private_dir(root / 'accounts' / name)
    config = home / 'config.toml'
    if not config.exists():
        config.write_text('cli_auth_credentials_store = "file"\n'
                          'forced_login_method = "chatgpt"\n', encoding='utf-8')
        config.chmod(0o600)
    return home


def account_env(home):
    env = os.environ.copy()
    for key in tuple(env):
        if key.startswith(('OPENAI_', 'CODEX_API_', 'ANTHROPIC_', 'AWS_', 'GOOGLE_',
                           'AZURE_', 'GEMINI_', 'OPENROUTER_')) or key in (
                'CODEX_ACCESS_TOKEN', 'CHATGPT_BASE_URL', 'MODEL_PROVIDER'):
            env.pop(key, None)
    env['CODEX_HOME'] = str(home)
    return env


class RpcError(RuntimeError):
    pass


class RpcTimeout(RpcError):
    pass


class Server:
    def __init__(self, home, binary='codex', event=lambda message: None):
        self.event = event
        self.inbox = queue.Queue()
        self.sequence = 0
        self.log = (home / 'app-server.log').open('a', encoding='utf-8')
        (home / 'app-server.log').chmod(0o600)
        self.process = subprocess.Popen(
            [binary, 'app-server', '--stdio'], env=account_env(home),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log,
            text=True, encoding='utf-8', bufsize=1)
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()
        try:
            self.call('initialize', {'clientInfo': {
                'name': 'duocodex', 'title': 'DuoCodex', 'version': '0.1.0'}})
            self.send({'method': 'initialized', 'params': {}})
        except BaseException:
            self.close()
            raise

    def _read(self):
        try:
            for line in self.process.stdout:
                self.inbox.put(json.loads(line))
        except (ValueError, OSError) as error:
            self.inbox.put(RpcError(f'Protocollo non valido: {error}'))
        finally:
            self.inbox.put(RpcError('App-server disconnesso; turno non ripetuto.'))

    def send(self, message):
        self.process.stdin.write(json.dumps(message) + '\n')
        self.process.stdin.flush()

    def next(self, timeout=30):
        try:
            message = self.inbox.get(timeout=timeout)
        except queue.Empty:
            raise RpcTimeout('Timeout app-server; turno non ripetuto.') from None
        if isinstance(message, Exception):
            raise message
        return message

    def dispatch(self, message):
        if 'method' in message:
            self.event(message)

    def call(self, method, params=None, timeout=30):
        self.sequence += 1
        request_id = self.sequence
        self.send({'id': request_id, 'method': method, 'params': params or {}})
        deadline = time.monotonic() + timeout
        while True:
            message = self.next(max(0, deadline - time.monotonic()))
            if message.get('id') == request_id and 'method' not in message:
                if 'error' in message:
                    raise RpcError(message['error'].get('message', 'Errore JSON-RPC'))
                return message['result']
            self.dispatch(message)

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.reader.join(timeout=2)
        self.process.stdin.close()
        self.process.stdout.close()
        self.log.close()
