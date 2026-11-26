import unittest

from app import build_local_fallback_answer, gerar_resposta, should_use_local_build_answer
from connection import _has_price, _rank_candidates
from simulations import build_simulation_report


class BuildSelectionTests(unittest.TestCase):
    def _complete_bundle(self, cpus, gpus, ram=None, budget=None):
        return {
            "CPU": cpus,
            "GPU": gpus,
            "RAM": ram or [{"name": "RAM 32 GB", "price": 80, "capacity_gb": 32, "ram_type": "DDR4"}],
            "Armazenamento": [{"name": "SSD", "price": 60, "pcie_gen": 3}],
            "Placa-Mae": [{"name": "B550", "price": 100, "socket": "AM4", "ram_type": "DDR4"}],
            "Fonte": [{"name": "Fonte", "price": 70, "wattage": 750}],
            "_meta": {"budget_brl": budget},
        }

    def test_without_budget_replaces_unpriced_cpu_and_gpu_candidates(self):
        bundle = {
            "CPU": [
                {"name": "CPU sem preco", "price": None, "score": 999},
                {"name": "CPU com preco", "price": 180, "score": 100},
            ],
            "GPU": [
                {"name": "GPU sem preco", "price": None, "score": 999},
                {"name": "GPU com preco", "price": 300, "score": 100},
            ],
            "RAM": [{"name": "RAM", "price": 50}],
            "Armazenamento": [{"name": "SSD", "price": 60}],
            "Placa-Mae": [{"name": "Placa-mae", "price": 100}],
            "Fonte": [{"name": "Fonte", "price": 70}],
            "_meta": {},
        }

        report = build_simulation_report("monte um computador", bundle)
        build = report["build_options"][0]

        self.assertEqual(build["parts"]["CPU"], "CPU com preco")
        self.assertEqual(build["parts"]["GPU"], "GPU com preco")
        self.assertIsNotNone(build["total_usd"])

    def test_without_priced_alternative_preserves_existing_fallback(self):
        bundle = {
            "CPU": [{"name": "CPU sem preco", "price": None}],
            "GPU": [{"name": "GPU sem preco", "price": None}],
            "_meta": {},
        }

        report = build_simulation_report("monte um computador", bundle)
        build = report["build_options"][0]

        self.assertEqual(build["parts"]["CPU"], "CPU sem preco")
        self.assertIsNone(build["total_usd"])

    def test_budget_requires_gpu_between_40_and_50_percent(self):
        bundle = self._complete_bundle(
            [{"name": "Ryzen 7", "price": 220, "score": 200, "socket": "AM4"}],
            [
                {"name": "Radeon RX 6700 XT", "price": 425, "score": 500},
                {"name": "GPU proporcional", "price": 285, "score": 300},
            ],
            budget=6000,
        )
        build = build_simulation_report("monte um pc gamer", bundle)["build_options"][0]
        self.assertEqual(build["parts"]["GPU"], "GPU proporcional")
        self.assertEqual(build["budget_rules_status"], "applied")

    def test_without_budget_keeps_rule_status_internal(self):
        bundle = self._complete_bundle(
            [{"name": "Ryzen 7", "price": 220, "score": 200, "socket": "AM4"}],
            [{"name": "Radeon RX 6700 XT", "price": 425, "score": 300}],
        )
        report = build_simulation_report("monte um pc gamer", bundle)
        build = report["build_options"][0]
        answer = build_local_fallback_answer(report)
        self.assertEqual(build["budget_rules_status"], "not_applicable")
        self.assertNotIn("Nao recebi um orcamento", answer)
        self.assertIn("Simulacao DreamPC:", answer)

    def test_explicit_nvidia_request_never_selects_amd(self):
        bundle = self._complete_bundle(
            [{"name": "Ryzen 7", "price": 220, "score": 200, "socket": "AM4"}],
            [
                {"name": "Radeon RX 7800 XT", "price": 500, "score": 999},
                {"name": "GeForce RTX 4070", "price": 500, "score": 300},
            ],
        )
        build = build_simulation_report("monte um pc gamer NVIDIA", bundle)["build_options"][0]
        self.assertIn("RTX", build["parts"]["GPU"])

    def test_gaming_build_never_selects_more_than_32_gb(self):
        bundle = self._complete_bundle(
            [{"name": "Ryzen 7", "price": 220, "score": 200, "socket": "AM4"}],
            [{"name": "GPU", "price": 500, "score": 300}],
            ram=[
                {"name": "RAM 64 GB", "price": 120, "capacity_gb": 64, "ram_type": "DDR4", "score": 999},
                {"name": "RAM 32 GB", "price": 80, "capacity_gb": 32, "ram_type": "DDR4", "score": 100},
            ],
        )
        build = build_simulation_report("monte um pc gamer", bundle)["build_options"][0]
        self.assertEqual(build["parts"]["RAM"], "RAM 32 GB")

    def test_zero_price_is_unavailable_and_filtered_before_ranking(self):
        items = [
            {"name": "Item gratis invalido", "price": 0, "score": 999},
            {"name": "Item precificado", "price": 100, "score": 1},
        ]
        ranked = _rank_candidates(items, "GPU", "balanced", "gpu")
        self.assertFalse(_has_price(items[0]))
        self.assertEqual([item["name"] for item in ranked], ["Item precificado"])

    def test_only_unpriced_option_is_warning_not_unformatted_refusal(self):
        bundle = self._complete_bundle(
            [{"name": "Ryzen unico", "price": None, "score": 200, "socket": "AM4"}],
            [{"name": "GPU", "price": 500, "score": 300}],
        )
        report = build_simulation_report("monte um pc gamer", bundle)
        build = report["build_options"][0]
        answer = build_local_fallback_answer(report)
        self.assertTrue(any("CPU sem preco valido" in warning for warning in build["warnings"]))
        self.assertNotIn("Nao consigo calcular uma build confiavel", answer)
        self.assertNotIn("Avisos:", answer)

    def test_fallback_shows_simulations_one_per_line_without_budget_percentages(self):
        bundle = self._complete_bundle(
            [{"name": "Ryzen 7", "price": 220, "score": 200, "socket": "AM4"}],
            [{"name": "GPU", "price": 300, "score": 300}],
        )
        report = build_simulation_report("monte um pc gamer", bundle)
        report["build_options"][0].setdefault("warnings", []).append(
            "A faixa de processador ficou em 25% do orcamento."
        )
        answer = build_local_fallback_answer(report)

        self.assertIn("Simulacao DreamPC:\n- CPU/placa-mae:", answer)
        self.assertIn("\n- RAM:", answer)
        self.assertIn("\n- SSD:", answer)
        self.assertIn("\n- Fonte/consumo:", answer)
        self.assertIn("\n- Gargalo:", answer)
        self.assertNotIn("A faixa de", answer)
        self.assertNotIn("Distribuicao do orcamento", answer)

    def test_follow_up_mode_does_not_calculate_an_unrelated_build(self):
        bundle = self._complete_bundle(
            [{"name": "CPU", "price": 220, "score": 200}],
            [{"name": "GPU", "price": 500, "score": 300}],
        )
        report = build_simulation_report("eu acho que o final X nao tem", bundle, include_build=False)
        self.assertEqual(report["build_options"], [])
        self.assertEqual(report["simulations"], {})
        self.assertEqual(report["context"], "")

    def test_technical_question_cannot_trigger_strict_build_fallback(self):
        bundle = self._complete_bundle(
            [{"name": "Intel Core i5-14400F", "price": 223, "socket": "LGA1700"}],
            [],
        )
        report = build_simulation_report(
            "H610 com i5-14400F vai aquecer o VRM?",
            bundle,
            include_build=False,
        )

        self.assertEqual(report["build_options"], [])
        self.assertFalse(should_use_local_build_answer("technical_question", report))

    def test_integrated_graphics_build_has_no_discrete_gpu(self):
        bundle = self._complete_bundle(
            [{"name": "Core Ultra 7 265K", "price": 270, "score": 459, "graphics": "Intel Xe"}],
            [],
            budget=6000,
        )
        bundle["_meta"]["integrated_graphics_only"] = True
        report = build_simulation_report("monte um pc com graficos integrados sem gpu dedicada", bundle)
        build = report["build_options"][0]
        answer = build_local_fallback_answer(report)
        self.assertEqual(build["parts"]["GPU"], "Nao disponivel")
        self.assertEqual(build["integrated_graphics"], "Intel Xe")
        self.assertEqual(build["budget_rules_reason"], "integrated_graphics")
        self.assertIn("Video integrado do processador", answer)
        self.assertNotIn("US$ 0.00", answer)

    def test_chat_new_build_request_stays_as_technical_consultant(self):
        resposta, _model, _results, _bundle, report, *_rest = gerar_resposta(
            "monte um pc gamer de 6000 reais",
            response_mode="new_build",
        )

        self.assertIn("consultor tecnico", resposta.lower())
        self.assertIn("configurador principal", resposta.lower())
        self.assertEqual(report["build_options"], [])
        self.assertNotIn("PROCESSADOR", resposta)


if __name__ == "__main__":
    unittest.main()
