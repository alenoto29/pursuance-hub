import concurrent.futures
import http.server
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

NATIVE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(NATIVE))
from mcp_tools import Tools, fetch, response
from lsp import query


class ToolsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.workspace = self.root / 'workspace'
        self.workspace.mkdir()
        self.state = self.root / 'state'
        self.tools = Tools(self.workspace, self.state)

    def tearDown(self):
        self.temp.cleanup()

    def test_workspace_escape_and_symlink(self):
        outside = self.root / 'private.txt'
        outside.write_text('private')
        (self.workspace / 'link').symlink_to(outside)
        for path in ('../private.txt', str(outside), 'link'):
            with self.assertRaises(ValueError):
                self.tools.call('Read', {'path': path})
            with self.assertRaises(ValueError):
                self.tools.call('Write', {'path': path, 'content': 'changed'})
        (self.workspace / 'directory').symlink_to(self.root)
        with self.assertRaises(ValueError):
            self.tools.call('Write', {'path': 'directory/new.txt', 'content': 'changed'})
        self.assertEqual(outside.read_text(), 'private')
        self.assertEqual(self.tools.call('Glob', {}), [])

    def test_exact_edit_and_search(self):
        self.tools.call('Write', {'path': 'folder/a.txt', 'content': 'one\ntwo\none'})
        with self.assertRaises(ValueError):
            self.tools.call('Edit', {'path': 'folder/a.txt', 'old_string': 'one', 'new_string': 'x'})
        self.tools.call('Edit', {'path': 'folder/a.txt', 'old_string': 'two', 'new_string': 'THREE'})
        result = self.tools.call('Grep', {'pattern': 'three', 'ignore_case': True})
        self.assertEqual(result['matches'][0]['line'], 2)
        self.assertEqual(self.tools.call('Read', {'path': 'folder/a.txt', 'offset': 2, 'limit': 1})['text'], '2: THREE')
        for pattern in ('../*', '/tmp/*'):
            with self.assertRaises(ValueError):
                self.tools.call('Glob', {'pattern': pattern})

    def test_notebook_preserves_metadata_and_other_cells(self):
        path = self.workspace / 'test.ipynb'
        notebook = {'nbformat': 4, 'nbformat_minor': 5, 'metadata': {'kernelspec': {'name': 'python3'}},
                    'cells': [{'cell_type': 'code', 'id': 'keep', 'metadata': {'tag': 'yes'},
                               'source': ['old'], 'outputs': [{'output_type': 'stream', 'text': ['cached']}],
                               'execution_count': 2},
                              {'cell_type': 'markdown', 'metadata': {}, 'source': ['keep me']}]}
        path.write_text(json.dumps(notebook))
        self.tools.call('NotebookEdit', {'path': 'test.ipynb', 'operation': 'replace', 'cell_index': 0, 'source': 'new\n'})
        result = json.loads(path.read_text())
        self.assertEqual(result['metadata'], notebook['metadata'])
        self.assertEqual(result['cells'][0]['metadata'], {'tag': 'yes'})
        self.assertEqual(result['cells'][0]['id'], 'keep')
        self.assertEqual(result['cells'][0]['outputs'], [])
        self.assertIsNone(result['cells'][0]['execution_count'])
        self.assertEqual(result['cells'][1], notebook['cells'][1])
        self.tools.call('NotebookEdit', {'path': 'test.ipynb', 'operation': 'insert', 'cell_index': 2, 'source': 'x', 'cell_type': 'markdown'})
        self.tools.call('NotebookEdit', {'path': 'test.ipynb', 'operation': 'delete', 'cell_index': 1})
        self.assertEqual(len(json.loads(path.read_text())['cells']), 2)
        with self.assertRaises(ValueError):
            self.tools.call('NotebookEdit', {'path': 'test.ipynb', 'operation': 'delete', 'cell_index': 20})
        path.write_text('{"nbformat": 3}')
        with self.assertRaises(ValueError):
            self.tools.call('NotebookEdit', {'path': 'test.ipynb', 'operation': 'insert', 'cell_index': 0})

    def test_tasks_concurrent_persistence_and_update(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
            created = list(executor.map(lambda i: self.tools.call('TaskCreate', {'subject': str(i)}), range(32)))
        other = Tools(self.workspace, self.state)
        self.assertEqual(len(other.call('TaskList', {})), 32)
        task_id = created[0]['id']
        other.call('TaskUpdate', {'id': task_id, 'status': 'completed', 'description': 'done'})
        self.assertEqual(self.tools.call('TaskGet', {'id': task_id})['status'], 'completed')
        other.call('TaskUpdate', {'id': task_id, 'status': 'deleted'})
        with self.assertRaises(ValueError):
            other.call('TaskGet', {'id': task_id})
        with self.assertRaises(ValueError):
            other.call('TaskUpdate', {'id': created[1]['id'], 'status': 'bad'})
        self.assertEqual(len(list(self.state.glob('.tasks.json*'))), 0)

    def test_account_selection_is_only_next_turn_preference(self):
        (self.state / 'routing.json').write_text('{"account":"auto","active":"A"}')
        result = self.tools.call('AccountSelect', {'account': 'B'})
        self.assertEqual(result['effective'], 'next turn')
        routing = self.tools.call('AccountStatus', {})['routing']
        self.assertEqual(routing, {'account': 'B', 'active': 'A'})
        with self.assertRaises(ValueError):
            self.tools.call('AccountSelect', {'account': 'C'})

    def test_protocol_validation(self):
        self.assertIsNone(response({'method': 'notifications/initialized'}, self.tools))
        listed = response({'id': 1, 'method': 'tools/list'}, self.tools)['result']['tools']
        self.assertEqual(len(listed), 14)
        for arguments in ({'path': '../x'}, {'path': 'x', 'unexpected': True}, {'path': 7}):
            result = response({'id': 2, 'method': 'tools/call', 'params': {'name': 'Read', 'arguments': arguments}}, self.tools)
            self.assertTrue(result['result']['isError'])
        process = subprocess.run([sys.executable, str(NATIVE / 'mcp_tools.py'), '--workspace', str(self.workspace), '--state-dir', str(self.state)],
                                 input='{"id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18"}}\n{"method":"notifications/initialized"}\n{"id":2,"method":"ping"}\n',
                                 text=True, capture_output=True, check=True)
        rows = [json.loads(row) for row in process.stdout.splitlines()]
        self.assertEqual([row['id'] for row in rows], [1, 2])
        self.assertEqual(rows[0]['result']['protocolVersion'], '2025-06-18')


class FetchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == '/redirect':
                    self.send_response(302)
                    self.send_header('Location', '/html')
                    self.end_headers()
                    return
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8' if self.path == '/html' else 'application/octet-stream' if self.path == '/binary' else 'text/plain')
                self.end_headers()
                self.wfile.write(b'<p>Hello</p><script>hidden</script>' if self.path == '/html' else b'x' * 100)

            def log_message(self, *args):
                pass

        cls.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_fetch_redirect_and_html(self):
        result = fetch(self.url + '/redirect')
        self.assertIn('Hello', result['text'])
        self.assertNotIn('hidden', result['text'])
        self.assertTrue(result['untrusted'])
        self.assertTrue(result['url'].endswith('/html'))

    def test_fetch_limits_and_invalid_urls(self):
        result = fetch(self.url + '/text', max_bytes=10)
        self.assertEqual(result['text'], 'x' * 10)
        self.assertTrue(result['truncated'])
        for url in ('file:///etc/passwd', 'https://user:pass@example.com', self.url + '/binary'):
            with self.assertRaises(ValueError):
                fetch(url)
        with self.assertRaises(ValueError):
            fetch(self.url, max_bytes=3000000)


class LspTest(unittest.TestCase):
    def test_real_framing_with_fake_language_server(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = root / 'pyright-langserver'
            script.write_text('''#!/usr/bin/env python3
import sys,json
while True:
    headers={}
    while True:
        row=sys.stdin.buffer.readline()
        if not row: sys.exit(0)
        if row==b'\\r\\n': break
        k,v=row.decode().split(':',1); headers[k.lower()]=v.strip()
    msg=json.loads(sys.stdin.buffer.read(int(headers['content-length'])))
    if 'id' not in msg: continue
    result={'capabilities':{}} if msg['method']=='initialize' else [{'name':'real_framing'}]
    data=json.dumps({'jsonrpc':'2.0','id':msg['id'],'result':result}).encode()
    sys.stdout.buffer.write(f'Content-Length: {len(data)}\\r\\n\\r\\n'.encode()+data); sys.stdout.buffer.flush()
''')
            script.chmod(0o755)
            source = root / 'example.py'
            source.write_text('def hello(): pass\n')
            self.assertEqual(query(source, root, 'symbols', bin_dir=root), [{'name': 'real_framing'}])
            with self.assertRaises(ValueError):
                query(root / 'example.unknown', root, 'symbols', bin_dir=root)

    @unittest.skipUnless(os.environ.get('DUOCODEX_LSP_BIN_DIR'), 'optional installed server smoke test')
    def test_installed_pyright(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / 'example.py'
            source.write_text('def hello():\n    return 1\n')
            symbols = query(source, root, 'symbols', bin_dir=os.environ['DUOCODEX_LSP_BIN_DIR'])
            self.assertTrue(any(symbol['name'] == 'hello' for symbol in symbols))

    @unittest.skipUnless(os.environ.get('DUOCODEX_LSP_BIN_DIR'), 'optional installed server smoke test')
    def test_installed_typescript_definition(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / 'example.ts'
            source.write_text('const hello = 42;\nconsole.log(hello);\n')
            definitions = query(source, root, 'definition', line=1, character=13,
                                bin_dir=os.environ['DUOCODEX_LSP_BIN_DIR'])
            self.assertTrue(definitions)
            self.assertEqual(definitions[0]['uri'], source.as_uri())
            self.assertEqual(definitions[0]['range']['start']['line'], 0)

    @unittest.skipUnless(os.environ.get('DUOCODEX_LSP_BIN_DIR'), 'optional installed server smoke test')
    def test_installed_pyright_diagnostics(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / 'bad.py'
            source.write_text('value: int = "wrong"\n')
            diagnostics = query(source, root, 'diagnostics', bin_dir=os.environ['DUOCODEX_LSP_BIN_DIR'])
            self.assertTrue(any(item.get('code') == 'reportAssignmentType' for item in diagnostics))


if __name__ == '__main__':
    unittest.main()
