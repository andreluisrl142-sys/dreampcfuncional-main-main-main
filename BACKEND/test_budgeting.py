import unittest

from budgeting import allocation_ranges, detect_budget
from pricing import BRAZIL_RETAIL_FACTOR, USD_TO_BRL_RATE, usd_to_brl_retail
from simulations import build_simulation_report, validate_build_candidate


class BudgetingTests(unittest.TestCase):
    def test_detects_brazilian_budget_and_market(self):
        self.assertEqual(
            detect_budget("Monte um PC de R$ 6.000,00"),
            {"amount": 6000.0, "currency": "BRL", "market": "BR"},
        )

    def test_detects_us_budget_and_market(self):
        self.assertEqual(
            detect_budget("Build a $1,200 PC"),
            {"amount": 1200.0, "currency": "USD", "market": "US"},
        )

    def test_detects_misspelled_us_dollars(self):
        self.assertEqual(
            detect_budget("how to biuld a gaming pc whit 1500 us dolars?"),
            {"amount": 1500.0, "currency": "USD", "market": "US"},
        )

    def test_gpu_model_is_not_mistaken_for_budget(self):
        self.assertIsNone(detect_budget("Quero um PC com RTX 4070"))

    def test_us_build_conversion_to_brl_uses_retail_factor(self):
        budget = detect_budget("Converta uma build de $1,200 para BRL")
        self.assertEqual(budget["currency"], "BRL")
        self.assertEqual(budget["market"], "BR")
        self.assertEqual(budget["source_amount"], 1200)
        self.assertEqual(budget["amount"], float(usd_to_brl_retail(1200)))

    def test_brazil_fallback_uses_retail_factor(self):
        self.assertEqual(
            float(usd_to_brl_retail(100)),
            round(100 * float(USD_TO_BRL_RATE) * float(BRAZIL_RETAIL_FACTOR), 2),
        )

    def test_standard_and_performance_gpu_ranges(self):
        self.assertEqual(allocation_ranges("standard")["GPU"], (0.40, 0.45))
        self.assertEqual(allocation_ranges("performance")["GPU"], (0.45, 0.50))

    def test_rejects_gpu_above_hard_budget_limit(self):
        build = {
            "_raw_parts": {
                "CPU": {"name": "CPU", "price": 100},
                "GPU": {"name": "GPU", "price": 100},
                "Placa-Mae": {"name": "B650", "price": 100},
                "Fonte": {"name": "Fonte 750W", "price": 100},
            },
            "effective_prices": {
                "CPU": 1200,
                "GPU": 3600,
                "Placa-Mae": 600,
                "Fonte": 360,
            },
        }
        result = validate_build_candidate(build, {
            "budget_amount": 6000,
            "budget_currency": "BRL",
            "allocation_profile": "standard",
            "user_message": "monte um pc gamer",
            "required_price_categories": (),
        })
        self.assertFalse(result["eligible"])
        self.assertTrue(any("limite rigido de 55%" in error for error in result["errors"]))

    def test_us_build_keeps_prices_in_usd(self):
        bundle = {
            "CPU": [{"name": "CPU", "price": 240, "score": 100}],
            "GPU": [{"name": "GPU", "price": 520, "score": 200}],
            "RAM": [{"name": "RAM", "price": 80}],
            "Armazenamento": [{"name": "SSD", "price": 70}],
            "Placa-Mae": [{"name": "Motherboard", "price": 120}],
            "Cooler": [{"name": "Cooler", "price": 60}],
            "Fonte": [{"name": "PSU", "price": 80, "wattage": 750}],
            "_meta": {
                "budget": 1200,
                "budget_usd": 1200,
                "budget_currency": "USD",
                "market": "US",
                "allocation_profile": "standard",
            },
        }
        build = build_simulation_report("Build a $1,200 gaming PC", bundle)["build_options"][0]
        self.assertEqual(build["currency"], "USD")
        self.assertEqual(build["total"], 1170)
        self.assertIsNone(build["total_brl"])
        self.assertTrue(all("R$" not in price for price in build["prices"].values()))


if __name__ == "__main__":
    unittest.main()
