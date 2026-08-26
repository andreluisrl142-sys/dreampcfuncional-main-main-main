import unittest

from connection import get_catalog_bundle
from power import estimate_build_power, recommended_psu_watts
from simulations import build_simulation_report


class PowerCalculationTests(unittest.TestCase):
    def test_matches_main_page_psu_steps(self):
        self.assertEqual(recommended_psu_watts(299), 450)
        self.assertEqual(recommended_psu_watts(344), 550)
        self.assertEqual(recommended_psu_watts(500), 650)
        self.assertEqual(recommended_psu_watts(700), 1000)

    def test_5060_build_does_not_select_450w(self):
        query = "quero montar um pc com uma 5060 quais pecas voce me recomendaria?"
        bundle = get_catalog_bundle(query)
        self.assertGreaterEqual(bundle["Fonte"][0]["wattage"], 550)
        report = build_simulation_report(query, bundle)
        psu_result = report["simulations"]["psu"]
        self.assertGreaterEqual(psu_result["recommended_watts"], 550)
        self.assertEqual(psu_result["status"], "compativel")


if __name__ == "__main__":
    unittest.main()
