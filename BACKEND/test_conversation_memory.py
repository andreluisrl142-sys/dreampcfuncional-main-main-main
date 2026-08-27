import unittest

from conversation_memory import (
    ConversationMemory,
    bundle_from_memory,
    classify_message_intent,
    is_new_build_request,
    is_catalog_expansion_request,
    summarize_memory,
)


class ConversationMemoryTests(unittest.TestCase):
    def test_keeps_compact_build_state(self):
        memory = ConversationMemory()
        bundle = {"_meta": {"budget_brl": 5000}}
        report = {"build_options": [{
            "parts": {"CPU": "Intel Core i5-14600K", "GPU": "Radeon RX 7700 XT"},
            "total_brl": 5319.23,
            "status": "acima do orcamento",
        }]}
        memory.save_build("session-1", bundle, report)
        context = summarize_memory(memory.get("session-1"))

        self.assertIn("Intel Core i5-14600K", context)
        self.assertIn("nao troque componentes silenciosamente", context)
        self.assertNotIn("historico", context.lower())

    def test_detects_explicit_new_build(self):
        self.assertTrue(is_new_build_request("Monte outra build para mim"))
        self.assertTrue(is_new_build_request("como eu monto um pc com video integrado"))
        self.assertTrue(is_new_build_request("omo eu monto um pc com video integrado"))
        self.assertFalse(is_new_build_request("E um i3, vale a pena?"))
        self.assertEqual(classify_message_intent("7 mil?"), "new_build")
        self.assertEqual(classify_message_intent("R$ 7000"), "new_build")
        self.assertEqual(classify_message_intent("meu objetivo e jogar em 1080p"), "context_update")
        self.assertTrue(is_catalog_expansion_request("quais outros processadores eu posso usar?"))

    def test_restores_previous_bundle_without_history(self):
        memory = ConversationMemory()
        bundle = {"GPU": [{"name": "GeForce RTX 5060"}], "_meta": {}}
        report = {"build_options": [{
            "parts": {"GPU": "GeForce RTX 5060"}, "total_brl": 1, "status": "ok",
        }]}
        state = memory.save_build("session-1", bundle, report)
        self.assertEqual(bundle_from_memory(state)["GPU"][0]["name"], "GeForce RTX 5060")

    def test_preserves_three_fallbacks_per_category(self):
        memory = ConversationMemory()
        bundle = {
            "GPU": [{"name": f"GPU {index}"} for index in range(5)],
            "_meta": {},
        }
        report = {"build_options": [{"parts": {"GPU": "GPU 0"}, "total_brl": 1, "status": "ok"}]}
        state = memory.save_build("session-1", bundle, report)
        restored = bundle_from_memory(state)
        self.assertEqual([item["name"] for item in restored["GPU"]], ["GPU 0", "GPU 1", "GPU 2"])

    def test_clear_forgets_session(self):
        memory = ConversationMemory()
        report = {"build_options": [{"parts": {}, "total_brl": 1, "status": "ok"}]}
        memory.save_build("session-1", {"_meta": {}}, report)
        self.assertTrue(memory.clear("session-1"))
        self.assertIsNone(memory.get("session-1"))


if __name__ == "__main__":
    unittest.main()
