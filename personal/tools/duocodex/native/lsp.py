"""Short-lived language-server requests over real LSP stdio framing."""
import json
from pathlib import Path
import queue
import shutil
import subprocess
import threading
import time


SERVERS = {
    '.py': ('pyright-langserver', 'python'),
    '.ts': ('typescript-language-server', 'typescript'),
    '.tsx': ('typescript-language-server', 'typescriptreact'),
    '.js': ('typescript-language-server', 'javascript'),
    '.jsx': ('typescript-language-server', 'javascriptreact'),
    '.html': ('vscode-html-language-server', 'html'),
    '.css': ('vscode-css-language-server', 'css'),
    '.json': ('vscode-json-language-server', 'json'),
}


def query(path, workspace, operation, line=0, character=0, bin_dir=None, timeout=15):
    name, language = SERVERS.get(path.suffix, (None, None))
    executable = shutil.which(name or '', path=str(bin_dir) if bin_dir else None)
    if not executable:
        raise ValueError('No installed language server for this file type')
    process = subprocess.Popen([executable, '--stdio'], stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    messages = queue.Queue()
    diagnostics = []
    next_id = 0
    uri = path.as_uri()

    def read():
        try:
            while True:
                headers = {}
                while True:
                    row = process.stdout.readline()
                    if not row:
                        raise EOFError('Language server stopped')
                    if row in (b'\r\n', b'\n'):
                        break
                    key, value = row.decode().split(':', 1)
                    headers[key.lower()] = value.strip()
                size = int(headers['content-length'])
                if not 0 <= size <= 16 * 1024 * 1024:
                    raise ValueError('Language server response too large')
                payload = bytearray()
                while len(payload) < size:
                    chunk = process.stdout.read(size - len(payload))
                    if not chunk:
                        raise EOFError('Truncated language server response')
                    payload.extend(chunk)
                messages.put(json.loads(payload))
        except Exception as error:
            messages.put(error)

    def send(message):
        data = json.dumps({'jsonrpc': '2.0', **message}).encode()
        process.stdin.write(f'Content-Length: {len(data)}\r\n\r\n'.encode() + data)
        process.stdin.flush()

    def receive(deadline):
        try:
            message = messages.get(timeout=max(0, deadline - time.monotonic()))
        except queue.Empty:
            raise TimeoutError('Language server request timed out') from None
        if isinstance(message, Exception):
            raise message
        if message.get('method') == 'textDocument/publishDiagnostics':
            if message.get('params', {}).get('uri') == uri:
                diagnostics[:] = message['params'].get('diagnostics', [])
        elif 'method' in message and 'id' in message:
            method = message['method']
            if method == 'workspace/configuration':
                result = [{} for _ in message.get('params', {}).get('items', [])]
            elif method == 'workspace/workspaceFolders':
                result = [{'uri': workspace.as_uri(), 'name': workspace.name}]
            elif method == 'workspace/applyEdit':
                result = {'applied': False, 'failureReason': 'Read-only tool'}
            else:
                result = None
            send({'id': message['id'], 'result': result})
        return message

    def request(method, params):
        nonlocal next_id
        next_id += 1
        current = next_id
        send({'id': current, 'method': method, 'params': params})
        deadline = time.monotonic() + timeout
        while True:
            message = receive(deadline)
            if message.get('id') == current and 'method' not in message:
                if 'error' in message:
                    raise ValueError(message['error'].get('message', 'LSP error'))
                return message.get('result')

    threading.Thread(target=read, daemon=True).start()
    try:
        initialization_options = {}
        if name == 'typescript-language-server' and bin_dir:
            tsserver = Path(bin_dir).parent / 'typescript' / 'lib' / 'tsserver.js'
            if tsserver.is_file():
                initialization_options = {'tsserver': {'path': str(tsserver)},
                                          'disableAutomaticTypingAcquisition': True}
        initialized = request('initialize', {
            'processId': None, 'rootUri': workspace.as_uri(),
            'workspaceFolders': [{'uri': workspace.as_uri(), 'name': workspace.name}],
            'capabilities': {'textDocument': {'publishDiagnostics': {}}},
            'initializationOptions': initialization_options,
        })
        send({'method': 'initialized', 'params': {}})
        send({'method': 'textDocument/didOpen', 'params': {'textDocument': {
            'uri': uri, 'languageId': language, 'version': 1,
            'text': path.read_text(encoding='utf-8'),
        }}})
        params = {'textDocument': {'uri': uri}}
        if operation in ('definition', 'references'):
            params['position'] = {'line': line, 'character': character}
        if operation == 'references':
            params['context'] = {'includeDeclaration': True}
        if operation == 'diagnostics':
            capabilities = (initialized or {}).get('capabilities', {})
            if capabilities.get('diagnosticProvider'):
                return request('textDocument/diagnostic', params)
            deadline = time.monotonic() + timeout
            while True:
                message = receive(deadline)
                if (message.get('method') == 'textDocument/publishDiagnostics'
                        and message.get('params', {}).get('uri') == uri):
                    return diagnostics
        methods = {'symbols': 'textDocument/documentSymbol',
                   'definition': 'textDocument/definition',
                   'references': 'textDocument/references'}
        if operation not in methods:
            raise ValueError('Unsupported LSP operation')
        return request(methods[operation], params)
    finally:
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        process.stdin.close()
        process.stdout.close()
