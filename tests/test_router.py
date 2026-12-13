import io
import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import router


def fake_response(payload):
    return io.BytesIO(json.dumps(payload).encode())


class TestRouter(unittest.TestCase):
    def test_config_shape(self):
        for profile, chain in router.CFG["profiles"].items():
            self.assertTrue(chain, profile)
            for route in chain:
                self.assertIn(route["provider"], router.CFG["providers"])

    def test_fallback_on_failure(self):
        ok = {"model": "m2", "choices": [{"message": {"content": "hello"}}]}
        calls = []

        def flaky(provider, model, prompt, timeout=90):
            calls.append(provider)
            if len(calls) == 1:
                raise RuntimeError("429")
            return model, "hello"

        with patch.object(router, "call", side_effect=flaky):
            provider, model, text, errors = router.ask("writing", "hi")
        self.assertEqual(text, "hello")
        self.assertEqual(len(errors), 1)

    def test_empty_reply_raises(self):
        payload = {"model": "m", "choices": [{"message": {"content": "  "}}]}
        with patch("urllib.request.urlopen", return_value=fake_response(payload)):
            with self.assertRaises(RuntimeError):
                router.call("blockrun", "some-model", "hi")

    def test_missing_key_raises(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                router.call("groq", "some-model", "hi")


if __name__ == "__main__":
    unittest.main()
