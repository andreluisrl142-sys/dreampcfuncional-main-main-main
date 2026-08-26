import unittest

from simulations import simulate_bottleneck


class BottleneckTests(unittest.TestCase):
    def test_does_not_invent_fixed_percentage(self):
        result = simulate_bottleneck(
            {"name": "Intel Core i5-14600K", "score": 459},
            {"name": "GeForce RTX 5060", "score": 195},
            "1080p",
        )
        self.assertEqual(result["primary"], "GPU")
        self.assertIsNone(result["percent"])
        self.assertIn("CPU tem margem", result["message"])


if __name__ == "__main__":
    unittest.main()
