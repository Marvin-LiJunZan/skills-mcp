import json
import unittest

from local_router import _rewrite_payload


class GeminiHighRoutingTests(unittest.TestCase):
    def test_legacy_high_aliases_use_tiered_with_high_effort(self):
        for route, model in (
            ("gemini-junzan", "gemini-3.8-flash-high-junzan"),
            ("gemini-lili", "gemini-3.8-flash-high-lili"),
            ("default", "gemini-3.8-flash-high"),
        ):
            with self.subTest(route=route, model=model):
                messages = [{"role": "user", "content": "hello"}]
                payload = json.dumps({"model": model, "messages": messages, "stream": True}).encode()
                result = json.loads(_rewrite_payload(route, payload))
                self.assertEqual(result["model"], "antigravity/gemini-3.8-flash-tiered")
                self.assertEqual(result["reasoning_effort"], "high")
                self.assertEqual(result["messages"], messages)
                self.assertTrue(result["stream"])

    def test_explicit_effort_is_preserved(self):
        payload = json.dumps({"model": "gemini-3.8-flash-high-junzan", "reasoning_effort": "medium"}).encode()
        result = json.loads(_rewrite_payload("gemini-junzan", payload))
        self.assertEqual(result["reasoning_effort"], "medium")

    def test_plain_flash_keeps_its_endpoint(self):
        payload = json.dumps({"model": "gemini-3.8-flash"}).encode()
        result = json.loads(_rewrite_payload("gemini-junzan", payload))
        self.assertEqual(result["model"], "antigravity/gemini-3.8-flash")
        self.assertNotIn("reasoning_effort", result)


if __name__ == "__main__":
    unittest.main()
