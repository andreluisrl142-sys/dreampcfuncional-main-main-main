import unittest
from pathlib import Path

from frontend_prices import apply_frontend_price, load_frontend_prices


INDEX_PATH = Path(__file__).resolve().parent.parent / "FRONT_END" / "index.html"


class FrontendPriceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prices = load_frontend_prices(INDEX_PATH)
        cls.index_html = INDEX_PATH.read_text(encoding="utf-8")

    def test_distinguishes_rtx_5060_from_5060_ti(self):
        normal = apply_frontend_price(
            "gpus", {"name": "RTX 5060 board", "chipset": "GeForce RTX 5060", "memory": 8}, self.prices
        )
        ti = apply_frontend_price(
            "gpus", {"name": "RTX 5060 Ti board", "chipset": "GeForce RTX 5060 Ti", "memory": 8}, self.prices
        )
        self.assertEqual(normal["price"], 469)
        self.assertEqual(ti["price"], 540)

    def test_applies_cpu_price_by_exact_model(self):
        cpu = apply_frontend_price("cpus", {"name": "Intel Core i5-14600K", "price": 1}, self.prices)
        self.assertEqual(cpu["price"], 244)

    def test_applies_chipset_price_to_motherboard_variant(self):
        board = apply_frontend_price(
            "motherboards", {"name": "Asus B760M-AYW WIFI D4 II", "price": 1}, self.prices
        )
        self.assertEqual(board["price"], 100)

    def test_summary_placeholders_do_not_show_mojibake(self):
        self.assertNotIn("\u00e2\u20ac\u201d", self.index_html)
        for field_id in ("compatibility-msg", "recommended-psu", "gpu-case-msg", "fps-est"):
            with self.subTest(field_id=field_id):
                self.assertIn(f'id="{field_id}">&mdash;</strong>', self.index_html)


if __name__ == "__main__":
    unittest.main()
