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

    def test_detects_short_english_power_supply_question(self):
        self.assertEqual(
            detect_response_language("Is a 700W power supply enough for an RTX 3080 and an i5-14400F"),
            "en",
        )


if __name__ == "__main__":
    unittest.main()
