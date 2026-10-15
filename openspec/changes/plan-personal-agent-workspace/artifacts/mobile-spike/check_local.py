"""Local fixture checks only: not proof of Tailscale or physical iPhone access."""
import json
from pathlib import Path

from app import create_app

owner = 'fixture-owner@example.invalid'
app = create_app(owner)
client = app.test_client()
assert client.get('/').status_code == 403
assert client.get('/', headers={'Tailscale-User-Login': 'other@example.invalid'}).status_code == 403
assert client.get('/', headers={'Tailscale-User-Login': owner},
                  environ_overrides={'REMOTE_ADDR': '192.0.2.1'}).status_code == 403
allowed = client.get('/', headers={'Tailscale-User-Login': owner})
assert allowed.status_code == 200
assert allowed.headers['Cache-Control'] == 'no-store'
assert owner not in allowed.text
assert client.get('/', headers={'Tailscale-User-Login': owner}).text != allowed.text
try:
    create_app('')
except ValueError:
    pass
else:
    raise AssertionError('Missing owner configuration must fail closed')
result = {
    'local_fixture_checks': 'PASS',
    'checks': ['missing identity denied', 'wrong owner denied', 'non-loopback forged identity denied',
               'matching owner via simulated local proxy allowed', 'fresh uncached challenge',
               'owner identity omitted from page', 'empty owner configuration refused'],
    'tailscale_installed': False, 'physical_iphone_tested': False, 'https_route_tested': False,
}
(Path(__file__).parent / 'local-checks.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
