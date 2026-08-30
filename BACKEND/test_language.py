import unittest

from language import detect_response_language


class LanguageDetectionTests(unittest.TestCase):
    def test_detects_english_with_typos(self):
        self.assertEqual(
            detect_response_language("how to biuld a gaming pc whit 1500 us dolars?"),
            "en",
        )

    def test_keeps_portuguese_for_portuguese_question(self):
        self.assertEqual(
            detect_response_language("como montar um pc gamer de 6 mil reais?"),
            "pt",
        )


if __name__ == "__main__":
    unittest.main()
