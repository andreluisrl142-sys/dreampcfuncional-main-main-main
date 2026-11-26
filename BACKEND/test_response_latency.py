import time
import unittest
from unittest.mock import patch

from app import gerar_resposta, request_model_completion_with_deadline
from conversation_memory import classify_message_intent


class ResponseLatencyTests(unittest.TestCase):
    @staticmethod
    def _technical_bundle():
        return {
            "CPU": [
                {
                    "name": "Intel Core i5-14400F",
                    "socket": "LGA1700",
                    "price": 223,
                },
            ],
            "Placa-Mae": [
                {
                    "name": "MSI PRO H610M-G DDR4",
                    "socket": "LGA1700",
                    "price": 139,
                },
            ],
            "GPU": [],
            "RAM": [],
            "Armazenamento": [],
            "Cooler": [],
            "Fonte": [],
            "_meta": {"market": "BR", "budget_currency": "BRL"},
        }

    def test_h610_temperature_question_returns_locally(self):
        bundle = self._technical_bundle()
        with (
            patch("app.search_catalog", return_value=[]),
            patch("app.knowledge_base.search", return_value=[]),
            patch("app.fetch_intel_specifications") as intel_fetch,
            patch("app.fetch_amd_specifications") as amd_fetch,
            patch("app.request_model_completion") as model_request,
        ):
            started_at = time.monotonic()
            result = gerar_resposta(
                "H610 com Intel i5-14400F vai aquecer a placa mae?",
                catalog_bundle_override=bundle,
                response_mode="technical_question",
            )
            elapsed = time.monotonic() - started_at

        answer = result[0]
        self.assertIn("VRM", answer)
        self.assertIn("BIOS", answer)
        self.assertNotIn("PLACA DE VIDEO", answer)
        self.assertLess(elapsed, 1.0)
        intel_fetch.assert_not_called()
        amd_fetch.assert_not_called()
        model_request.assert_not_called()

    def test_real_catalog_selects_the_parts_named_in_the_h610_question(self):
        query = (
            "quero montar um pc com essas pecas h610 e intel i5-14400f "
            "o processador nao vai ter aquecimento na placa mae?"
        )
        with (
            patch("app.fetch_intel_specifications") as intel_fetch,
            patch("app.fetch_amd_specifications") as amd_fetch,
            patch("app.request_model_completion") as model_request,
        ):
            started_at = time.monotonic()
            result = gerar_resposta(query, response_mode="technical_question")
            elapsed = time.monotonic() - started_at

        answer = result[0].lower()
        self.assertIn("i5-14400f", answer)
        self.assertIn("h610", answer)
        self.assertIn("vrm", answer)
        self.assertLess(elapsed, 2.0)
        intel_fetch.assert_not_called()
        amd_fetch.assert_not_called()
        model_request.assert_not_called()

    def test_model_wrapper_enforces_wall_clock_deadline(self):
        def slow_request(*_args, **_kwargs):
            time.sleep(0.3)
            return {"choices": []}

        started_at = time.monotonic()
        with patch("app.request_model_completion", side_effect=slow_request):
            with self.assertRaises(TimeoutError):
                request_model_completion_with_deadline({}, {}, timeout_seconds=0.03)
        elapsed = time.monotonic() - started_at

        self.assertLess(elapsed, 0.2)

    def test_h610_vrm_limit_question_never_waits_for_external_model(self):
        query = "qual o VRM maximo suportado pela h610"
        with (
            patch("app.fetch_intel_specifications") as intel_fetch,
            patch("app.fetch_amd_specifications") as amd_fetch,
            patch("app.request_model_completion") as model_request,
        ):
            started_at = time.monotonic()
            result = gerar_resposta(query, response_mode=classify_message_intent(query))
            elapsed = time.monotonic() - started_at

        answer = result[0]
        self.assertIn("Nao existe", answer)
        self.assertIn("modelo exato", answer)
        self.assertIn("nao sao um limite eletrico universal", answer)
        self.assertNotIn("Tente enviar", answer)
        self.assertLess(elapsed, 2.0)
        intel_fetch.assert_not_called()
        amd_fetch.assert_not_called()
        model_request.assert_not_called()

    def test_h610_cooling_question_never_waits_for_external_model(self):
        query = (
            "uma placa mae h610 teria problemas com um processador intel i5-14400f "
            "no quesito resfriamento?"
        )
        with (
            patch("app.fetch_intel_specifications") as intel_fetch,
            patch("app.fetch_amd_specifications") as amd_fetch,
            patch("app.request_model_completion") as model_request,
        ):
            started_at = time.monotonic()
            result = gerar_resposta(query, response_mode=classify_message_intent(query))
            elapsed = time.monotonic() - started_at

        answer = result[0].lower()
        self.assertIn("i5-14400f", answer)
        self.assertIn("h610", answer)
        self.assertIn("vrm", answer)
        self.assertNotIn("tente enviar", answer)
        self.assertLess(elapsed, 2.0)
        intel_fetch.assert_not_called()
        amd_fetch.assert_not_called()
        model_request.assert_not_called()

    def test_pcie_storage_question_returns_locally(self):
        query = "eu posso colocar uma ssd pcie 3 em uma placa 5.0?"
        with (
            patch("app.fetch_intel_specifications") as intel_fetch,
            patch("app.fetch_amd_specifications") as amd_fetch,
            patch("app.request_model_completion") as model_request,
        ):
            started_at = time.monotonic()
            result = gerar_resposta(query, response_mode=classify_message_intent(query))
            elapsed = time.monotonic() - started_at

        answer = result[0].lower()
        self.assertIn("sim", answer)
        self.assertIn("pcie 3.0", answer)
        self.assertIn("pcie 5.0", answer)
        self.assertIn("velocidade", answer)
        self.assertNotIn("tente enviar", answer)
        self.assertLess(elapsed, 2.0)
        intel_fetch.assert_not_called()
        amd_fetch.assert_not_called()
        model_request.assert_not_called()


if __name__ == "__main__":
    unittest.main()
