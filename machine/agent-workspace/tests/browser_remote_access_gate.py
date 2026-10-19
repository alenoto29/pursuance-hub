"""Chrome secure-cookie flow over intercepted HTTPS, WSGI proxy simulated, no TLS/provider."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
python = os.environ.get('WORKSPACE_PYTHON', str(ROOT / '.venv/bin/python'))
sys.path.insert(0, subprocess.check_output([python, '-c', 'import sysconfig; print(sysconfig.get_path("purelib"))'], text=True).strip())
sys.path.insert(0, str(ROOT))
from app import create_app
from waitress.proxy_headers import proxy_headers_middleware
from playwright.sync_api import sync_playwright, expect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    checks = []
    origin, owner = 'https://fixture.tailtest.ts.net', 'owner@example.test'
    with tempfile.TemporaryDirectory(prefix='studio-private-browser-') as tmp:
        data = Path(tmp)
        app = create_app(data, origin, tailscale_owner=owner)
        app.wsgi_app = proxy_headers_middleware(app.wsgi_app, trusted_proxy='127.0.0.1',
            trusted_proxy_headers={'x-forwarded-proto'}, clear_untrusted=True)
        client = app.test_client(use_cookies=False)
        token = (data / 'owner.token').read_text()
        identity = {'login': owner}
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel='chrome', headless=True)
            context = browser.new_context()
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))

            def bridge(route):
                req = route.request
                url = urlsplit(req.url)
                headers = {k: v for k, v in req.all_headers().items() if k.lower() not in ('host', 'content-length')}
                headers.update({'Tailscale-User-Login': identity['login'], 'X-Forwarded-Proto': 'https'})
                response = client.open(url.path + ('?' + url.query if url.query else ''), method=req.method,
                    base_url='http://fixture.tailtest.ts.net', data=req.post_data, headers=headers,
                    environ_overrides={'REMOTE_ADDR': '127.0.0.1'})
                route.fulfill(status=response.status_code, headers=dict(response.headers), body=response.data)
                response.close()

            context.route(origin + '/**', bridge)
            page.goto(origin)
            page.locator('#token').fill(token)
            page.get_by_role('button', name='Accedi', exact=True).click()
            expect(page.locator('#workspace')).to_be_visible()
            cookie = next(c for c in context.cookies() if c['name'] == '__Host-agent_workspace')
            assert cookie['secure'] and cookie['httpOnly'] and cookie['sameSite'] == 'Strict'
            assert token not in page.content()
            page.reload()
            expect(page.locator('#workspace')).to_be_visible()
            checks.append('Chrome stores Secure HttpOnly host cookie; authenticated reload via browser cookie')

            page.locator('#draft').fill('Messaggio fixture remoto senza provider')
            page.locator('#send').click()
            expect(page.locator('#messages .message')).to_have_count(2)
            identity['login'] = 'stranger@example.test'
            denied = page.evaluate("fetch('/api/bootstrap').then(r=>r.status)")
            assert denied == 403
            identity['login'] = owner
            checks.append('Authorized fixture mutation; foreign identity denied even with valid session')

            page.locator('#logout').click()
            expect(page.locator('#login')).to_be_visible()
            assert not any(c['name'] == '__Host-agent_workspace' for c in context.cookies())
            denied = page.evaluate("fetch('/api/bootstrap').then(r=>r.status)")
            assert denied == 401
            assert not errors, errors
            checks.append('Logout clears Chrome cookie and protected reads deny access')
            browser.close()
    result = {'result': 'PASS', 'checks': checks, 'count': len(checks), 'provider_calls': 0,
              'transport': 'intercepted HTTPS to WSGI proxy middleware; no real TLS or iPhone'}
    (output / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
