"""Home Screen resources; physical installation is a separate gate."""
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app


class PwaAssetsTests(unittest.TestCase):
    def test_manifest_icons_and_ios_links_without_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = create_app(tmp)
            client = app.test_client()
            with client.get('/static/manifest.webmanifest', base_url='http://127.0.0.1:4736') as response:
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.mimetype, 'application/manifest+json')
                manifest = json.loads(response.data)
            self.assertEqual(manifest['display'], 'standalone')
            for key in ('id', 'scope', 'start_url'):
                self.assertEqual(manifest[key], '/')
            for icon in manifest['icons'] + [{'src': '/static/apple-touch-icon.png', 'sizes': '180x180'}]:
                with client.get(icon['src'], base_url='http://127.0.0.1:4736') as response:
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.mimetype, 'image/png')
                    width, height = struct.unpack('>II', response.data[16:24])
                    self.assertEqual(f'{width}x{height}', icon['sizes'])
                    self.assertEqual(response.headers['Cache-Control'], 'no-store')
            with client.get('/', base_url='http://127.0.0.1:4736') as response:
                for value in ('rel="manifest"', 'rel="apple-touch-icon"', 'viewport-fit=cover', 'apple-mobile-web-app-capable'):
                    self.assertIn(value, response.text)

    def test_remote_assets_still_require_tailscale_owner(self):
        origin = 'https://fixture.tailtest.ts.net'
        with tempfile.TemporaryDirectory() as tmp:
            app = create_app(tmp, origin, tailscale_owner='owner@example.test')
            client = app.test_client()
            for path in ('/static/manifest.webmanifest', '/static/icon-192.png', '/static/icon-512.png', '/static/apple-touch-icon.png'):
                with client.get(path, base_url=origin, environ_overrides={'REMOTE_ADDR': '127.0.0.1'}) as response:
                    self.assertEqual(response.status_code, 403)
                with client.get(path, base_url=origin, environ_overrides={'REMOTE_ADDR': '127.0.0.1'},
                        headers={'Tailscale-User-Login': 'owner@example.test'}) as response:
                    self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
