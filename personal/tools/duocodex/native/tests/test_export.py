import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('distribution_export', Path(__file__).resolve().parents[2] / 'export.py')
exporter = importlib.util.module_from_spec(spec); spec.loader.exec_module(exporter)


class ExportTests(unittest.TestCase):
    def test_allowlist_excludes_state_and_personal_history(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); source = root / 'source'; (source / 'native').mkdir(parents=True)
            (source / 'README.md').write_text('safe'); (source / 'auth.json').write_text('synthetic-private'); (source / 'native/state.json').write_text('private')
            target = root / 'export'; exporter.export(source, target)
            self.assertFalse((target / 'auth.json').exists()); self.assertFalse((target / 'native/state.json').exists())
            self.assertTrue((target / 'EXPORT-MANIFEST.json').is_file())

    def test_secret_is_rejected_before_destination_created(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); source = root / 'source'; (source / 'native').mkdir(parents=True)
            (source / 'README.md').write_text('sk-' + 'SYNTHETIC_ONLY_' * 4)
            with self.assertRaisesRegex(ValueError, 'Probable secret'): exporter.export(source, root / 'export')
            self.assertFalse((root / 'export').exists())

    def test_archive_is_deterministic(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); source = root / 'source'; source.mkdir(); (source / 'safe.md').write_text('same')
            exporter.archive(source, root / 'one.tar'); exporter.archive(source, root / 'two.tar')
            self.assertEqual((root / 'one.tar').read_bytes(), (root / 'two.tar').read_bytes())
