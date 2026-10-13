#!/usr/bin/env python3
"""Bounded local task/account tools; native engines own filesystem and network policy."""
import argparse
import concurrent.futures
import contextlib
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import sys
import tempfile
import threading
import time
import uuid

MAX_FRAME = 256 * 1024
MAX_STATE = 1024 * 1024
MAX_TEXT = 64 * 1024
VERSIONS = ('2024-11-05', '2025-03-26', '2025-06-18')


def bounded_json(value):
    data = json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8') + b'\n'
    if len(data) > MAX_STATE:
        raise ValueError('State exceeds byte limit')
    return data


def atomic_json(path, value):
    data = bounded_json(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix='.' + path.name, dir=path.parent)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@contextlib.contextmanager
def locked(path, timeout=1, cancelled=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    deadline = time.monotonic() + timeout
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError('State lock must be a regular file')
        while True:
            if cancelled is not None and cancelled.is_set():
                raise InterruptedError('Request cancelled before mutation')
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise TimeoutError('State lock deadline exceeded')
                time.sleep(.01)
        yield
    finally:
        os.close(descriptor)


def load_json(path, default):
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return default
    with os.fdopen(descriptor, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_STATE:
            raise ValueError('State file exceeds limit or is not regular')
        data = stream.read(MAX_STATE + 1)
        if len(data) > MAX_STATE:
            raise ValueError('State exceeds byte limit')
    return json.loads(data)


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def public_status(status):
    """Fail closed on unknown payload fields; no provider payload passthrough."""
    result = {}
    for key in ('updatedAt',):
        if number(status.get(key)):
            result[key] = status[key]
    for key in ('selectedAccount', 'preferredAccount'):
        if status.get(key) in ('A', 'B', 'auto', None):
            if key in status:
                result[key] = status[key]
    if status.get('freshness') in ('fresh', 'stale', 'unknown'):
        result['freshness'] = status['freshness']
    if type(status.get('switchingSupported')) is bool:
        result['switchingSupported'] = status['switchingSupported']
    if status.get('deferralReason') in ('busy', 'quota-denied', 'quota-unknown', 'owner-pinned', 'session_owner_pinned', 'probe-failed', None):
        if 'deferralReason' in status:
            result['deferralReason'] = status['deferralReason']
    source = status.get('accounts', status)
    result['accounts'] = {}
    for account in ('A', 'B'):
        row = source.get(account, {}) if isinstance(source, dict) else {}
        if not isinstance(row, dict):
            continue
        clean = {}
        if row.get('permission') in (True, False, None) and 'permission' in row:
            clean['permission'] = row['permission'] if type(row['permission']) is bool else None
        for key in ('observedAt',):
            if number(row.get(key)):
                clean[key] = row[key]
        if row.get('error'):
            clean['error'] = 'status-unavailable'
        windows = []
        for window in row.get('windows', [])[:8] if isinstance(row.get('windows'), list) else []:
            if isinstance(window, dict):
                windows.append({key: value for key, value in window.items()
                                if key in ('usedPercent', 'windowDurationMins', 'resetsAt', 'remaining', 'duration', 'reset') and number(value)})
        clean['windows'] = windows
        result['accounts'][account] = clean
    return result


class Tools:
    def __init__(self, workspace, state_dir, lsp_bin_dir=None):
        self.workspace = Path(workspace).resolve(strict=True)
        self.state_dir = Path(state_dir).resolve()
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.board = hashlib.sha256(os.fsencode(str(self.workspace))).hexdigest()

    def call(self, name, args, cancelled=None):
        validate(name, args)
        if cancelled is not None and cancelled.is_set():
            raise InterruptedError('Request cancelled')
        if name.startswith('Task'):
            return self.task(name, args, cancelled)
        if name == 'AccountStatus':
            status = load_json(self.state_dir / 'account-status.json', {})
            routing = load_json(self.state_dir / 'routing.json', {'account': 'auto'})
            if not isinstance(status, dict) or not isinstance(routing, dict):
                raise ValueError('Invalid public state')
            return {'accounts': public_status(status),
                    'routing': {key: value for key, value in routing.items()
                                if key in ('account', 'active', 'preferred') and value in ('A', 'B', 'auto', None)}}
        if name == 'AccountSelect':
            with locked(self.state_dir / 'routing.lock', cancelled=cancelled):
                routing = load_json(self.state_dir / 'routing.json', {})
                routing['account'] = args['account']
                if cancelled is not None and cancelled.is_set():
                    raise InterruptedError('Request cancelled before mutation')
                atomic_json(self.state_dir / 'routing.json', routing)
            return {'account': args['account'], 'effective': 'new session',
                    'reason': 'session_owner_pinned',
                    'action': 'Close the pinned engine and start a new session with the preferred account'}
        raise ValueError('Unknown or disabled tool; use native policy-governed tools')

    def task(self, name, args, cancelled=None):
        path = self.state_dir / 'tasks-v2.json'
        board = 'unassigned' if args.get('board') == 'unassigned' else self.board
        with locked(self.state_dir / 'tasks.lock', cancelled=cancelled):
            state = load_json(path, None)
            if state is None:
                legacy = load_json(self.state_dir / 'tasks.json', {})
                if not isinstance(legacy, dict):
                    raise ValueError('Invalid legacy task board')
                state = {'version': 2, 'boards': {'unassigned': legacy}}
                atomic_json(path, state)
            if not isinstance(state, dict) or state.get('version') != 2 or not isinstance(state.get('boards'), dict):
                raise ValueError('Invalid task state')
            tasks = state['boards'].setdefault(board, {})
            if not isinstance(tasks, dict):
                raise ValueError('Invalid task board')
            if name == 'TaskList':
                return list(tasks.values())
            if name == 'TaskCreate':
                if sum(len(items) for items in state['boards'].values()) >= 1000:
                    raise ValueError('Task count limit reached')
                task_id = uuid.uuid4().hex
                task = {'id': task_id, 'subject': args['subject'], 'description': args.get('description', ''),
                        'status': 'pending', 'created_at': time.time()}
                tasks[task_id] = task
            else:
                task_id = args['id']
                if task_id not in tasks:
                    raise ValueError('Unknown task id in this board')
                task = tasks[task_id]
                if name == 'TaskGet':
                    return task
                if args.get('status') == 'deleted':
                    del tasks[task_id]
                else:
                    task.update({key: args[key] for key in ('subject', 'description', 'status') if key in args})
            if cancelled is not None and cancelled.is_set():
                raise InterruptedError('Request cancelled before mutation')
            atomic_json(path, state)
            return {'id': task_id, 'deleted': True} if args.get('status') == 'deleted' else task


def tool(name, description, properties=None, required=None, readonly=True):
    return {'name': name, 'description': description,
            'inputSchema': {'type': 'object', 'properties': properties or {}, 'required': required or [], 'additionalProperties': False},
            'annotations': {'readOnlyHint': readonly, 'destructiveHint': name == 'TaskUpdate', 'openWorldHint': False}}


STRING = {'type': 'string'}
BOARD = {'board': {'enum': ['workspace', 'unassigned']}}
TOOL_LIST = [
    tool('TaskCreate', 'Create a task on this workspace board (or explicitly unassigned legacy board).', {**BOARD, 'subject': STRING, 'description': STRING}, ['subject'], False),
    tool('TaskGet', 'Read a task on this workspace board.', {**BOARD, 'id': STRING}, ['id']),
    tool('TaskList', 'List tasks on this workspace board; choose unassigned to access legacy tasks.', BOARD),
    tool('TaskUpdate', 'Update or delete a task on this workspace board.', {**BOARD, 'id': STRING, 'subject': STRING, 'description': STRING, 'status': {'enum': ['pending', 'in_progress', 'completed', 'deleted']}}, ['id'], False),
    tool('AccountStatus', 'Read redacted quota summaries and preference, never credentials.'),
    tool('AccountSelect', 'Set A, B or auto preference for a new session; close the pinned engine to choose another owner.', {'account': {'enum': ['A', 'B', 'auto']}}, ['account'], False),
]


def validate(name, args):
    definition = next((item for item in TOOL_LIST if item['name'] == name), None)
    if not definition:
        raise ValueError('Unknown or disabled tool; use native policy-governed tools')
    schema = definition['inputSchema']
    if not isinstance(args, dict) or set(args) - set(schema['properties']) or set(schema['required']) - set(args):
        raise ValueError('Unexpected or missing tool arguments')
    for key, value in args.items():
        spec = schema['properties'][key]
        if (spec.get('type') == 'string' and (not isinstance(value, str) or len(value.encode('utf-8')) > MAX_TEXT)) or ('enum' in spec and value not in spec['enum']):
            raise ValueError('Invalid argument: ' + key)


def error(ident, code, message):
    return {'jsonrpc': '2.0', 'id': ident, 'error': {'code': code, 'message': message}}


class Protocol:
    def __init__(self, tools):
        self.tools = tools
        self.state = 'new'

    def handle(self, request, cancelled=None):
        if (not isinstance(request, dict) or request.get('jsonrpc') != '2.0'
                or not isinstance(request.get('method'), str)
                or ('id' in request and type(request['id']) not in (str, int))
                or not isinstance(request.get('params', {}), dict)):
            return error(None, -32600, 'Invalid request envelope')
        ident, method, params = request.get('id'), request['method'], request.get('params', {})
        if ident is None:
            if method == 'notifications/initialized' and self.state == 'negotiated':
                self.state = 'ready'
            return None
        if method == 'ping':
            result = {}
        elif method == 'initialize':
            if self.state != 'new':
                return error(ident, -32600, 'Already initialized')
            client = params.get('clientInfo')
            if (not isinstance(params.get('protocolVersion'), str)
                    or not isinstance(params.get('capabilities'), dict)
                    or not isinstance(client, dict)
                    or any(not isinstance(client.get(key), str) for key in ('name', 'version'))):
                return error(ident, -32602, 'Invalid initialize parameters')
            version = params['protocolVersion'] if params['protocolVersion'] in VERSIONS else VERSIONS[-1]
            self.state = 'negotiated'
            result = {'protocolVersion': version, 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'duocodex-local', 'version': '2.0'}}
        elif self.state != 'ready':
            return error(ident, -32002, 'Server not initialized')
        elif method == 'tools/list':
            result = {'tools': TOOL_LIST}
        elif method == 'tools/call':
            try:
                output = self.tools.call(params.get('name'), params.get('arguments', {}), cancelled)
                result = {'content': [{'type': 'text', 'text': json.dumps(output, ensure_ascii=False)}]}
            except Exception as failure:
                # State/OS errors may contain paths; expose fixed classes, not private payloads.
                message = str(failure) if isinstance(failure, (ValueError, TimeoutError, InterruptedError)) else 'Local state operation failed'
                result = {'isError': True, 'content': [{'type': 'text', 'text': message}]}
        else:
            return error(ident, -32601, 'Method not found')
        return {'jsonrpc': '2.0', 'id': ident, 'result': result}


def reject_json_constant(value):
    raise ValueError('Nonstandard JSON constant')


def frames(stream):
    while True:
        line = stream.readline(MAX_FRAME + 1)
        if not line:
            return
        if len(line) > MAX_FRAME:
            yield error(None, -32600, 'Frame exceeds byte limit'), None
            # Draining an attacker-controlled unterminated tail can block forever.
            # Shut down this transport instead of attempting to resynchronize it.
            return
        try:
            yield None, json.loads(line, parse_constant=reject_json_constant)
        except (ValueError, UnicodeError, RecursionError):
            yield error(None, -32700, 'Invalid JSON'), None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--state-dir', required=True)
    parser.add_argument('--lsp-bin-dir', help='Deprecated; LSP disabled until native policy mapping is available')
    args = parser.parse_args()
    protocol = Protocol(Tools(args.workspace, args.state_dir))
    output_lock = threading.Lock()
    pending_lock = threading.Lock()
    pending = {}

    def emit(result):
        if result is not None:
            data = json.dumps(result, ensure_ascii=False, allow_nan=False).encode() + b'\n'
            with output_lock:
                # A stopped frontend must not leave a server hanging indefinitely.
                import select
                import errno
                descriptor = sys.stdout.fileno()
                os.set_blocking(descriptor, False)
                deadline = time.monotonic() + 1
                while data:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not select.select([], [descriptor], [], remaining)[1]:
                        os._exit(1)
                    try:
                        data = data[os.write(descriptor, data):]
                    except OSError as failure:
                        if failure.errno not in (errno.EAGAIN, errno.EWOULDBLOCK):
                            os._exit(1)

    def execute(request, cancel):
        try:
            result = protocol.handle(request, cancel)
            if not cancel.is_set():
                emit(result)
        finally:
            with pending_lock:
                pending.pop(request['id'], None)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        for frame_error, request in frames(sys.stdin.buffer):
            if frame_error:
                emit(frame_error)
                continue
            if isinstance(request, dict) and request.get('jsonrpc') == '2.0' and request.get('method') == 'notifications/cancelled' and 'id' not in request:
                ident = request.get('params', {}).get('requestId') if isinstance(request.get('params'), dict) else None
                if type(ident) in (str, int):
                    with pending_lock:
                        if ident in pending:
                            pending[ident].set()
                continue
            valid = (isinstance(request, dict) and request.get('jsonrpc') == '2.0'
                     and type(request.get('id')) in (str, int) and isinstance(request.get('params', {}), dict))
            # Status only reads bounded regular state files and takes no task lock.
            # Keep it off the mutation queue so saturated task workers cannot
            # delay account visibility alongside ping/cancellation reception.
            status = valid and request.get('params', {}).get('name') == 'AccountStatus'
            if valid and request.get('method') == 'tools/call' and protocol.state == 'ready' and not status:
                with pending_lock:
                    if request['id'] in pending:
                        emit(error(request['id'], -32600, 'Duplicate in-progress request id'))
                        continue
                    if len(pending) >= 16:
                        emit(error(request['id'], -32000, 'Request capacity exceeded'))
                        continue
                    cancel = threading.Event()
                    pending[request['id']] = cancel
                executor.submit(execute, request, cancel)
            else:
                emit(protocol.handle(request))
        with pending_lock:
            for cancel in pending.values():
                cancel.set()


if __name__ == '__main__':
    main()
