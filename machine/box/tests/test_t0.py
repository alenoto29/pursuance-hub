import json
import tempfile
import unittest

from _helpers import EXAMPLE, write_config
from box import classes, t0


def load():
    tmp = tempfile.TemporaryDirectory()
    text = EXAMPLE + '\n[classes.sum]\ndescription = "x"\nstart_tier = "T1"\nmax_tier = "T3"\nvalidator = "json_keys"\n' \
        'keys = ["a", "b"]\ncompute = "sum_fields"\nsystem = "Extract a and b as JSON."\nmax_input_tokens = 2000\nthink = false\n'
    cfg = classes.load(write_config(tmp.name, text))
    tmp.cleanup()
    return cfg


class T0Test(unittest.TestCase):
    cfg = load()

    def test_extract_with_json(self):
        out = t0.extract('ecco i dati: {"nome": "Enel", "a": 1, "b": 2, "prezzo": 0.12} fine', self.cfg.classes['sum'])
        self.assertEqual(json.loads(out), {'nome': 'Enel', 'a': 1, 'b': 2, 'prezzo': 0.12})

    def test_extract_without_required_keys_skips_t0(self):
        # keys = [] can't tell "JSON already here" from "transform this JSON"
        self.assertIsNone(t0.extract('converti in JSON con chiavi nome,prezzo: {"supplier": "Enel"}', self.cfg.classes['extract']))

    def test_extract_without_json(self):
        self.assertIsNone(t0.extract('nessun json qui, solo testo', self.cfg.classes['extract']))

    def test_extract_missing_required_key(self):
        jc = self.cfg.classes['sum']
        self.assertIsNone(t0.extract('{"a": 1}', jc))

    def test_sum_fields_numbers_come_from_handler(self):
        # the "model" claims a wrong total; the handler ignores it and computes its own
        data = {'a': 12.5, 'b': '7,25', 'total': 999}
        out = json.loads(t0.COMPUTE['sum_fields'](data, self.cfg.classes['sum']))
        self.assertEqual(out, {'a': 12.5, 'b': 7.25, 'total': 19.75})

    def test_sum_fields_italian_formats(self):
        out = json.loads(t0.COMPUTE['sum_fields']({'a': '1.234,50', 'b': '0,0875'}, self.cfg.classes['sum']))
        self.assertEqual(out['total'], 1234.5875)
        with self.assertRaises(t0.ComputeError):   # ambiguous grouping is refused, never guessed
            t0.COMPUTE['sum_fields']({'a': '1.23,4', 'b': 1}, self.cfg.classes['sum'])

    def test_sum_fields_rejects_non_numbers(self):
        with self.assertRaises(t0.ComputeError):
            t0.COMPUTE['sum_fields']({'a': 'dodici', 'b': 1}, self.cfg.classes['sum'])
        with self.assertRaises(t0.ComputeError):
            t0.COMPUTE['sum_fields']({'a': True, 'b': 1}, self.cfg.classes['sum'])


if __name__ == '__main__':
    unittest.main()
