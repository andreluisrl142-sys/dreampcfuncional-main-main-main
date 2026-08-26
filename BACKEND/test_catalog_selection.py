import unittest

from connection import _extract_budget_brl, _wants_amd_gpu, get_catalog_bundle, summarize_bundle
from simulations import build_simulation_report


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
