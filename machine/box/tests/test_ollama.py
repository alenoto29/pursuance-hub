import unittest
from unittest import mock

import _helpers  # noqa: F401
from box.errorclass import ProviderError, classify
from box.providers import Unavailable
from box.providers.ollama import Ollama


class FakeTransport:
    def __init__(self, response=None, exc=None):
        self.response, self.exc, self.calls = response, exc, []

    def __call__(self, url, payload, timeout):
        self.calls.append((url, payload, timeout))
        if self.exc:
            raise self.exc
        return self.response


OK = {'message': {'role': 'assistant', 'content': '<think>hmm</think>\nRiassunto breve.'},
      'prompt_eval_count': 651, 'eval_count': 227}


class OllamaTest(unittest.TestCase):
    def test_chat_payload_and_reply(self):
        tr = FakeTransport(OK)
        r = Ollama('http://127.0.0.1:11434/', 180, 300, tr).chat('m1', 8192, 'sys', 'testo', think=False)
        url, p, timeout = tr.calls[0]
        self.assertEqual(url, 'http://127.0.0.1:11434/api/chat')
        self.assertEqual(p['options'], {'num_ctx': 8192})
        self.assertIs(p['stream'], False)
        self.assertIs(p['think'], False)
        self.assertNotIn('format', p)
        self.assertEqual(timeout, 180)
        self.assertEqual((r.text, r.tokens_in, r.tokens_out, r.model), ('Riassunto breve.', 651, 227, 'm1'))

    def test_think_and_json(self):
        tr = FakeTransport(OK)
        Ollama('http://x', 180, 300, tr).chat('m1', 4096, 'sys', 'p', think=True, want_json=True)
        p, timeout = tr.calls[0][1], tr.calls[0][2]
        self.assertIs(p['think'], True)
        self.assertEqual(p['format'], 'json')
        self.assertEqual(p['options']['num_ctx'], 4096)
        self.assertEqual(timeout, 300)

    def test_num_ctx_required(self):
        with self.assertRaises(ProviderError):
            Ollama('http://x', transport=FakeTransport(OK)).chat('m1', None, 's', 'p')

    def test_timeout_is_retryable(self):
        o = Ollama('http://x', transport=FakeTransport(exc=ProviderError('ollama timed out', code='ETIMEDOUT')))
        with self.assertRaises(ProviderError) as cm:
            o.chat('m1', 8192, 's', 'p')
        c = classify(cm.exception)
        self.assertEqual(c['reason'], 'timeout')
        self.assertTrue(c['retryable'])

    def test_oom_is_local_memory(self):
        e = ProviderError('ollama http 500: model requires more system memory (17 GiB)', status=500, local_memory=True)
        o = Ollama('http://x', transport=FakeTransport(exc=e))
        with self.assertRaises(ProviderError) as cm:
            o.chat('m1', 8192, 's', 'p')
        self.assertEqual(classify(cm.exception)['reason'], 'local_memory')
        # an error inside a 200 body is caught too
        o = Ollama('http://x', transport=FakeTransport({'error': 'failed to allocate buffer: out of memory'}))
        with self.assertRaises(ProviderError) as cm:
            o.chat('m1', 8192, 's', 'p')
        self.assertEqual(classify(cm.exception)['reason'], 'local_memory')

    def test_not_running_is_unavailable(self):
        o = Ollama('http://x', transport=FakeTransport(exc=Unavailable('Ollama non raggiungibile')))
        with self.assertRaises(Unavailable):
            o.chat('m1', 8192, 's', 'p')

    def test_model_missing_is_model_not_found(self):
        e = ProviderError("ollama http 404: model 'm1' not found", status=404)
        with self.assertRaises(ProviderError) as cm:
            Ollama('http://x', transport=FakeTransport(exc=e)).chat('m1', 8192, 's', 'p')
        self.assertEqual(classify(cm.exception)['reason'], 'model_not_found')

    def test_non_dict_error_body(self):
        import io, urllib.error
        from box.providers.ollama import urllib_transport
        err = urllib.error.HTTPError('http://x/api/chat', 502, 'Bad Gateway', {}, io.BytesIO(b'"bad gateway"'))
        self.addCleanup(err.close)
        with mock.patch('urllib.request.urlopen', side_effect=err):
            with self.assertRaises(ProviderError) as cm:
                urllib_transport('http://x/api/chat', {}, 5)
        self.assertEqual(classify(cm.exception)['reason'], 'overloaded')

    def test_decide(self):
        tr = FakeTransport({'answers': {'job_class': {'type': 'choice', 'choice': 'extract', 'confidence': 0.94,
                                                      'probabilities': {'extract': 0.96}}},
                            'usage': {'input_tokens': 153, 'output_tokens': 0}})
        choice, conf, tin = Ollama('http://x', transport=tr).decide('r', 8192, 'testo', 'job_class',
                                                                    {'extract': 'd'}, 'Which?')
        self.assertEqual((choice, conf, tin), ('extract', 0.94, 153))
        url, p, _ = tr.calls[0]
        self.assertTrue(url.endswith('/v1/systemone'))
        self.assertEqual(p['options'], {'num_ctx': 8192})
        self.assertEqual(p['questions']['job_class']['criteria'], {'extract': 'd'})


if __name__ == '__main__':
    unittest.main()
