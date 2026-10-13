#!/usr/bin/env python3
"""Synthetic line-framed Codex/ACP engine; no provider credentials or network."""
import json
import os
from pathlib import Path
import sys

home = Path(os.environ['HOME'])
scenario = json.loads((home / 'scenario.json').read_text()) if (home / 'scenario.json').exists() else {}
acp = '--acp' in sys.argv

def send(value):
    print(json.dumps(value), flush=True)

for line in sys.stdin:
    message = json.loads(line)
    method, request = message.get('method'), message.get('id')
    if not method or request is None:
        continue
    if method == 'initialize':
        result = {'protocolVersion': scenario.get('protocol', 1), 'agentCapabilities': scenario.get('capabilities', {'loadSession': True}),
                  'authMethods': scenario.get('authMethods', [{'id': 'oauth-personal'}])} if acp else {}
    elif method == 'account/read':
        result = {'account': {'type': 'chatgpt'}}
    elif method == 'config/read':
        result = {'config': scenario.get('config', {})}
    elif method == 'account/rateLimits/read':
        result = {'ordinaryUsageAllowed': scenario.get('allowed', True), 'accountId': scenario.get('owner', 'test-owner'),
                  'rateLimits': {'limitId': 'codex', 'primary': {'usedPercent': scenario.get('used', 10),
                                'windowDurationMins': 300, 'resetsAt': 2000000000}}}
    elif method == 'thread/start':
        if scenario.get('require_policy') and message['params'].get('sandbox') != 'read-only':
            raise RuntimeError('Policy missing')
        if scenario.get('require_provider') and message['params'].get('modelProvider') != 'openai':
            raise RuntimeError('Provider not pinned')
        result = {'thread': {'id': 'isolated-thread'}, 'model': scenario.get('model', message['params']['model']),
                  'modelProvider': scenario.get('provider', 'openai'), 'cwd': str(Path.cwd()),
                  'approvalPolicy': scenario.get('approvalPolicy', message['params']['approvalPolicy']),
                  'approvalsReviewer': scenario.get('reviewer', 'user'),
                  'sandbox': scenario.get('sandbox', {'type': 'readOnly', 'networkAccess': False})}
    elif method == 'turn/start':
        if scenario.get('disconnect'):
            sys.exit(2)
        send({'method': 'turn/started', 'params': {'threadId': 'isolated-thread',
               'turn': {'id': 'turn-before-response', 'status': 'inProgress'}}})
        if scenario.get('approval'):
            send({'jsonrpc': '2.0', 'id': 999, 'method': 'item/commandExecution/requestApproval',
                  'params': {'threadId': 'isolated-thread', 'turnId': 'turn-before-response', 'itemId': 'command'}})
            decision = json.loads(sys.stdin.readline())
            if decision.get('result', {}).get('decision') != 'accept':
                sys.exit(2)
        send({'method': 'turn/completed', 'params': {'threadId': 'isolated-thread',
               'turn': {'id': 'turn-before-response', 'status': 'completed'}}})
        result = {'turn': {'id': 'turn-before-response'}}
    elif method == 'secret-error':
        send({'id': request, 'error': {'code': -1, 'message': 'synthetic-token-must-not-escape'}})
        continue
    else:
        result = {}
    send({'jsonrpc': '2.0', 'id': request, 'result': result})
