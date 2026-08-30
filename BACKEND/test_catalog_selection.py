import unittest

from amazon_ram_products import find_amazon_offer
from app import build_local_fallback_answer
from connection import _extract_budget_brl, _wants_amd_gpu, get_catalog_bundle, summarize_bundle
from simulations import build_simulation_report, simulate_cpu_motherboard_compatibility


class CatalogSelectionTests(unittest.TestCase):
    def test_bare_5060_selects_requested_gpu(self):
        bundle = get_catalog_bundle(
            "quero montar um pc com uma 5060 quais pecas voce me recomendaria?"
        )
        selected_gpu = bundle["GPU"][0]

        self.assertIn("RTX 5060", selected_gpu["name"])
        self.assertNotIn("5060 Ti", selected_gpu["name"])
        self.assertIsNotNone(selected_gpu["price"])
        self.assertIsNone(_extract_budget_brl("quero montar um pc com uma 5060"))

    def test_gtx_request_never_returns_radeon(self):
        query = "como eu monto um pc de 6 mil reais com GTX moderna?"
        bundle = get_catalog_bundle(query)
        build = build_simulation_report(query, bundle)["build_options"][0]
        self.assertIn("GTX", build["parts"]["GPU"].upper())
        self.assertNotIn("RADEON", build["parts"]["GPU"].upper())

    def test_midrange_budget_never_selects_ryzen_9_or_core_i9(self):
        query = "como eu monto um pc gamer de 6 mil reais com RTX moderna?"
        bundle = get_catalog_bundle(query)
        build = build_simulation_report(query, bundle)["build_options"][0]
        cpu = build["parts"]["CPU"].lower()
        self.assertNotIn("ryzen 9", cpu)
        self.assertNotRegex(cpu, r"\bi9[- ]")
        self.assertRegex(cpu, r"ryzen 5 (?:5600|7600)|i5[- ]?(?:12400|13400|14400)")

    def test_six_thousand_brl_build_respects_hard_allocation_limits(self):
        query = "Monte um PC gamer de R$ 6.000"
        bundle = get_catalog_bundle(query)
        build = build_simulation_report(query, bundle)["build_options"][0]
        allocation = build["budget_allocation"]

        self.assertEqual(build["currency"], "BRL")
        self.assertEqual(build["market"], "BR")
        self.assertEqual(build["rule_errors"], [])
        self.assertLessEqual(allocation["GPU"]["ratio"], 0.55)
        self.assertGreaterEqual(allocation["Placa-Mae"]["ratio"], 0.08)

    def test_seven_thousand_brl_build_tries_another_compatible_motherboard(self):
        query = "como montar um pc de 7 mil reais?"
        bundle = get_catalog_bundle(query)
        report = build_simulation_report(query, bundle)
        build = report["build_options"][0]
        allocation = build["budget_allocation"]
        answer = build_local_fallback_answer(report)

        self.assertGreaterEqual(len(bundle["Placa-Mae"]), 2)
        self.assertEqual(build["rule_errors"], [])
        self.assertGreaterEqual(allocation["Placa-Mae"]["ratio"], 0.08)
        self.assertEqual(
            build["part_details"]["CPU"]["socket"],
            build["part_details"]["Placa-Mae"]["socket"],
        )
        self.assertEqual(build["simulations"]["ram"]["status"], "compativel")
        self.assertIn("B550", build["parts"]["Placa-Mae"].upper())
        self.assertNotIn("B450", build["parts"]["Placa-Mae"].upper())
        self.assertEqual(build["parts"]["RAM"], "16 GB RAM 3200")
        self.assertEqual(build["part_details"]["RAM"]["ram_speed_mhz"], 3200)
        self.assertIn("B550", build["simulations"]["cpu_motherboard"]["message"])
        psu_offer = build["amazon_offers"]["Fonte"]
        formatted_price = f"{psu_offer['price_brl']:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
        self.assertIn(f"Preco real Amazon: R$ {formatted_price}", answer)
        self.assertIn(f"Link de compra: {psu_offer['url']}", answer)
        self.assertIn("potencia e preco sozinhos nao bastam", answer)
        self.assertIn("Frequencia da RAM: 3200MHz", answer)

    def test_ram_offer_requires_exact_frequency(self):
        wrong_speed = find_amazon_offer(
            "Timetec PINNACLE Konduit 16 GB DDR4 3600MHz",
            "RAM",
        )
        correct_speed = find_amazon_offer("16 GB RAM DDR4 3200MHz", "RAM")

        self.assertIsNone(wrong_speed)
        self.assertIsNotNone(correct_speed)
        self.assertEqual(correct_speed["name"], "16 GB RAM 3200")

    def test_ryzen_5000_with_b450_requires_bios_warning(self):
        result = simulate_cpu_motherboard_compatibility(
            {"name": "AMD Ryzen 7 5700", "socket": "AM4"},
            {"name": "MSI B450M-A PRO MAX II", "socket": "AM4"},
        )

        self.assertEqual(result["status"], "compativel com limitacao")
        self.assertIn("B450 foram lancadas antes dos Ryzen 5000", result["message"])
        self.assertIn("versao minima de BIOS", result["message"])
        self.assertIn("antes de instalar o processador", result["message"])

    def test_h610_with_i5_14400f_requires_vrm_and_bios_validation(self):
        result = simulate_cpu_motherboard_compatibility(
            {"name": "Intel Core i5-14400F", "socket": "LGA1700"},
            {"name": "MSI PRO H610M-G DDR4", "socket": "LGA1700"},
        )

        self.assertEqual(result["status"], "verificar manualmente")
        self.assertIn("nao confirma a adequacao termica do VRM", result["message"])
        self.assertIn("suporte de BIOS", result["message"])
        self.assertIn("testes de temperatura sob carga", result["message"])
        self.assertIn("nao deve ser aprovada apenas pelo socket", result["message"])

    def test_english_usd_request_generates_structured_build_in_english(self):
        query = "how to biuld a gaming pc whit 1500 us dolars?"
        bundle = get_catalog_bundle(query)
        report = build_simulation_report(query, bundle)
        build = report["build_options"][0]
        answer = build_local_fallback_answer(report)

        self.assertEqual(bundle["_meta"]["budget_usd"], 1500)
        self.assertEqual(build["currency"], "USD")
        self.assertEqual(build["market"], "US")
        self.assertEqual(build["rule_errors"], [])
        self.assertLessEqual(build["total"], 1500)
        self.assertIn("For this budget, I would build this gaming PC:", answer)
        self.assertIn("PROCESSOR:", answer)
        self.assertIn("GRAPHICS CARD:", answer)
        self.assertIn("DreamPC simulation:", answer)
        self.assertNotIn("Para esse orcamento", answer)

    def test_request_for_cpu_with_video_selects_integrated_graphics(self):
        bundle = get_catalog_bundle(
            "como eu monto um pc gamer com um processador que tenha placa de video"
        )
        self.assertTrue(bundle["CPU"][0].get("graphics"))
        self.assertIn(bundle["CPU"][0]["graphics"], {"Intel Xe", "Radeon 780M", "Radeon 760M"})
        self.assertEqual(bundle["GPU"], [])
        self.assertTrue(bundle["_meta"]["integrated_graphics_only"])
        self.assertIn("video integrado", summarize_bundle(bundle))

    def test_cpu_brand_is_distinct_from_gpu_brand(self):
        amd = get_catalog_bundle("monte pc com processador AMD")
        intel = get_catalog_bundle("monte pc com processador Intel")
        self.assertIn("Ryzen", amd["CPU"][0]["name"])
        self.assertFalse(_wants_amd_gpu("monte pc com processador amd"))
        self.assertIn("Intel", intel["CPU"][0]["name"])

    def test_cpu_model_suffix_is_preserved_when_available(self):
        bundle = get_catalog_bundle("monte pc com Ryzen 5 5600G")
        self.assertIn("5600G", bundle["CPU"][0]["name"].upper())

    def test_lists_multiple_intel_integrated_graphics_options(self):
        bundle = get_catalog_bundle(
            "quais outros processadores com grafico integrado da Intel eu posso usar?"
        )
        self.assertGreaterEqual(len(bundle["CPU"]), 3)
        self.assertTrue(all("Intel" in item["name"] for item in bundle["CPU"]))
        self.assertTrue(all(item.get("graphics") for item in bundle["CPU"]))

    def test_amd_integrated_graphics_request_stays_on_amd_cpu(self):
        bundle = get_catalog_bundle("monte pc AMD com graficos integrados sem gpu dedicada")
        self.assertTrue(all("AMD" in item["name"] for item in bundle["CPU"]))
        self.assertTrue(all(item.get("graphics") for item in bundle["CPU"]))
        self.assertEqual(bundle["GPU"], [])

    def test_amd_processor_that_has_gpu_means_integrated_graphics(self):
        bundle = get_catalog_bundle("como montar um pc gamer com processador amd que tenha GPU?")
        self.assertTrue(all("AMD" in item["name"] for item in bundle["CPU"]))
        self.assertTrue(all(item.get("graphics") for item in bundle["CPU"]))
        self.assertNotIn("5950X", bundle["CPU"][0]["name"])
        self.assertEqual(bundle["GPU"], [])
        build = build_simulation_report(
            "como montar um pc gamer com processador amd que tenha GPU?", bundle
        )["build_options"][0]
        self.assertNotEqual(build["status"], "recusada pelas regras de montagem")
        self.assertIn(build["integrated_graphics"], {"Radeon 780M", "Radeon 760M"})


if __name__ == "__main__":
    unittest.main()
