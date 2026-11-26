import os
import unittest
from unittest.mock import patch

from app import get_model_settings, is_likely_api_key, response_max_tokens


class ModelSettingsTests(unittest.TestCase):
    @patch.dict(os.environ, {
        "LLM_PROVIDER": "openrouter",
        "OPENROUTER_API_KEY": "sk-or-test",
        "OPENROUTER_MODEL": "deepseek/deepseek-v4-flash",
        "OPENROUTER_MAX_TOKENS": "",
        "OPENROUTER_RETRY_MAX_TOKENS": "",
        "LLM_MAX_TOKENS": "",
        "LLM_RETRY_MAX_TOKENS": "",
    }, clear=False)
    @patch("app.load_dotenv")
    def test_openrouter_settings(self, _load_dotenv):
        settings = get_model_settings()
        self.assertEqual(settings["provider"], "openrouter")
        self.assertEqual(settings["model"], "deepseek/deepseek-v4-flash")
        self.assertIn("openrouter.ai", settings["url"])
        self.assertEqual(settings["max_tokens"], 8192)
        self.assertEqual(settings["retry_max_tokens"], 16384)
        self.assertLessEqual(settings["timeout_seconds"], 300)
        self.assertLessEqual(settings["response_deadline_seconds"], 300)

    @patch.dict(os.environ, {
        "LLM_PROVIDER": "openrouter",
        "OPENROUTER_API_KEY": "sk-or-test",
        "OPENROUTER_MAX_TOKENS": "12000",
        "OPENROUTER_RETRY_MAX_TOKENS": "20000",
    }, clear=False)
    @patch("app.load_dotenv")
    def test_openrouter_token_limits_are_configurable(self, _load_dotenv):
        settings = get_model_settings()
        self.assertEqual(settings["max_tokens"], 12000)
        self.assertEqual(settings["retry_max_tokens"], 20000)

    def test_provider_key_prefixes(self):
        self.assertTrue(is_likely_api_key("openrouter", "sk-or-example"))
        self.assertTrue(is_likely_api_key("groq", "gsk_example"))
        self.assertFalse(is_likely_api_key("openrouter", "gsk_example"))

    @patch.dict(os.environ, {"FAST_RESPONSE_MAX_TOKENS": ""}, clear=False)
    def test_response_token_limit_is_small_for_fast_chat(self):
        settings = {"max_tokens": 8192}
        self.assertEqual(response_max_tokens(settings, "technical_question"), 900)
        self.assertEqual(response_max_tokens(settings, "follow_up"), 900)


if __name__ == "__main__":
    unittest.main()
