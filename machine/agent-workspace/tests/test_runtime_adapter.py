import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from runtime import CodexRuntime, build_command, clean_environment

class RuntimeAdapterTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.binary = Path(self.directory.name) / 'codex'

    def run_cli(self, body, cli_version='codex-cli 0.163.0', auth='Logged in using ChatGPT', **kwargs):
        self.binary.write_text('#!/usr/bin/env python3\nimport sys,json,time,os\n'
            f'if "--version" in sys.argv:\n print({cli_version!r}); sys.exit()\n'
            f'if "login" in sys.argv:\n print({auth!r}); sys.exit()\n'
            'prompt=sys.stdin.read()\n' + body)
        self.binary.chmod(0o700)
        return CodexRuntime(binary=str(self.binary)).execute('Neutral fixture.', **kwargs)

    def test_success_requires_completion_message_and_exit_zero(self):
        events = []
        result = self.run_cli('print(json.dumps({"type":"thread.started","thread_id":"fixture"}))\n'
            'print(json.dumps({"type":"item.completed","item":{"type":"agent_message","text":"Hello"}}))\n'
            'print(json.dumps({"type":"turn.completed","usage":{"output_tokens":1}}))\n', on_event=events.append)
        self.assertEqual(result['state'], 'completed')
        self.assertEqual(result['text'], 'Hello')
        self.assertEqual(result['provider_thread_id'], 'fixture')
        self.assertEqual(result['usage']['output_tokens'], 1)
        self.assertFalse(result['remote_cancel_verified'])
        self.assertEqual(events[-1]['type'], 'turn.completed')
        self.assertEqual(events[-2], {'type':'text.partial','text':'Hello','complete':False})
        self.assertEqual(result['requested_model'], 'gpt-6.1-sol')
        self.assertIsNone(result['effective_model'])

    def test_incomplete_or_nonzero_never_completed(self):
        for body in ('print(json.dumps({"type":"turn.completed"}))\n',
            'print(json.dumps({"type":"item.completed","item":{"type":"agent_message","text":"x"}}))\n'
            'print(json.dumps({"type":"turn.completed"})); sys.exit(2)\n'):
            result = self.run_cli(body)
            self.assertEqual(result['state'], 'needs_reconciliation')
            self.assertEqual(result['text'], '')

    def test_explicit_error_sanitized(self):
        result = self.run_cli('print(json.dumps({"type":"turn.failed","error":{"message":"private fixture"}}))\nsys.exit(1)\n')
        self.assertEqual(result['state'], 'failed')
        self.assertEqual(result['error'], 'provider_error')
        self.assertNotIn('private fixture', json.dumps(result))

    def test_intermediate_errors_do_not_prove_terminal_failure(self):
        events = []
        error = 'print(json.dumps({"type":"error","message":"private fixture token"}),flush=True)\n'
        for ending, expected in [('', 'needs_reconciliation'),
                ('sys.exit(1)\n', 'needs_reconciliation'),
                ('print(json.dumps({"type":"item.completed","item":{"type":"agent_message","text":"Recovered"}}))\n'
                 'print(json.dumps({"type":"turn.completed"}))\n', 'completed')]:
            with self.subTest(ending=ending):
                result = self.run_cli(error + ending, on_event=events.append)
                self.assertEqual(result['state'], expected)
                self.assertEqual(events[0]['type'], 'error')
                self.assertNotIn('private fixture token', json.dumps([result, events]))
                events.clear()

    def test_error_before_local_fault_cannot_override_uncertainty(self):
        error = 'print(json.dumps({"type":"error","message":"private fixture"}),flush=True)\n'
        for terminal in ('', 'print(json.dumps({"type":"turn.failed"}),flush=True)\n'):
            for ending, expected in [('time.sleep(30)\n', 'local_timeout_remote_unknown'),
                                     ('print("not json")\n', 'runtime_protocol_error'),
                                     ('print(json.dumps({"type":"item.started","item":{"type":"command_execution"}}))\n', 'unsupported_tool_event')]:
                with self.subTest(terminal=terminal, ending=ending):
                    result = self.run_cli(error + terminal + ending, timeout=.3)
                    self.assertEqual(result['state'], 'needs_reconciliation')
                    self.assertEqual(result['error'], expected)

    def test_error_before_stop_and_callback_fault(self):
        body = 'print(json.dumps({"type":"error","message":"private fixture"}),flush=True)\ntime.sleep(30)\n'
        stop = threading.Event()
        result = self.run_cli(body, stop_event=stop, on_event=lambda event: stop.set())
        self.assertEqual(result['state'], 'needs_reconciliation')
        self.assertEqual(result['error'], 'local_stop_remote_unknown')
        def broken(event):
            raise RuntimeError('private callback')
        result = self.run_cli(body, on_event=broken)
        self.assertEqual(result['state'], 'needs_reconciliation')
        self.assertEqual(result['error'], 'runtime_callback_error')

    def test_contradictory_terminal_events_are_unknown(self):
        result = self.run_cli('print(json.dumps({"type":"turn.failed"}))\n'
                             'print(json.dumps({"type":"turn.completed"}))\n')
        self.assertEqual(result['state'], 'needs_reconciliation')

    def test_tool_attempt_fails_closed(self):
        result = self.run_cli('print(json.dumps({"type":"item.started","item":{"type":"command_execution"}}),flush=True)\ntime.sleep(30)\n')
        self.assertEqual(result['state'], 'needs_reconciliation')
        self.assertEqual(result['error'], 'unsupported_tool_event')
        self.assertTrue(result['local_process_stopped'])

    def test_timeout_stop_remote_unknown(self):
        for stop in (False, True):
            event = threading.Event()
            timer = threading.Timer(0.2, event.set) if stop else None
            if timer:
                timer.start()
                self.addCleanup(timer.cancel)
            result = self.run_cli('print(json.dumps({"type":"turn.started"}),flush=True)\ntime.sleep(30)\n',
                stop_event=event, timeout=1 if stop else 0.2)
            self.assertEqual(result['state'], 'needs_reconciliation')
            self.assertTrue(result['local_process_stopped'])
            self.assertFalse(result['remote_cancel_verified'])
            self.assertEqual(result['error'], 'local_stop_remote_unknown' if stop else 'local_timeout_remote_unknown')

    def test_presubmit_stop(self):
        event = threading.Event()
        event.set()
        result = CodexRuntime(binary='/not/a/binary').execute('fixture', stop_event=event)
        self.assertEqual(result['state'], 'cancelled')
        self.assertFalse(result['submitted'])

    def test_unverified_versions_and_non_chatgpt_auth_never_dispatch(self):
        for version in ('codex-cli 0.162.1', 'codex-cli 0.163.1', 'codex-cli 0.164.0'):
            result = self.run_cli('raise RuntimeError("must not execute")\n', cli_version=version)
            self.assertEqual(result['state'], 'failed')
            self.assertEqual(result['error'], 'unsupported_cli_version')
            self.assertFalse(result['submitted'])
        result = self.run_cli('raise RuntimeError("must not execute")\n', auth='Logged in using API key')
        self.assertEqual(result['error'], 'chatgpt_auth_unavailable')
        self.assertFalse(result['submitted'])

    def test_malformed_and_bounded_output(self):
        for body in ('print("x" * 140000)\n', 'print("not json")\n'):
            result = self.run_cli(body)
            self.assertEqual(result['state'], 'needs_reconciliation')
            self.assertEqual(result['text'], '')
            self.assertTrue(result['local_process_stopped'])

    def test_environment_and_invocation_isolated(self):
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'fixture-secret', 'OTHER_SECRET': 'fixture'}):
            self.assertNotIn('OPENAI_API_KEY', clean_environment())
            self.assertNotIn('OTHER_SECRET', clean_environment())
        command = build_command('codex', 'gpt-6.1-sol', '/empty', '/instructions')
        for flag in ('--ignore-user-config', '--ignore-rules', '--strict-config', '--ephemeral'):
            self.assertIn(flag, command)
        for config in ('features.shell_tool=false', 'features.plugins=false', 'features.hooks=false',
            'features.multi_agent=false', 'features.memories=false', 'project_doc_max_bytes=0',
            'features.daemon_auto_start=false', 'features.tool_suggest=false',
            'features.tool_call_mcp_elicitation=false', 'features.skill_mcp_dependency_install=false',
            'features.auth_elicitation=false', 'features.multi_agent_v2=false'):
            self.assertIn(config, command)
        self.assertEqual(command[-1], '-')

    def test_text_limit_counts_utf8_bytes(self):
        result = self.run_cli('print(json.dumps({"type":"item.completed","item":{"type":"agent_message","text":"é"*9000}}))\n')
        self.assertEqual(result['state'], 'needs_reconciliation')
        self.assertEqual(result['error'], 'runtime_text_limit')

    def test_partial_is_snapshot_and_not_success(self):
        events = []
        result = self.run_cli('print(json.dumps({"type":"item.updated","item":{"type":"agent_message","text":"partial"}}))\n', on_event=events.append)
        self.assertEqual(events, [{'type':'text.partial','text':'partial','complete':False}])
        self.assertEqual(result['state'], 'needs_reconciliation')
        self.assertEqual(result['text'], '')

    def test_callback_failure_stops_child(self):
        def broken(event):
            raise RuntimeError('fixture')
        result = self.run_cli('print(json.dumps({"type":"turn.started"}),flush=True)\ntime.sleep(30)\n', on_event=broken)
        self.assertEqual(result['error'], 'runtime_callback_error')
        self.assertTrue(result['local_process_stopped'])

if __name__ == '__main__':
    unittest.main()
