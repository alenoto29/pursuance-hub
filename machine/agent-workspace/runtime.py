"""Isolated, one-turn saved-ChatGPT Codex adapter. No resume, retry, or tools."""
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import tempfile
import threading
import time

DEFAULT_MODEL = 'gpt-6.1-sol'
PINNED_VERSION = 'codex-cli 0.163.0'
MAX_OUTPUT_BYTES = 1024 * 1024
MAX_LINE_BYTES = 128 * 1024
MAX_TEXT_BYTES = 16000
INSTRUCTIONS = ('Answer the supplied conversation as the specified colleague. Use only the context '
                'in the prompt. Do not use tools, inspect files, browse, delegate, execute commands, '
                'or request approvals. Return your answer as plain text.')
DISABLED_FEATURES = ('view_image', 'shell_tool', 'shell_snapshot', 'apps', 'plugins', 'hooks',
                     'multi_agent', 'browser_use', 'browser_use_external', 'computer_use',
                     'image_generation', 'memories', 'skill_search', 'code_mode', 'code_mode_host',
                     'sleep_tool', 'goals', 'unbounded_connection_retries', 'daemon_auto_start',
                     'tool_suggest', 'tool_call_mcp_elicitation', 'skill_mcp_dependency_install',
                     'auth_elicitation', 'multi_agent_v2')


def clean_environment():
    # Saved CLI auth remains owned by Codex. Never read or copy credential files.
    return {key: value for key, value in os.environ.items()
            if key in ('PATH', 'HOME', 'TMPDIR', 'LANG', 'LC_ALL', 'CODEX_HOME')}


def build_command(binary, model, workspace, instructions):
    command = [binary, 'exec', '--ignore-user-config', '--ignore-rules', '--strict-config',
               '--skip-git-repo-check', '--ephemeral', '--sandbox', 'read-only',
               '--model', model, '--color', 'never', '--json', '-C', workspace]
    config = {'forced_login_method': 'chatgpt', 'approval_policy': 'never',
              'model_instructions_file': instructions, 'model_reasoning_effort': 'low',
              'project_doc_max_bytes': 0, 'web_search': 'disabled',
              'features.skip_host_skill_discovery': True}
    config.update({'features.' + key: False for key in DISABLED_FEATURES})
    for key, value in config.items():
        command.extend(['-c', key + '=' + json.dumps(value)])
    # stdin avoids exposing the conversation in the process argument list.
    return command + ['-']


