import asyncio
import json
import os
from pathlib import Path
import signal
import sys
import tempfile
import tomllib
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cli import classify, management_arguments
from config import update_config
from live_check import validate_continuity, read_evidence
from supervisor import close_process
from storage import atomic_auth, reconcile_auth


class Contracts(unittest.TestCase):
    def test_naive_refresh_version_cannot_overwrite_profile(self):
        from storage import reconcile_auth
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory) / 'engine.json', Path(directory) / 'profile.json'
            original = json.dumps({'tokens': {'account_id': 'synthetic-owner', 'access_token': 'old'},
                                   'last_refresh': '2026-10-13T10:00:00Z'}).encode()
            atomic_auth(target, original)
            atomic_auth(source, json.dumps({'tokens': {'account_id': 'synthetic-owner', 'access_token': 'new'},
                                            'last_refresh': '2026-10-13T12:00:00'}).encode())
            with self.assertRaisesRegex(RuntimeError, 'Ambiguous'):
                reconcile_auth(source, target, 'synthetic-owner')
            self.assertEqual(target.read_bytes(), original)

    def test_cli_aliases_and_options(self):
        for command in ('exec', 'e', 'review'):
            with self.assertRaisesRegex(ValueError, 'unsupported'):
                classify(['-m','model','--config','x=1',command,'prompt'])
        for command in ('resume','fork'):
            self.assertEqual(classify(['--model=x',command,'--last'])[0], 'interactive')
        for command in ('logout','update','queue','app-server','cloud','cloud-tasks','remote-control'):
            with self.assertRaises(ValueError):
                classify(['-m','model',command])
        self.assertEqual(management_arguments(['-C','workspace','login','A'],'login'),['login','A'])
        with self.assertRaises(ValueError):
            classify(['--future-daemon-option'])

    def test_subscription_environment_removes_cloud_credentials_and_endpoint_overrides(self):
        from unittest.mock import patch
        from core import account_env
        values = {'OPENAI_BASE_URL': 'private', 'OPENAI_API_KEY': 'synthetic', 'AWS_ACCESS_KEY_ID': 'synthetic',
                  'AZURE_OPENAI_ENDPOINT': 'private', 'GOOGLE_APPLICATION_CREDENTIALS': 'private',
                  'GEMINI_API_KEY': 'synthetic', 'CHATGPT_BASE_URL': 'private'}
        with patch.dict(os.environ, values):
            env = account_env(Path('/synthetic-home'))
        for key in values:
            self.assertNotIn(key, env)
        self.assertEqual(env['CODEX_HOME'], '/synthetic-home')

    def test_commented_quoted_toml_table_and_nested(self):
        for header in ('[mcp_servers.duocodex] # comment','[mcp_servers."duocodex"]', "[ 'mcp_servers' . 'duocodex' ]"):
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory)/'config.toml'
                path.write_text('model="mine"\r\n'+header+'\r\ncommand="old"\r\n[mcp_servers.duocodex.env]\r\nX="old"\r\n[mcp_servers.other]\r\ncommand="keep"\r\n')
                update_config(path,'','[mcp_servers.duocodex]\ncommand="new"\n')
                data=tomllib.loads(path.read_text())
                self.assertEqual(data['mcp_servers']['duocodex'],{'command':'new'})
                self.assertEqual(data['mcp_servers']['other']['command'],'keep')
                self.assertEqual(data['model'],'mine')

    def test_invalid_config_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'config.toml'; path.write_text('broken = [')
            with self.assertRaises(tomllib.TOMLDecodeError):
                update_config(path,'','[mcp_servers.duocodex]\ncommand="new"\n')
            self.assertEqual(path.read_text(),'broken = [')

    def test_unique_atomic_writes_leave_complete_payload(self):
        import concurrent.futures
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'auth.json'
            payloads=[json.dumps({'synthetic':i,'data':'x'*1000}).encode() for i in range(20)]
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
                list(pool.map(lambda raw: atomic_auth(path,raw),payloads))
            self.assertIn(path.read_bytes(),payloads)
            self.assertEqual(list(path.parent.glob('.auth-*')),[])
            self.assertEqual(path.stat().st_mode & 0o777,0o600)

    def test_interrupted_atomic_write_preserves_old_credentials(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'auth.json'
            atomic_auth(path,b'old-synthetic')
            with patch.object(Path,'replace',side_effect=OSError('synthetic disk error')):
                with self.assertRaises(OSError):
                    atomic_auth(path,b'new-synthetic')
            self.assertEqual(path.read_bytes(),b'old-synthetic')
            self.assertEqual(list(path.parent.glob('.auth-*')),[])

    def test_refresh_compare_and_replace_serializes_with_target_writers(self):
        import concurrent.futures
        def payload(hour):
            return json.dumps({'tokens': {'account_id': 'synthetic-owner', 'access_token': str(hour)},
                               'last_refresh': f'2026-10-13T{hour:02d}:00:00Z'}).encode()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'profile' / 'auth.json'
            sources = [Path(directory) / f'engine-{hour}' / 'auth.json' for hour in range(11, 16)]
            atomic_auth(target, payload(10))
            for hour, source in enumerate(sources, 11):
                atomic_auth(source, payload(hour))
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
                list(pool.map(lambda source: reconcile_auth(source, target, 'synthetic-owner'), sources))
            self.assertEqual(target.read_bytes(), payload(15))

    def test_refresh_owner_mismatch_never_overwrites_target(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'engine' / 'auth.json'
            target = Path(directory) / 'profile' / 'auth.json'
            def payload(owner):
                return json.dumps({'tokens': {'account_id': owner, 'access_token': 'synthetic'},
                                   'last_refresh': '2026-10-13T12:00:00Z'}).encode()
            atomic_auth(target, payload('expected'))
            atomic_auth(source, payload('foreign'))
            with self.assertRaisesRegex(RuntimeError, 'owner mismatch'):
                reconcile_auth(source, target, 'expected')
            self.assertEqual(target.read_bytes(), payload('expected'))

    def test_pinned_method_classification_matches_committed_surface(self):
        from proxy import METHODS
        fixture = json.loads((Path(__file__).parent / 'fixtures' / 'upstream-methods.json').read_text())
        classification = json.loads((Path(__file__).resolve().parents[1] / 'methods.json').read_text())
        self.assertEqual(classification['upstreamCommit'], fixture['upstreamCommit'])
        self.assertEqual(set(classification['methods']), set(fixture['clientMethods']))
        self.assertEqual(METHODS['turn/start'],'admission')
        self.assertEqual(METHODS['thread/goal/set'],'unsupported')
        self.assertEqual(METHODS['thread/realtime/start'],'unsupported')
        self.assertEqual(METHODS['account/rateLimitResetCredit/consume'],'owner_mutation')
        self.assertEqual(METHODS['turn/interrupt'],'control')

    def test_textual_markers_do_not_prove_continuity(self):
        with self.assertRaises(ValueError):
            validate_continuity([{'kind':'agentMessage','text':'DUOCODEX_LIVE_END_42'}])
        start={'kind':'process_started','sessionId':'s','engineId':'e','threadId':'t','owner':'A'}
        poll={'kind':'process_polled','sessionId':'other','engineId':'e','threadId':'t','owner':'B','exitCode':0,
              'ownerAcknowledged':True,'sessionIdSource':'native_tool_result'}
        with self.assertRaises(ValueError):
            validate_continuity([start,poll])
        poll['sessionId']='s'
        self.assertTrue(validate_continuity([start,poll]))

    def test_continuity_evidence_order_size_and_file_contract(self):
        start = {'kind': 'process_started', 'sessionId': 's', 'engineId': 'e', 'threadId': 't', 'owner': 'A'}
        poll = {'kind': 'process_polled', 'sessionId': 's', 'engineId': 'e', 'threadId': 't', 'owner': 'B',
                'exitCode': 0, 'ownerAcknowledged': True, 'sessionIdSource': 'native_tool_result'}
        with self.assertRaises(ValueError):
            validate_continuity([poll, start])
        for value in ({}, [None], [{}] * 4097):
            with self.assertRaises(ValueError):
                validate_continuity(value)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'evidence.json'
            path.write_text(json.dumps([start, poll]))
            self.assertTrue(validate_continuity(read_evidence(path)))
            path.write_bytes(b' ' * (1024 * 1024 + 1))
            with self.assertRaisesRegex(ValueError, 'too large'):
                read_evidence(path)
            link = Path(directory) / 'link.json'
            link.symlink_to(path)
            with self.assertRaises(OSError):
                read_evidence(link)
            fifo = Path(directory) / 'pipe'
            os.mkfifo(fifo)
            with self.assertRaisesRegex(ValueError, 'regular'):
                read_evidence(fifo)


class SupervisorTests(unittest.IsolatedAsyncioTestCase):
    async def test_ignoring_term_process_is_killed_and_close_idempotent(self):
        process=await asyncio.create_subprocess_exec(sys.executable,'-c',
            'import signal,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);print("ready",flush=True);time.sleep(60)',
            stdout=asyncio.subprocess.PIPE,start_new_session=True)
        await process.stdout.readline()
        await asyncio.wait_for(close_process(process,grace=.1),1)
        self.assertEqual(process.returncode,-signal.SIGKILL)
        await close_process(process,grace=.1)

    async def test_root_exit_still_cleans_owned_descendant_group(self):
        process = await asyncio.create_subprocess_exec(sys.executable, '-c',
            'import os,signal,time;pid=os.fork();'
            'signal.signal(signal.SIGTERM,signal.SIG_IGN);'
            'print("ready",flush=True);time.sleep(60) if pid == 0 else None',
            stdout=asyncio.subprocess.PIPE, start_new_session=True)
        await process.stdout.readline()
        await asyncio.sleep(.05)
        await asyncio.wait_for(close_process(process, grace=.1), 1)
        self.assertIsNotNone(process.returncode)
        self.assertEqual(await asyncio.wait_for(process.stdout.read(), 1), b'ready\n')
