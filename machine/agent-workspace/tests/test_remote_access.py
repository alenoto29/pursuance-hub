"""Private ingress contract. Proxy transport simulated; no Tailscale/TLS claim."""
import sys
import socket
import subprocess
import tempfile
import time
import unittest
from contextlib import closing
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from waitress.proxy_headers import proxy_headers_middleware

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app
import store

ORIGIN = 'https://fixture.tailtest.ts.net'
OWNER = 'owner@example.test'


class RemoteAccessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name)
        self.app = create_app(self.data, ORIGIN, tailscale_owner=OWNER)
        self.app.testing = True
        self.app.wsgi_app = proxy_headers_middleware(
            self.app.wsgi_app, trusted_proxy='127.0.0.1', trusted_proxy_count=1,
            trusted_proxy_headers={'x-forwarded-proto'}, clear_untrusted=True)
        self.client = self.app.test_client()
        self.token = (self.data / 'owner.token').read_text()

    def tearDown(self):
        self.tmp.cleanup()

    def call(self, path='/api/bootstrap', method='GET', payload=None, headers=None,
             peer='127.0.0.1', client=None, host='fixture.tailtest.ts.net'):
        h = {'Tailscale-User-Login': OWNER, 'X-Forwarded-Proto': 'https', 'Origin': ORIGIN}
        h.update(headers or {})
        return (client or self.client).open(path, method=method, json=payload, headers=h,
            base_url='http://' + host, environ_overrides={'REMOTE_ADDR': peer})

    def login(self):
        r = self.call('/login', 'POST', {'token': self.token})
        self.assertEqual(r.status_code, 200)
        return r, r.json['csrf']

    def test_identity_required_even_for_shell_and_login(self):
        for identity in ('', 'stranger@example.test', OWNER + ',stranger@example.test', 'é@example.test'):
            for path, method in (('/', 'GET'), ('/static/app.js', 'GET'), ('/login', 'POST'), ('/api/bootstrap', 'GET')):
                with self.subTest(identity=identity, path=path):
                    self.assertEqual(self.call(path, method, {'token': self.token},
                        headers={'Tailscale-User-Login': identity}).status_code, 403)

    def test_headers_cannot_make_nonloopback_peer_trusted(self):
        for peer in ('192.0.2.1', '100.64.0.1', '::1', ''):
            r = self.call(headers={'X-Forwarded-For': '127.0.0.1', 'Forwarded': 'for=127.0.0.1;proto=https'}, peer=peer)
            self.assertEqual(r.status_code, 403)
            self.assertEqual(r.json['error']['code'], 'untrusted_proxy')

    def test_exact_host_and_https_not_forwarded_host(self):
        self.assertEqual(self.call(host='evil.test', headers={'X-Forwarded-Host': 'fixture.tailtest.ts.net'}).status_code, 403)
        self.assertEqual(self.call(headers={'X-Forwarded-Proto': 'http'}).status_code, 403)
        self.assertEqual(self.call(headers={'X-Forwarded-Proto': ''}).status_code, 403)
        self.assertEqual(self.call().status_code, 401)

    def test_identity_does_not_replace_token_or_session(self):
        for path in ('/api/bootstrap', '/api/projects', '/api/tasks', '/api/inbox', '/api/conversations/dm-product/messages'):
            self.assertEqual(self.call(path).status_code, 401)
        self.assertEqual(self.call('/login', 'POST', {'token': 'bad'}).status_code, 401)
        _, csrf = self.login()
        self.assertEqual(len(self.call().json['workers']), 8)
        self.assertEqual(self.call(headers={'Tailscale-User-Login': 'other@example.test'}).status_code, 403)
        self.assertTrue(csrf)

    def test_secure_cookie_origin_csrf_and_server_logout(self):
        for origin in ('', 'https://evil.test'):
            self.assertEqual(self.call('/login', 'POST', {'token': self.token}, headers={'Origin': origin}).status_code, 403)
        r, csrf = self.login()
        cookie_header = r.headers['Set-Cookie']
        for flag in ('__Host-agent_workspace=', 'Secure', 'HttpOnly', 'SameSite=Strict', 'Path=/'):
            self.assertIn(flag, cookie_header)
        self.assertNotIn('Domain=', cookie_header)
        cookie = self.client.get_cookie('__Host-agent_workspace', domain='fixture.tailtest.ts.net')
        self.assertEqual(self.call('/logout', 'POST', {}, headers={'X-CSRF-Token': csrf, 'Origin': 'https://evil.test'}).status_code, 403)
        self.assertEqual(self.call('/logout', 'POST', {}, headers={'X-CSRF-Token': csrf, 'Origin': ''}).status_code, 403)
        self.assertEqual(self.call('/logout', 'POST', {}).status_code, 403)
        self.assertEqual(self.call('/logout', 'POST', {}, headers={'X-CSRF-Token': 'incorrect'}).status_code, 403)
        self.assertEqual(self.call('/logout', 'POST', {}, headers={'X-CSRF-Token': csrf}).status_code, 200)
        replay = self.app.test_client()
        replay.set_cookie('__Host-agent_workspace', cookie.value, domain='fixture.tailtest.ts.net')
        self.assertEqual(self.call(client=replay).status_code, 401)
        self.assertEqual(self.call().status_code, 401)

    def test_authorized_mutation_and_session_expiry(self):
        _, csrf = self.login()
        r = self.call('/api/conversations/dm-product/messages', 'POST',
            {'request_id': 'remote-fixture', 'text': 'Fixture only'}, headers={'X-CSRF-Token': csrf})
        self.assertEqual(r.status_code, 201)
        with closing(store.connect(self.data / 'workspace.sqlite3')) as db:
            db.execute('UPDATE owner_session SET expires_at=?', (time.time() - 1,))
            db.commit()
        self.assertEqual(self.call().status_code, 401)

    def test_no_token_in_public_assets_or_response_headers(self):
        for path in ('/', '/static/app.js', '/static/styles.css'):
            r = self.call(path)
            self.assertEqual(r.status_code, 200)
            self.assertNotIn(self.token.encode(), r.data)
            self.assertNotIn(self.token, str(r.headers))
            self.assertEqual(r.headers['Cache-Control'], 'no-store')
            self.assertNotIn('Access-Control-Allow-Origin', r.headers)
            r.close()

    def test_invalid_remote_configuration_fails_before_database_creation(self):
        for origin, owner in ((ORIGIN, ''), (ORIGIN, 'owner\n'), ('http://fixture.tailtest.ts.net', OWNER),
                ('https://evil.test', OWNER), (ORIGIN + '/path', OWNER), (ORIGIN + ':443', OWNER),
                ('https://user@fixture.tailtest.ts.net', OWNER), (ORIGIN, None)):
            data = self.data / 'invalid'
            with self.subTest(origin=origin, owner=owner), self.assertRaises(ValueError):
                create_app(data, origin, tailscale_owner=owner)
            self.assertFalse(data.exists())

    def test_cli_and_real_waitress_ingress_without_tailscale(self):
        root = Path(__file__).resolve().parents[1]
        data = self.data / 'cli'
        incomplete = subprocess.run([sys.executable, str(root / 'app.py'), 'serve',
            '--data-dir', str(data), '--remote-origin', ORIGIN], capture_output=True)
        self.assertEqual(incomplete.returncode, 2)
        self.assertFalse(data.exists())
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        process = subprocess.Popen([sys.executable, str(root / 'app.py'), 'serve',
            '--data-dir', str(data), '--port', str(port), '--remote-origin', ORIGIN,
            '--tailscale-owner', OWNER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        def status(path, headers):
            req = Request(f'http://127.0.0.1:{port}' + path, headers=headers)
            try:
                with urlopen(req, timeout=1) as response:
                    return response.status
            except HTTPError as error:
                code = error.code
                error.close()
                return code
        try:
            headers = {'Host': 'fixture.tailtest.ts.net', 'X-Forwarded-Proto': 'https', 'Tailscale-User-Login': OWNER}
            for _ in range(100):
                try:
                    code = status('/', headers)
                    break
                except OSError:
                    if process.poll() is not None:
                        self.fail('Remote-mode CLI exited before readiness')
                    time.sleep(.05)
            else:
                self.fail('Remote-mode CLI readiness timeout')
            self.assertEqual(code, 200)
            self.assertEqual(status('/api/bootstrap', headers), 401)
            self.assertEqual(status('/', {**headers, 'Tailscale-User-Login': 'foreign@example.test'}), 403)
            self.assertEqual(status('/', {**headers, 'X-Forwarded-Proto': 'http'}), 403)
            self.assertEqual(status('/', {**headers, 'Host': 'evil.test', 'X-Forwarded-Host': 'fixture.tailtest.ts.net'}), 403)
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


if __name__ == '__main__':
    unittest.main()
