#!/usr/bin/env python3
"""A process-preserving fake native backend; no network, no real credentials."""
import json
import os
from pathlib import Path
import sys

home = Path(os.environ['CODEX_HOME'])
memory = []


def send(message):
    print(json.dumps(message), flush=True)


def owner():
    return json.loads((home / 'auth.json').read_text())['tokens']['account_id'].split('-')[0]


for raw in sys.stdin:
    message = json.loads(raw)
    method, request_id, p = message.get('method'), message.get('id'), message.get('params', {})
    if request_id is None:
        continue
    if method is None:
        send({'method': 'serverRequest/resolved', 'params': {'requestId': request_id}})
        continue
    scenario = json.loads((home / 'scenario.json').read_text()) if (home / 'scenario.json').exists() else {}
    error = None
    current = owner()
    if method == 'initialize':
        result = {'userAgent': 'fake-native', 'platformFamily': 'unix'}
    elif method == 'config/read':
        result = {'config': scenario.get('config', {'model_provider': 'openai', 'forced_login_method': 'chatgpt'})}
    elif method == 'account/read':
        if scenario.get('reject_owner') == current:
            error = {'code': -1, 'message': 'Rejected selected credentials'}
        result = {'account': {'type': 'chatgpt', 'email': f'{current}@example.test'}}
    elif method == 'account/rateLimits/read':
        result = {'accountId': current + '-id', 'ordinaryUsageAllowed': scenario.get('ordinaryUsageAllowed', True), 'rateLimitsByLimitId': {'codex': {
            'primary': {'usedPercent': scenario.get('short', 20), 'windowDurationMins': 300, 'resetsAt': 2000000000},
            'secondary': {'usedPercent': scenario.get('weekly', 20), 'windowDurationMins': 10080, 'resetsAt': 2000005000}}}}
    elif method == 'thread/start':
        result = {'thread': {'id': 'same-native-thread', 'turns': []}}
    elif method == 'turn/start':
        memory.append(p['input'][0]['text'])
        thread_id = p['threadId']
        send({'method': 'turn/started', 'params': {'threadId': thread_id, 'turn': {'id': str(len(memory))}}})
        send({'method': 'item/completed', 'params': {'threadId': thread_id,
              'item': {'id': str(len(memory)), 'type': 'agentMessage', 'text': ' | '.join(memory)}}})
        result = {'turn': {'id': str(len(memory)), 'status': 'completed'}}
        send({'method': 'turn/completed', 'params': {'threadId': thread_id, 'turn': result['turn']}})
    elif method == 'probe':
        result = {'pid': os.getpid(), 'account': current, 'memory': memory}
    elif method == 'approvalProbe':
        send({'id': 'server-approval', 'method': 'item/commandExecution/requestApproval',
              'params': {'threadId': 'approval-thread', 'command': 'echo approved'}})
        result = {}
    else:
        result = {}
    send({'id': request_id, 'error': error} if error else {'id': request_id, 'result': result})
