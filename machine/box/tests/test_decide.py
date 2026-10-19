import re
import unittest

from _helpers import BOX_DIR, EXAMPLE, BoxCase, FakeOllama
from box.errorclass import ProviderError
from box.providers import Reply, Unavailable

SUMMARY = Reply('Breve riassunto.', 100, 20, 'm')


class DecideTest(BoxCase, unittest.TestCase):
    def test_router_picks_class(self):
        o = FakeOllama(decide=[('extract', 0.94, 153)])
        box, led = self.box(ollama=o, text=EXAMPLE.replace('keys = []', 'keys = ["a"]'))
        out = box.run('estrai il JSON da questo testo: {"a": 1}')
        self.assertEqual((out.status, out.cls, out.text), ('ok', 'extract', '{"a": 1}'))
        rows = led.rows(out.run_id)
        self.assertEqual([(r['tier'], r['status']) for r in rows], [('router', 'ok'), ('T0', 'ok')])
        self.assertEqual(rows[0]['model'], 'tev1:0.8b-q8_0')   # model name comes from config
        self.assertEqual(o.decide_s.calls[0][1]['state'], 'estrai il JSON da questo testo: {"a": 1}')
        self.assertEqual(set(o.decide_s.calls[0][1]['criteria']), set(box.cfg.classes))

    def test_low_confidence_asks_t1(self):
        o = FakeOllama(decide=[('summarize', 0.36, 140)], chat=[Reply('extract', 50, 2, 'm'), Reply('{"x": 2}', 90, 9, 'm')])
        box, led = self.box(ollama=o)
        out = box.run('qualcosa di ambiguo')
        self.assertEqual(out.cls, 'extract')
        rows = led.rows(out.run_id)
        self.assertEqual([(r['tier'], r['status'], r['error_reason']) for r in rows][:2],
                         [('router', 'rejected', 'low_confidence'), ('router', 'ok', None)])
        self.assertEqual(rows[1]['model'], 'qwen3:8b')
        self.assertIs(o.chat_s.calls[0][1]['think'], False)

    def test_invalid_choice_uses_default(self):
        o = FakeOllama(decide=[('ballare', 0.9, 10)], chat=[SUMMARY])
        box, led = self.box(ollama=o)
        out = box.run('testo da riassumere')
        self.assertEqual(out.cls, 'summarize')
        r = led.rows(out.run_id)[0]
        self.assertEqual((r['tier'], r['status'], r['class'], r['error_reason']), ('router', 'rejected', 'summarize', 'invalid_choice'))

    def test_low_confidence_then_t1_invalid_uses_default(self):
        o = FakeOllama(decide=[('code', 0.2, 10)], chat=[Reply('boh non so', 5, 3, 'm'), SUMMARY])
        box, _ = self.box(ollama=o)
        self.assertEqual(box.run('mah').cls, 'summarize')

    def test_router_unavailable_uses_default(self):
        o = FakeOllama(decide=[Unavailable('Ollama non raggiungibile')], chat=[SUMMARY])
        box, led = self.box(ollama=o)
        out = box.run('testo')
        self.assertEqual(out.cls, 'summarize')
        self.assertEqual(led.rows(out.run_id)[0]['error_reason'], 'unavailable')
        o = FakeOllama(decide=[ProviderError('boom', status=500)], chat=[SUMMARY])
        box, _ = self.box(ollama=o)
        self.assertEqual(box.run('testo 2').cls, 'summarize')

    def test_explicit_class_skips_router(self):
        o = FakeOllama(decide=[], chat=[SUMMARY])
        box, led = self.box(ollama=o)
        out = box.run('testo', 'summarize')
        self.assertEqual(o.decide_s.calls, [])
        self.assertNotIn('router', [r['tier'] for r in led.rows(out.run_id)])

    def test_no_model_names_in_code(self):
        pat = re.compile(r'qwen|tev1|bonsai|\bllama|mistral|gemma|kimi|opus|sonnet|haiku|gpt-|o3\b|o4-mini|deepseek', re.I)
        hits = []
        for p in sorted((BOX_DIR / 'box').rglob('*.py')):
            for i, line in enumerate(p.read_text().splitlines(), 1):
                if pat.search(line):
                    hits.append(f'{p.name}:{i}: {line.strip()}')
        self.assertEqual(hits, [])


if __name__ == '__main__':
    unittest.main()
