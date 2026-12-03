"""Testes das correcoes de seguranca apontadas no Teste Cruzado (S01, S02, S07, P06)."""

import os
import unittest
from unittest.mock import patch

from app import MAX_MESSAGE_CHARS, app


class CatalogRebuildProtectionTests(unittest.TestCase):
    """S01: /catalog/rebuild nao pode ser chamada sem autorizacao."""

    def setUp(self):
        self.client = app.test_client()

    def test_rebuild_is_disabled_without_admin_token_configured(self):
        with patch.dict(os.environ, {"ADMIN_TOKEN": ""}), \
                patch("app.rebuild_local_catalog") as rebuild:
            response = self.client.post("/catalog/rebuild", json={})
        self.assertEqual(response.status_code, 403)
        rebuild.assert_not_called()

    def test_rebuild_rejects_missing_or_wrong_token(self):
        with patch.dict(os.environ, {"ADMIN_TOKEN": "segredo-de-teste"}), \
                patch("app.rebuild_local_catalog") as rebuild:
            no_token = self.client.post("/catalog/rebuild", json={})
            wrong_token = self.client.post(
                "/catalog/rebuild", json={}, headers={"Authorization": "Bearer errado"}
            )
        self.assertEqual(no_token.status_code, 401)
        self.assertEqual(wrong_token.status_code, 401)
        rebuild.assert_not_called()

    def test_rebuild_works_with_the_right_token(self):
        with patch.dict(os.environ, {"ADMIN_TOKEN": "segredo-de-teste"}), \
                patch("app.rebuild_local_catalog") as rebuild:
            response = self.client.post(
                "/catalog/rebuild", json={}, headers={"Authorization": "Bearer segredo-de-teste"}
            )
        self.assertEqual(response.status_code, 200)
        rebuild.assert_called_once()


class JsonValidationTests(unittest.TestCase):
    """P06 / S02: JSON fora do padrao deve dar 400, nunca 500."""

    def setUp(self):
        self.client = app.test_client()

    def test_simulate_rejects_non_string_message(self):
        response = self.client.post("/simulate/analyze", json={"message": 123})
        self.assertEqual(response.status_code, 400)

    def test_simulate_rejects_json_list(self):
        response = self.client.post("/simulate/analyze", json=["teste"])
        self.assertEqual(response.status_code, 400)

    def test_simulate_rejects_too_long_message(self):
        response = self.client.post("/simulate/analyze", json={"message": "x" * (MAX_MESSAGE_CHARS + 1)})
        self.assertEqual(response.status_code, 400)

    def test_chat_reset_rejects_json_list(self):
        response = self.client.post("/chat/reset", json=["teste"])
        self.assertEqual(response.status_code, 400)

    def test_chat_rejects_invalid_payloads(self):
        settings = {"provider": "openrouter", "api_key": "sk-or-teste", "model": "m"}
        with patch("app.get_model_settings", return_value=settings):
            for payload in ({"mensagem": 123}, ["teste"], {"mensagem": "x" * (MAX_MESSAGE_CHARS + 1)}):
                with self.subTest(payload=str(payload)[:30]):
                    response = self.client.post("/chat", json=payload)
                    self.assertEqual(response.status_code, 400)

    def test_oversized_body_is_rejected(self):
        response = self.client.post(
            "/simulate/analyze",
            data="x" * (65 * 1024),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 413)


class ProductionSettingsTests(unittest.TestCase):
    """S07: CORS restrito e cabecalhos de seguranca."""

    def setUp(self):
        self.client = app.test_client()

    def test_cors_is_not_granted_to_other_sites(self):
        response = self.client.get("/health", headers={"Origin": "http://origem-teste.invalid"})
        self.assertIsNone(response.headers.get("Access-Control-Allow-Origin"))

    def test_cors_is_granted_to_local_pages_on_any_port(self):
        for origin in ("http://127.0.0.1:5500", "http://localhost:8000"):
            with self.subTest(origin=origin):
                response = self.client.get("/health", headers={"Origin": origin})
                self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), origin)

    def test_cors_is_not_granted_to_lookalike_domains(self):
        for origin in ("http://127.0.0.1.evil.example", "http://localhost.evil.example:5000"):
            with self.subTest(origin=origin):
                response = self.client.get("/health", headers={"Origin": origin})
                self.assertIsNone(response.headers.get("Access-Control-Allow-Origin"))

    def test_cors_is_granted_to_official_domain(self):
        response = self.client.get("/health", headers={"Origin": "https://www.mydreampc.com.br"})
        self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), "https://www.mydreampc.com.br")

    def test_security_headers_are_present(self):
        response = self.client.get("/")
        self.assertEqual(response.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertIn("frame-ancestors 'none'", response.headers.get("Content-Security-Policy", ""))

    def test_debug_is_off_by_default(self):
        self.assertFalse(app.debug)


if __name__ == "__main__":
    unittest.main()
