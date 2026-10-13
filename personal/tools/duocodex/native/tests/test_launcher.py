from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from launcher import config
from build import normalize_workspace_lock


class SetupTests(unittest.TestCase):
    def test_config_preserves_user_preferences_and_rebinds_workspace(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            home = base / 'home'
            config(home, base / 'first', base / 'state')
            path = home / 'config.toml'
            text = path.read_text().replace('web_search = "live"', 'web_search = "live"\nmodel = "user-choice"')
            text += '\n[mcp_servers.personal]\ncommand = "my-server"\n'
            path.write_text(text)
            config(home, base / 'second', base / 'state')
            result = path.read_text()
            self.assertIn('model = "user-choice"', result)
            self.assertIn('[mcp_servers.personal]', result)
            self.assertIn(str(base / 'second'), result)
            self.assertNotIn(str(base / 'first'), result)

    def test_lock_normalization_preserves_external_dependencies(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'codex-rs').mkdir()
            path = root / 'codex-rs' / 'Cargo.lock'
            path.write_text('[[package]]\nname = "local"\nversion = "0.0.0"\n'
                            '[[package]]\nname = "external"\nversion = "0.0.0"\nsource = "registry+x"\n')
            normalize_workspace_lock(root)
            text = path.read_text()
            self.assertIn('name = "local"\nversion = "0.162.1"', text)
            self.assertIn('name = "external"\nversion = "0.0.0"', text)
            normalize_workspace_lock(root)
            self.assertEqual(path.read_text(), text)
