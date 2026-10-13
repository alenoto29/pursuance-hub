#!/usr/bin/env python3
"""Opt-in real inference check: two account turns, same engine/thread, live shell continuity."""
import asyncio
import json
from pathlib import Path
import time

from websockets.asyncio.client import unix_connect
from websockets.asyncio.server import unix_serve
from launcher import ROOT, NATIVE, config
from proxy import Router
from duocodex import save


async def check():
    base = NATIVE / 'verification' / str(time.time_ns())
    home, cwd = base / 'home', base / 'workspace'
    cwd.mkdir(parents=True)
    state = home / 'custom-state'
    state.mkdir(parents=True)
    config(home, cwd, state)
    router = Router(NATIVE / 'bin' / 'codex', ROOT, home, state, workspace=cwd)
    router.install_initial_credentials()
    # Short socket pathname remains within macOS's Unix socket path limit.
    socket = NATIVE / 'verification.sock'
    socket.unlink(missing_ok=True)
    counter = 0
    async with unix_serve(router.serve, str(socket), max_size=128 * 1024 * 1024):
        async with unix_connect(str(socket), uri='ws://localhost/rpc', max_size=128 * 1024 * 1024) as ws:
            async def call(method, params=None):
                nonlocal counter
                counter += 1
                request_id = counter
                await ws.send(json.dumps({'id': request_id, 'method': method, 'params': params or {}}))
                while True:
                    message = json.loads(await asyncio.wait_for(ws.recv(), 120))
                    if 'method' in message and 'id' in message:
                        await ws.send(json.dumps({'id': message['id'], 'error': {
                            'code': -32601, 'message': 'No extra permissions granted during read-only check'}}))
                    if message.get('id') == request_id and 'method' not in message:
                        if 'error' in message:
                            raise RuntimeError(message['error']['message'])
                        return message['result']
            await call('initialize', {'clientInfo': {'name': 'duocodex_check', 'version': '1.0'},
                                       'capabilities': {'experimentalApi': True}})
            await ws.send(json.dumps({'method': 'initialized', 'params': {}}))
            info = await call('thread/start', {'cwd': str(cwd), 'sandbox': 'read-only',
                                               'approvalPolicy': 'on-request'})
            thread_id = info['thread']['id']
            pid = router.backend.process.pid
            print(f'Native thread: {thread_id} · backend PID: {pid}', flush=True)
            async def turn(account, prompt):
                save(state / 'routing.json', {'account': account})
                result = await call('turn/start', {'threadId': thread_id,
                                                   'input': [{'type': 'text', 'text': prompt}]})
                replies, commands = [], []
                while True:
                    message = json.loads(await asyncio.wait_for(ws.recv(), 120))
                    p = message.get('params', {})
                    if 'method' in message and 'id' in message:
                        await ws.send(json.dumps({'id': message['id'], 'error': {
                            'code': -32601, 'message': 'Read-only verification; no additional permissions'}}))
                    if message.get('method') == 'item/completed':
                        item = p['item']
                        if item['type'] == 'agentMessage':
                            replies.append(item['text'])
                            print(f'{account}: {item["text"]}', flush=True)
                        if item['type'] == 'commandExecution':
                            commands.append(item)
                            print(f'{account} shell: {item.get("command")} · exit {item.get("exitCode")}', flush=True)
                    if message.get('method') == 'turn/completed' and p['turn']['id'] == result['turn']['id']:
                        if p['turn']['status'] != 'completed':
                            raise RuntimeError(f'Native turn failed: {p["turn"].get("error")}')
                        break
                assert router.current == account and router.backend.process.pid == pid
                return '\n'.join(replies), commands
            first, _ = await turn('A',
                'Read-only continuity check. Start a shell process using your native exec tool: '
                'python3 -u -c "import time; print(\'DUOCODEX_LIVE_START_42\', flush=True); '
                'time.sleep(50); print(\'DUOCODEX_LIVE_END_42\', flush=True)". '
                'Set yield_time_ms=1000. Do not wait for it; report the returned session ID and finish your turn. '
                'Do not modify files or use network tools. Keep your response brief.')
            second, commands = await turn('B',
                'Continue the read-only check: use the native write_stdin tool on the shell session ID '
                'from the previous turn. Poll until it finishes (the process sleeps 50 seconds total), '
                'then run pwd once with the shell tool. Report the start and end marker from the same '
                'process and the previous session ID. Do not restart the process or modify files. Keep it brief.')
            assert 'DUOCODEX_LIVE_END_42' in second, 'Live process completion was not confirmed'
            assert commands, 'No native shell call under B observed'
            print('PASS: A → B, same native thread, same backend, live shell and previous context retained.', flush=True)
    socket.unlink(missing_ok=True)


if __name__ == '__main__':
    asyncio.run(check())
