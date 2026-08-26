import unittest

from app import clean_model_answer


class ResponseCleanupTests(unittest.TestCase):
    def test_removes_markdown_not_supported_by_frontend(self):
        answer = "**Build recomendada**\\\n\n## PROCESSADOR\\\nIntel Core i5"
        self.assertEqual(
            clean_model_answer(answer),
            "Build recomendada\nPROCESSADOR\nIntel Core i5",
        )

    def test_hides_internal_catalog_language(self):
        answer = "A RTX 5060 não está no catálogo. Preço no catálogo: Nao disponivel."
        cleaned = clean_model_answer(answer)
        self.assertNotIn("catálogo", cleaned.lower())
        self.assertIn("informacao indisponivel", cleaned.lower())


if __name__ == "__main__":
    unittest.main()
