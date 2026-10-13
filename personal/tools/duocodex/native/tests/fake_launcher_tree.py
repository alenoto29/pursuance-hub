#!/usr/bin/env python3
"""Offline launcher lifecycle fixture; reads only an isolated synthetic home."""
import asyncio
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

root = Path(os.environ['DUOCODEX_TEST_TREE'])


def owned_child(role):
    ready = root / (role + '-child-ready')
    child = subprocess.Popen([sys.executable, '-c',
        'import os,signal,time;from pathlib import Path;'
        'signal.signal(signal.SIGTERM,signal.SIG_IGN);'
        'Path(__import__("sys").argv[1]).write_text(str(os.getpid()));time.sleep(60)', str(ready)])
    deadline = time.monotonic() + 3
    while not ready.exists():
        if time.monotonic() >= deadline:
            raise RuntimeError('Synthetic child did not start')
        time.sleep(.01)
    (root / (role + '-ready.json')).write_text(json.dumps({'root': os.getpid(), 'child': child.pid}))
    return child


if '--remote' in sys.argv:
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    owned_child('tui')
    socket = sys.argv[sys.argv.index('--remote') + 1].removeprefix('unix://')
    async def frontend():
        from websockets.asyncio.client import unix_connect
        async with unix_connect(socket) as connection:
            await connection.send(json.dumps({'id': 1, 'method': 'initialize', 'params': {
                'clientInfo': {'name': 'synthetic_launcher', 'version': '1'}}}))
            response = json.loads(await connection.recv())
            if response.get('id') != 1 or 'result' not in response:
                raise RuntimeError('Synthetic backend initialization failed')
            (root / 'connected').write_text('ready')
            await asyncio.Event().wait()
    asyncio.run(frontend())
elif 'app-server' in sys.argv:
    owned_child('backend')
    for line in sys.stdin:
        message = json.loads(line)
        if 'id' in message:
            print(json.dumps({'id': message['id'], 'result': {'userAgent': 'synthetic'}}), flush=True)
else:
    raise RuntimeError('Unexpected synthetic command')
