import unittest

from app import build_local_fallback_answer
from simulations import _gaming_build_rule_errors


class GamingBuildRuleTests(unittest.TestCase):
    def _build(self, cpu_price=1100, gpu_price=2200, ram_capacity=32, gpu_name="GeForce RTX 4070"):
        return {
            "_raw_parts": {
                "CPU": {"name": "Intel Core i5-14600K", "price": cpu_price},
                "GPU": {"name": gpu_name, "chipset": gpu_name, "price": gpu_price},
                "RAM": {"name": "Kit DDR5", "capacity_gb": ram_capacity, "price": 90},
            },
            "effective_prices": {
                "CPU": cpu_price,
                "GPU": gpu_price,
                "RAM": 350,
            },
            "_quality_score": 1,
        }

    def test_accepts_expected_gaming_budget_distribution(self):
        errors = _gaming_build_rule_errors(self._build(), 5000, "monte um pc gamer")
        self.assertEqual(errors, [])

    def test_rejects_more_than_32_gb_for_standard_gaming_build(self):
        errors = _gaming_build_rule_errors(
            self._build(ram_capacity=64), 5000, "monte um pc gamer"
        )
        self.assertTrue(any("32 GB" in error for error in errors))

    def test_recent_cpu_does_not_reject_modern_amd_gpu(self):
        errors = _gaming_build_rule_errors(
            self._build(gpu_name="Radeon RX 7800 XT"), 5000, "monte um pc gamer"
        )
        self.assertFalse(any("RTX serie 40" in error for error in errors))

    def test_fallback_refuses_build_with_rule_errors(self):
        answer = build_local_fallback_answer({
            "build_options": [{
                "parts": {},
                "prices": {},
                "simulations": {},
                "rule_errors": ["A memoria RAM excede o limite de 32 GB para um PC gamer padrao."],
            }]
        })
        self.assertIn("Nao gerei a build", answer)
        self.assertIn("32 GB", answer)

    def test_extreme_cpu_underallocation_is_hard_error(self):
        build = self._build(cpu_price=500, gpu_price=2200)
        errors = _gaming_build_rule_errors(build, 5000, "monte um pc gamer")
        self.assertTrue(any("processador" in error.lower() and "desequilibrada" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
