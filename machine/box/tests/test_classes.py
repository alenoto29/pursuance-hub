import re
import tempfile
import unittest

from _helpers import EXAMPLE, write_config
from box import classes
from box.classes import ConfigError


class ConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def load(self, text):
        return classes.load(write_config(self.tmp.name, text))

    def test_example_loads(self):
        cfg = self.load(EXAMPLE)
        self.assertEqual(set(cfg.classes), {'classify', 'extract', 'summarize', 'draft', 'code', 'judge', 'personal'})
        self.assertEqual(cfg.classes['classify'].tiers(), ('T1', 'T3'))
        self.assertEqual(cfg.classes['judge'].tiers(), ('T3', 'T4'))
        self.assertEqual(cfg.classes['extract'].tiers(), ('T0', 'T1', 'T3'))
        self.assertEqual(cfg.run_token_cap, 40000)
        self.assertEqual((cfg.models['T3']['overhead_tokens'], cfg.models['T4']['overhead_tokens']), (14000, 900))
        self.assertEqual(cfg.t4_daily_cap, 10)

    def test_missing_class_field(self):
        text = EXAMPLE.replace('validator = "nonempty"\nsystem = "You are a careful', 'system = "You are a careful')
        with self.assertRaisesRegex(ConfigError, 'validator.*classes.code'):
            self.load(text)

    def test_system_prompt_too_long(self):
        long = ' '.join(['parola'] * 300)
        text = EXAMPLE.replace('system = "Summarize the text', f'system = "{long} Summarize the text')
        with self.assertRaisesRegex(ConfigError, 'parole.*summarize'):
            self.load(text)

    def test_num_ctx_missing(self):
        text = EXAMPLE.replace('fallback = ""                   # modello Ollama di ripiego se il principale non è installato\nnum_ctx = 8192\n',
                               'fallback = ""\n')
        with self.assertRaisesRegex(ConfigError, r'num_ctx.*models\.T1'):
            self.load(text)

    def test_max_input_over_num_ctx(self):
        text = EXAMPLE.replace('max_input_tokens = 6000\nthink = false\n\n[classes.summarize]', 'max_input_tokens = 9000\nthink = false\n\n[classes.summarize]')
        with self.assertRaisesRegex(ConfigError, 'supera num_ctx'):
            self.load(text)

    def test_think_must_be_bool(self):
        text = EXAMPLE.replace('max_input_tokens = 4000\nthink = true\n\n# Esempio', 'max_input_tokens = 4000\nthink = "yes"\n\n# Esempio')
        with self.assertRaisesRegex(ConfigError, 'think'):
            self.load(text)

    def test_no_t2_tier(self):
        with self.assertRaisesRegex(ConfigError, 'T2'):
            self.load(EXAMPLE.replace('start_tier = "T1"\nmax_tier = "T3"\nvalidator = "label_in"', 'start_tier = "T2"\nmax_tier = "T3"\nvalidator = "label_in"'))

    def test_compute_example_loads(self):
        text = EXAMPLE + '\n' + re.sub(r'^# ?', '', EXAMPLE.split('# Esempio di classe')[1].split('\n', 1)[1], flags=re.M)
        cfg = self.load(text)
        self.assertEqual(cfg.classes['sum'].compute, 'sum_fields')

    def test_bad_overhead(self):
        with self.assertRaisesRegex(ConfigError, 'overhead_tokens.*models.T3'):
            self.load(EXAMPLE.replace('overhead_tokens = 14000', 'overhead_tokens = -1'))

    def test_codex_accounts_validated(self):
        with self.assertRaisesRegex(ConfigError, 'label'):
            self.load(EXAMPLE.replace('label = "B"\n', ''))
        with self.assertRaisesRegex(ConfigError, 'duplicate'):
            self.load(EXAMPLE.replace('label = "B"', 'label = "A"'))

    def test_missing_file(self):
        with self.assertRaisesRegex(ConfigError, 'non trovata'):
            classes.load(self.tmp.name + '/nope.toml')


class ValidatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.cfg = classes.load(write_config(tmp.name))
        tmp.cleanup()

    def v(self, name, text):
        return classes.validate(self.cfg.classes[name], text)

    def test_nonempty(self):
        self.assertTrue(self.v('code', 'print(1)')[0])
        self.assertFalse(self.v('code', '   ')[0])

    def test_maxlen(self):
        self.assertTrue(self.v('summarize', 'breve')[0])
        self.assertFalse(self.v('summarize', 'x' * 1501)[0])

    def test_label_in(self):
        self.assertEqual(self.v('classify', ' Positive.\n')[:2], (True, 'positive'))
        self.assertFalse(self.v('classify', 'molto positivo')[0])

    def test_json_keys(self):
        ok, out, _ = self.v('judge', '```json\n{"verdict": "A", "why": "costa meno"}\n```')
        self.assertTrue(ok)
        self.assertEqual(out, '{"verdict": "A", "why": "costa meno"}')
        ok, _, why = self.v('judge', '{"verdict": "A"}')
        self.assertFalse(ok)
        self.assertIn('why', why)
        self.assertFalse(self.v('judge', 'non è json')[0])


if __name__ == '__main__':
    unittest.main()
