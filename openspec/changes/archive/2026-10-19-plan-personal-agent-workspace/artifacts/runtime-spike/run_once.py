"""One explicit fixture-only Codex account probe. Never automatically replay a submitted run."""
import hashlib
import json
import os
import selectors
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
BASE.mkdir(exist_ok=True)
RESULT = BASE / 'result.json'
SCHEMA = {
    'type': 'object',
    'properties': {'answer': {'type': 'integer'}, 'message': {'type': 'string'}, 'nonce': {'type': 'string'}},
    'required': ['answer', 'message', 'nonce'], 'additionalProperties': False,
}
INSTRUCTIONS = 'You answer a single neutral fixture question. Do not use tools, inspect files, browse, delegate, or execute commands. Return only the requested JSON.'


def main():
    if RESULT.exists():
        prior = json.loads(RESULT.read_text())
        preflight_error = (BASE / 'stderr.log').read_text()
        config_only = '--retry-config-only' in sys.argv and prior['status'] == 'startup_failed' and not prior['event_types'] and preflight_error.startswith('Error loading config.toml: unknown configuration field')
        pre_turn = '--retry-pre-turn-only' in sys.argv and prior['status'] == 'needs_reconciliation' and prior['event_types'] == ['thread.started', 'item.completed'] and 'Reading additional input from stdin' in preflight_error
        if pre_turn:
            observed = [json.loads(line) for line in (BASE / 'events.jsonl').read_text().splitlines()]
            pre_turn = observed[-1].get('item', {}).get('message', '').startswith('Under-development features enabled:')
        if not (config_only or pre_turn):
            raise SystemExit('A recorded attempt already exists. Review result.json; no automatic replay.')
        if pre_turn:
            prior['reconciliation'] = 'Local pre-turn startup interrupted while awaiting stdin; no turn.started or provider outcome. Explicit corrected startup only; never replay a started turn.'
            RESULT.write_text(json.dumps(prior, indent=2) + '\n')

        archive = BASE / ('config-failure-' + prior['local_run_id'])
        archive.mkdir()
        for filename in ('result.json', 'events.jsonl', 'stderr.log', 'invocation.json', 'prompt.txt'):
            (BASE / filename).rename(archive / filename)

    env = {key: value for key, value in os.environ.items()
           if key in ('PATH', 'HOME', 'TMPDIR', 'LANG', 'LC_ALL', 'CODEX_HOME')}
    auth = subprocess.run(['codex', 'login', 'status'], capture_output=True, text=True, env=env)
    logged_chatgpt = auth.returncode == 0 and 'chatgpt' in (auth.stdout + auth.stderr).lower()
    if not logged_chatgpt:
        raise SystemExit('ChatGPT login not confirmed; no model request sent.')
    schema_path = BASE / 'schema.json'
    schema_path.write_text(json.dumps(SCHEMA) + '\n')
    instruction_path = BASE / 'instructions.txt'
    instruction_path.write_text(INSTRUCTIONS + '\n')
    nonce = 'studio-' + str(uuid.uuid4())
    prompt = f'Fixture neutra Studio. Quanto fa 2 + 2? Rispondi con answer, una frase italiana in message e nonce esattamente {nonce}. Non usare strumenti.'
    (BASE / 'prompt.txt').write_text(prompt + '\n')
    result = {'local_run_id': str(uuid.uuid4()), 'status': 'prepared',
              'auth': 'saved ChatGPT CLI session; no API-key environment',
              'requested_model': 'gpt-6.1-sol',
              'cli_version': subprocess.run(['codex', '--version'], env=env, capture_output=True, text=True, check=True).stdout.strip(),
              'started_at': datetime.now(timezone.utc).isoformat(),
              'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest(),
              'thread_id': None, 'usage': None, 'tool_events': [], 'event_types': [],
              'remote_cancel_verified': False, 'cost_eur': None}
    def save():
        RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    with tempfile.TemporaryDirectory(prefix='studio-runtime-', dir='/private/tmp') as workspace:
        command = ['codex', 'exec', '--ignore-user-config', '--ignore-rules', '--strict-config',
                   '--skip-git-repo-check', '--ephemeral', '--sandbox', 'read-only',
                   '--model', result['requested_model'], '--color', 'never', '--json',
                   '--output-schema', str(schema_path), '-C', workspace]
        config = {
            'forced_login_method': 'chatgpt', 'approval_policy': 'never',
            'model_instructions_file': str(instruction_path), 'model_reasoning_effort': 'low',
            'project_doc_max_bytes': 0, 'web_search': 'disabled', 'features.view_image': False,
            'features.shell_tool': False, 'features.shell_snapshot': False,
            'features.apps': False, 'features.plugins': False, 'features.hooks': False,
            'features.multi_agent': False, 'features.browser_use': False,
            'features.browser_use_external': False, 'features.computer_use': False,
            'features.image_generation': False, 'features.memories': False,
            'features.skill_search': False, 'features.skip_host_skill_discovery': True,
            'features.code_mode': False, 'features.code_mode_host': False,
            'features.sleep_tool': False, 'features.goals': False,
            'features.unbounded_connection_retries': False,
        }
        for key, value in config.items():
            command += ['-c', key + '=' + json.dumps(value)]
        command += [prompt]
        (BASE / 'invocation.json').write_text(json.dumps(command, ensure_ascii=False, indent=2) + '\n')
        result['status'] = 'starting'
        save()
        started = time.monotonic()
        with (BASE / 'stderr.log').open('w') as error_log, (BASE / 'events.jsonl').open('w') as events:
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, stderr=error_log, text=True,
                                       env=env, start_new_session=True)
            selector = selectors.DefaultSelector()
            selector.register(process.stdout, selectors.EVENT_READ)
            final_messages = []
            interrupted = False
            try:
                while selector.get_map():
                    if time.monotonic() - started > 120:
                        result['status'] = 'needs_reconciliation'
                        result['reason'] = 'Local 120s limit; remote completion not established. Do not replay.'
                        interrupted = True
                        os.killpg(process.pid, signal.SIGTERM)
                        break
                    for key, _ in selector.select(timeout=1):
                        line = key.fileobj.readline()
                        if not line:
                            selector.unregister(key.fileobj)
                            continue
                        events.write(line)
                        events.flush()
                        event = json.loads(line)
                        result['event_types'].append(event.get('type'))
                        if event.get('type') == 'thread.started':
                            result['thread_id'] = event.get('thread_id')
                            result['status'] = 'running'
                        item = event.get('item', {})
                        if item and item.get('type') not in ('agent_message', 'reasoning', 'plan', 'error'):
                            result['tool_events'].append(item.get('type'))
                            result['status'] = 'needs_reconciliation'
                            result['reason'] = 'Unexpected tool event; local process stopped, no replay.'
                            interrupted = True
                            os.killpg(process.pid, signal.SIGTERM)
                            break
                        if event.get('type') == 'item.completed' and item.get('type') == 'agent_message':
                            final_messages.append(item.get('text', ''))
                        if event.get('type') == 'turn.completed':
                            result['status'] = 'completed'
                            result['usage'] = event.get('usage')
                        if event.get('type') in ('turn.failed', 'error'):
                            result['status'] = 'failed'
                            result['error'] = event.get('error') or event.get('message')
                        save()
                    if interrupted:
                        break
                process.wait(timeout=10)
            except BaseException:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGTERM)
                    process.wait(timeout=10)
                result['status'] = 'needs_reconciliation'
                save()
                raise
            finally:
                selector.close()
            result['exit_code'] = process.returncode
            result['duration_seconds'] = round(time.monotonic() - started, 2)
            result['local_process_stopped'] = process.poll() is not None
            if not interrupted and result['status'] == 'completed' and final_messages:
                response = json.loads(final_messages[-1])
                result['response'] = response
                result['fixture_verified'] = response.get('answer') == 4 and response.get('nonce') == nonce and isinstance(response.get('message'), str)
            else:
                result['fixture_verified'] = False
                if result['status'] in ('starting', 'running'):
                    result['status'] = 'needs_reconciliation' if result['thread_id'] else 'startup_failed'
            save()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['status'] == 'completed' and result['fixture_verified'] and result['exit_code'] == 0 else 1)


if __name__ == '__main__':
    main()
