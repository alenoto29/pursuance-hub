"""8.1: real `app.py serve` process — single instance per data-dir and clean SIGTERM stop. Simulation only, no provider."""
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def listening(port):
    with socket.socket() as s:
        return s.connect_ex(('127.0.0.1', port)) == 0


class LifecycleTest(unittest.TestCase):
    def serve(self, data_dir, port):
        return subprocess.Popen([sys.executable, '-u', str(ROOT / 'app.py'), 'serve', '--data-dir', str(data_dir),
                                 '--port', str(port)], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def wait_listening(self, port, proc):
        deadline = time.time() + 20
        while time.time() < deadline:
            if listening(port):
                return
            self.assertIsNone(proc.poll(), proc.stdout.read() if proc.poll() is not None else '')
            time.sleep(.1)
        self.fail('server did not start')

    def test_single_instance_and_clean_sigterm(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, port = Path(tmp) / 'data', free_port()
            first = self.serve(data, port)
            try:
                self.wait_listening(port, first)
                second = self.serve(data, free_port())
                out, _ = second.communicate(timeout=20)
                self.assertEqual(second.returncode, 75)
                self.assertIn('nessuna seconda istanza', out)
                first.send_signal(signal.SIGTERM)
                self.assertEqual(first.wait(timeout=30), 0)
                self.assertFalse(listening(port))
                again = self.serve(data, port)
                with again:
                    self.wait_listening(port, again)
                    again.send_signal(signal.SIGTERM)
                    self.assertEqual(again.wait(timeout=30), 0)
            finally:
                if first.poll() is None:
                    first.kill()
                    first.wait()
                first.stdout.close()


if __name__ == '__main__':
    unittest.main()
