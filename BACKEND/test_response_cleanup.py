import unittest

from app import (
    build_local_cpu_for_motherboard_answer,
    build_local_power_or_case_answer,
    build_local_vrm_answer,
    clean_model_answer,
)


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

    def test_removes_markdown_tables_from_plain_text_chat(self):
        answer = "Resumo:\n\n| Item | Consumo |\n| --- | --- |\n| RTX 4090 | 450 W |\n\nFonte recomendada: 850 W"
        cleaned = clean_model_answer(answer)
        self.assertNotIn("|", cleaned)
        self.assertIn("Resumo:", cleaned)
        self.assertIn("Fonte recomendada: 850 W", cleaned)

    def test_local_answer_handles_4090_with_600w_psu(self):
        answer = build_local_power_or_case_answer("uma fonte de 600w aguenta a 4090?")
        self.assertIn("600 W", answer)
        self.assertIn("RTX 4090", answer)
        self.assertIn("850 W", answer)
        self.assertNotIn("|", answer)

    def test_local_answer_explains_what_vrm_is(self):
        answer = build_local_vrm_answer("oque e vrm?")
        self.assertIn("Modulo Regulador de Tensao", answer)
        self.assertIn("12 V", answer)
        self.assertNotIn("COMPATIVEL", answer)
        self.assertNotIn("socket", answer.lower())

    def test_local_answer_recommends_cpu_for_h610_without_generation_conflict(self):
        answer = build_local_cpu_for_motherboard_answer(
            "qual e o processador mais adequado pra essa placa",
            "Ultima duvida tecnica do usuario: placa-mae H610 LGA1700",
        )
        self.assertIn("Core i5-12400F", answer)
        self.assertIn("Core i5-14400F", answer)
        self.assertIn("12a, 13a e 14a geracao", answer)
        self.assertIn("depende de BIOS", answer)
        self.assertNotRegex(answer, r"i5-14400F.{0,80}12a geracao")

    def test_local_answer_recommends_cpu_for_h810m_h(self):
        answer = build_local_cpu_for_motherboard_answer(
            "qual e o processador mais adequado pra essa placa",
            "Ultima duvida tecnica do usuario: Gigabyte H810M H LGA1851",
        )
        self.assertIn("Core Ultra 5", answer)
        self.assertIn("Core Ultra 7 265F", answer)
        self.assertIn("LGA1851", answer)
        self.assertNotIn("LGA1700", answer)

    def test_local_answer_handles_3080_i5_14400f_with_700w_psu(self):
        answer = build_local_power_or_case_answer(
            "Is a 700W power supply enough for an RTX 3080 and an i5-14400F",
            response_language="en",
        )
        self.assertIn("Yes", answer)
        self.assertIn("700 W", answer)
        self.assertIn("RTX 3080", answer)
        self.assertIn("Core i5-14400F", answer)
        self.assertIn("650 W", answer)
        self.assertNotIn("|", answer)

    def test_local_answer_uses_previous_4090_context_for_case_follow_up(self):
        answer = build_local_power_or_case_answer(
            "e vai caber em um gabinete mini tower?",
            "Ultima duvida tecnica do usuario: uma fonte de 600w aguenta a 4090?",
        )
        self.assertIn("RTX 4090", answer)
        self.assertIn("mini tower", answer)
        self.assertIn("modelo exato", answer)


if __name__ == "__main__":
    unittest.main()
