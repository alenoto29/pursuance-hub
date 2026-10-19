#!/usr/bin/env python3
"""Deterministic subprocess fixture: no network and no credentials."""
import json
import os
from pathlib import Path
import sys

home = Path(os.environ['CODEX_HOME'])
name = home.name
threads = {}
counter = len(list(home.glob(f'{name}-thread-*.json')))


def send(message):
    print(json.dumps(message), flush=True)


def event(method, params):
    send({'method': method, 'params': params})


for line in sys.stdin:
    message = json.loads(line)
    method, p = message.get('method'), message.get('params', {})
    if 'id' not in message or not method:
        continue
    with (home / 'requests.jsonl').open('a') as log:
        log.write(json.dumps(message) + '\n')
    scenario_path = home / 'scenario.json'
    scenario = json.loads(scenario_path.read_text()) if scenario_path.exists() else {}
    error = None
    if method == 'initialize':
        result = {'userAgent': 'fake-codex'}
    elif method == 'account/read':
        result = {'account': {'type': 'chatgpt', 'email': scenario.get('email', name + '@example.test')}}
    elif method == 'account/rateLimits/read':
        result = {'rateLimitsByLimitId': {'codex': {
            'primary': {'usedPercent': scenario.get('short', 20), 'windowDurationMins': 300,
                        'resetsAt': 2000000000},
            'secondary': {'usedPercent': scenario.get('weekly', 20), 'windowDurationMins': 10080,
                          'resetsAt': 2000005000}}}}
    elif method == 'thread/start':
        counter += 1
        thread_id = f'{name}-thread-{counter}'
        threads[thread_id] = {'id': thread_id, 'turns': []}
        (home / (thread_id + '.json')).write_text(json.dumps(threads[thread_id]))
        result = {'thread': threads[thread_id]}
    elif method == 'thread/resume':
        result = {'thread': {'id': p['threadId']}}
    elif method == 'thread/read':
        file = home / (p['threadId'] + '.json')
        result = {'thread': json.loads(file.read_text())}
    elif method == 'turn/start':
        if scenario.get('reject_start'):
            error = {'code': -1, 'message': 'Submission outcome unknown'}
            result = {}
        else:
            thread_id = p['threadId']
            old = json.loads((home / (thread_id + '.json')).read_text())
            turn_id = str(len(old['turns']) + 1)
            item = {'id': f'item-{turn_id}', 'type': 'commandExecution', 'command': 'echo done',
                    'cwd': '/fake', 'status': 'completed', 'aggregatedOutput': 'done\n', 'exitCode': 0}
            event('item/started', {'threadId': thread_id, 'item': {**item, 'status': 'inProgress'}})
            event('item/completed', {'threadId': thread_id, 'item': item})
            reply = {'id': f'answer-{turn_id}', 'type': 'agentMessage', 'text': 'Completed.'}
            event('item/agentMessage/delta', {'threadId': thread_id, 'itemId': reply['id'], 'delta': reply['text']})
            event('item/completed', {'threadId': thread_id, 'item': reply})
            turn = {'id': turn_id, 'status': 'failed' if scenario.get('fail') else 'completed',
                    'error': {'message': 'UsageLimitExceeded'} if scenario.get('fail') else None,
                    'items': [item, reply]}
            old['turns'].append(turn)
            (home / (thread_id + '.json')).write_text(json.dumps(old))
            # Completion can arrive before the turn/start response.
            event('turn/completed', {'threadId': thread_id, 'turn': turn})
            result = {'turn': turn}
    else:
        error = {'code': -32601, 'message': 'Unsupported fixture method'}
        result = {}
    send({'id': message['id'], 'error': error} if error else {'id': message['id'], 'result': result})