class CodexRuntime:
    def __init__(self, binary='codex', model=DEFAULT_MODEL):
        self.binary, self.model = binary, model

    def execute(self, prompt, on_event=None, stop_event=None, timeout=120):
        result = {'state': 'failed', 'text': '', 'provider_thread_id': None, 'usage': None,
                  'error': None, 'remote_cancel_verified': False,
                  'local_process_stopped': True, 'submitted': False, 'exit_code': None,
                  'requested_model': self.model, 'effective_model': None,
                  'diagnostics': [], 'terminal_event': None}
        if not isinstance(prompt, str) or not prompt.strip() or len(prompt.encode()) > 128 * 1024:
            result['error'] = 'invalid_prompt'
            return result
        stop_event = stop_event or threading.Event()
        if stop_event.is_set():
            result.update(state='cancelled', error='stopped_before_submission')
            return result
        env = clean_environment()
        try:
            version = subprocess.run([self.binary, '--version'], capture_output=True, text=True,
                                     timeout=10, env=env, stdin=subprocess.DEVNULL)
            if version.returncode or version.stdout.strip() != PINNED_VERSION:
                result['error'] = 'unsupported_cli_version'
                return result
            auth = subprocess.run([self.binary, 'login', 'status'], capture_output=True,
                                  text=True, timeout=10, env=env, stdin=subprocess.DEVNULL)
            if auth.returncode or 'chatgpt' not in (auth.stdout + auth.stderr).lower():
                result['error'] = 'chatgpt_auth_unavailable'
                return result
        except (OSError, subprocess.SubprocessError):
            result['error'] = 'runtime_preflight_failed'
            return result
        if stop_event.is_set():
            result.update(state='cancelled', error='stopped_before_submission')
            return result
        with tempfile.TemporaryDirectory(prefix='studio-runtime-') as empty_cwd, \
                tempfile.TemporaryDirectory(prefix='studio-instructions-') as control:
            instructions = Path(control) / 'instructions.txt'
            instructions.write_text(INSTRUCTIONS, encoding='utf-8')
            command = build_command(self.binary, self.model, empty_cwd, str(instructions))
            try:
                process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                           stderr=subprocess.PIPE, cwd=empty_cwd, env=env,
                                           start_new_session=True)
            except OSError:
                result['error'] = 'runtime_start_failed'
                return result
            result.update(submitted=True, local_process_stopped=False)
            completed, failed, messages = False, False, []
            buffers, total = {}, 0
            started = time.monotonic()
            selector = selectors.DefaultSelector()
            def emit(event):
                if on_event:
                    on_event(event)
            def consume(line):
                nonlocal completed, failed
                event = json.loads(line)
                if not isinstance(event, dict):
                    raise ValueError('runtime_protocol_error')
                kind = event.get('type')
                item = event.get('item', {})
                if kind == 'thread.started':
                    result['provider_thread_id'] = event.get('thread_id')
                    emit({'type': kind, 'provider_thread_id': result['provider_thread_id']})
                elif kind == 'turn.started':
                    emit({'type': kind})
                elif kind in ('item.started', 'item.updated', 'item.completed'):
                    item_type = item.get('type')
                    if item_type not in ('agent_message', 'reasoning', 'plan', 'error'):
                        raise ValueError('unsupported_tool_event')
                    if item_type == 'error':
                        # P0 established these two nonfatal startup diagnostics on pinned CLI.
                        message = item.get('message', '')
                        if not (message.startswith('Under-development features enabled: skip_host_skill_discovery.')
                                or message.startswith('Code Mode is unavailable because code-mode host is disabled.')):
                            raise ValueError('runtime_item_error')
                    if kind in ('item.updated', 'item.completed') and item_type == 'agent_message':
                        text = item.get('text')
                        if not isinstance(text, str):
                            raise ValueError('invalid_agent_message')
                        if len(text.encode('utf-8')) + sum(len(t.encode('utf-8')) + 2 for t in messages) > MAX_TEXT_BYTES:
                            raise ValueError('runtime_text_limit')
                        emit({'type': 'text.partial', 'text': text, 'complete': False})
                        if kind == 'item.completed':
                            messages.append(text)
                elif kind == 'turn.completed':
                    completed = True
                    result['terminal_event'] = kind
                    result['usage'] = event.get('usage')
                    emit({'type': kind, 'usage': result['usage']})
                elif kind in ('turn.failed', 'error'):
                    # A stream diagnostic is not a terminal turn outcome. Retain only
                    # bounded fingerprints/metadata; provider text can contain secrets.
                    detail = event.get('error', event.get('message'))
                    fingerprint = json.dumps(detail, sort_keys=True).encode('utf-8')
                    diagnostic = {'event_type': kind,
                                  'elapsed_ms': round((time.monotonic() - started) * 1000),
                                  'detail_sha256': hashlib.sha256(fingerprint).hexdigest(),
                                  'detail_bytes': len(fingerprint)}
                    if len(result['diagnostics']) < 32:
                        result['diagnostics'].append(diagnostic)
                    if kind == 'turn.failed':
                        failed = True
                        result['terminal_event'] = kind
                    emit({'type': kind, 'error': 'provider_error' if failed else 'provider_diagnostic',
                          'diagnostic': diagnostic})
                else:
                    raise ValueError('unsupported_runtime_event')
            try:
                for stream in (process.stdout, process.stderr):
                    os.set_blocking(stream.fileno(), False)
                    selector.register(stream, selectors.EVENT_READ)
                    buffers[stream] = b''
                # Bounded input. os.write nonblocking to remain interruptible during stdin delivery.
                os.set_blocking(process.stdin.fileno(), False)
                pending = memoryview(prompt.encode())
                selector.register(process.stdin, selectors.EVENT_WRITE)
                while selector.get_map():
                    if stop_event.is_set():
                        result['error'] = 'local_stop_remote_unknown'
                        break
                    if time.monotonic() - started >= timeout:
                        result['error'] = 'local_timeout_remote_unknown'
                        break
                    for key, _ in selector.select(timeout=0.05):
                        stream = key.fileobj
                        if stream is process.stdin:
                            try:
                                pending = pending[os.write(stream.fileno(), pending):]
                            except BrokenPipeError:
                                pending = memoryview(b'')
                            if not pending:
                                selector.unregister(stream)
                                stream.close()
                            continue
                        chunk = os.read(stream.fileno(), 65536)
                        if not chunk:
                            selector.unregister(stream)
                            if buffers[stream] and stream is process.stdout:
                                consume(buffers[stream])
                            continue
                        total += len(chunk)
                        if total > MAX_OUTPUT_BYTES:
                            raise ValueError('runtime_output_limit')
                        if stream is process.stderr:
                            continue  # Never retain provider stderr, which may contain private context.
                        buffers[stream] += chunk
                        while b'\n' in buffers[stream]:
                            line, buffers[stream] = buffers[stream].split(b'\n', 1)
                            if len(line) > MAX_LINE_BYTES:
                                raise ValueError('runtime_output_limit')
                            if line.strip():
                                consume(line)
                        if len(buffers[stream]) > MAX_LINE_BYTES:
                            raise ValueError('runtime_output_limit')
                if not result['error']:
                    process.wait(timeout=max(0.1, timeout - (time.monotonic() - started)))
            except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError) as exc:
                result['error'] = str(exc) if isinstance(exc, ValueError) and str(exc) in {
                    'unsupported_tool_event', 'runtime_item_error', 'invalid_agent_message',
                    'unsupported_runtime_event', 'runtime_output_limit', 'runtime_text_limit'} else 'runtime_protocol_error'
            except Exception:
                result['error'] = 'runtime_callback_error'
            finally:
                selector.close()
                if process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGTERM)
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait(timeout=2)
                    except ProcessLookupError:
                        process.wait(timeout=2)
                result['exit_code'] = process.returncode
                result['local_process_stopped'] = process.poll() is not None
                for stream in (process.stdin, process.stdout, process.stderr):
                    stream.close()
            if not result['error'] and completed and not failed and process.returncode == 0 and messages:
                result.update(state='completed', text='\n\n'.join(messages))
            elif not result['error'] and failed and not completed and process.returncode >= 0:
                result.update(state='failed', text='', error='provider_error')
            else:
                result.update(state='needs_reconciliation', text='')
                result['error'] = result['error'] or 'incomplete_runtime_outcome'
        return result


def execute(prompt, on_event=None, stop_event=None, timeout=120):
    return CodexRuntime().execute(prompt, on_event, stop_event, timeout)
