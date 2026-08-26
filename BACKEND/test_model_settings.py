import os
import unittest
from unittest.mock import patch

from app import get_model_settings, is_likely_api_key


class ModelSettingsTests(unittest.TestCase):
    @patch.dict(os.environ, {
        "LLM_PROVIDER": "openrouter",
        "OPENROUTER_API_KEY": "sk-or-test",
        "OPENROUTER_MODEL": "deepseek/deepseek-v4-flash",
    }, clear=False)
    @patch("app.load_dotenv")
    def test_openrouter_settings(self, _load_dotenv):
        settings = get_model_settings()
        self.assertEqual(settings["provider"], "openrouter")
        self.assertEqual(settings["model"], "deepseek/deepseek-v4-flash")
        self.assertIn("openrouter.ai", settings["url"])

    def test_provider_key_prefixes(self):
        self.assertTrue(is_likely_api_key("openrouter", "sk-or-example"))
        self.assertTrue(is_likely_api_key("groq", "gsk_example"))
        self.assertFalse(is_likely_api_key("openrouter", "gsk_example"))


if __name__ == "__main__":
    unittest.main()
