import re
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "FRONT_END"
INDEX_PATH = FRONTEND / "index.html"
AMAZON_PAGE_NAMES = (
    "nvidia.html",
    "rxamd.html",
    "processadorINTEL.html",
    "processadorAMD.html",
    "placamaeINTEL.html",
    "placamaeAMD.html",
    "SSD.html",
    "fonte.html",
    "cooler.html",
    "gabinete.html",
    "memoria-ram.html",
)


class _IndexAmazonPriceParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.prices = {}
        self.conflicts = []

    def handle_starttag(self, tag, attrs):
        if tag != "option":
            return

        attributes = dict(attrs)
        raw_price = attributes.get("data-price")
        raw_names = attributes.get("data-amazon-names")
        if not raw_price or not raw_names:
            return

        price = float(raw_price)
        for name in raw_names.split("|"):
            name = name.strip()
            if not name:
                continue
            if name in self.prices and self.prices[name] != price:
                self.conflicts.append((name, self.prices[name], price))
            self.prices[name] = price


def _load_index_prices():
    parser = _IndexAmazonPriceParser()
    parser.feed(INDEX_PATH.read_text(encoding="utf-8"))
    return parser


def _product_names(page_path):
    html = page_path.read_text(encoding="utf-8")
    return {
        re.sub(r"\s+", " ", name).strip()
        for name in re.findall(
            r'<h2\s+class="product-name"[^>]*>(.*?)</h2>',
            html,
            flags=re.IGNORECASE | re.DOTALL,
        )
    }


EXPECTED_PRODUCTS_WITHOUT_INDEX_PRICE = {
    "AMD RX 6500 4 GB",
    "1000W PSU",
    "600W PSU",
    "Corsair 1200W PSU",
    "Corsair 550W PSU",
    "Cooler Master 650W PSU",
    "MSI 500W PSU",
    "MSI 750W PSU",
    "MSI 850W PSU",
    "Intel Core i5-12400",
    "Intel Core i7-10700KF",
    "Intel Core i7-12700",
    "Intel Core i9-12900",
    "Intel Core i9-13900F",
    "Ryzen 7 7500G",
    "Ryzen 7 7500X",
    "Ryzen 9 9900X3D",
    "SSD 1 TB PCIe 3.0",
    "SSD 1 TB PCIe 5.0",
    "SSD 4 TB PCIe 4.0",
    "SSD 8 TB PCIe 4.0",
    "Water cooler 280mm",
    "1x32 GB DDR5",
    "8 GB DDR5",
    "16 GB DDR5 5200",
    "64 GB DDR4 3200",
    "128 GB DDR5 5600",
}


class AmazonPriceSyncTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parser = _load_index_prices()
        cls.products = set()
        for page_name in AMAZON_PAGE_NAMES:
            cls.products.update(_product_names(FRONTEND / page_name))

    def test_all_product_pages_load_shared_price_script(self):
        for page_name in AMAZON_PAGE_NAMES:
            with self.subTest(page=page_name):
                html = (FRONTEND / page_name).read_text(encoding="utf-8")
                self.assertIn('<script src="amazon-prices.js"></script>', html)

    def test_index_price_keys_do_not_conflict(self):
        self.assertEqual(self.parser.conflicts, [])

    def test_known_prices_come_from_index(self):
        self.assertEqual(self.parser.prices["Z690"], 218)
        self.assertEqual(self.parser.prices["H610"], 129)
        self.assertEqual(self.parser.prices["SSD 2 TB PCIe 5.0"], 332)
        self.assertEqual(self.parser.prices["Water cooler 360mm"], 90)
        self.assertEqual(self.parser.prices["Mid-tower aquarium"], 100)

    def test_only_products_without_exact_index_equivalent_are_unmapped(self):
        missing = self.products - set(self.parser.prices)
        self.assertEqual(missing, EXPECTED_PRODUCTS_WITHOUT_INDEX_PRICE)

    def test_price_mapping_covers_all_matching_product_cards(self):
        mapped = self.products & set(self.parser.prices)
        self.assertEqual(len(self.products), 122)
        self.assertEqual(len(mapped), 95)
        self.assertEqual(set(self.parser.prices) - self.products, set())

    def test_shared_script_has_no_hardcoded_price_table(self):
        script = (FRONTEND / "amazon-prices.js").read_text(encoding="utf-8")
        self.assertIn('fetch(AMAZON_INDEX_PRICE_SOURCE', script)
        self.assertIn('option[data-price][data-amazon-names]', script)
        self.assertNotIn("AMAZON_USD_PRICES", script)


if __name__ == "__main__":
    unittest.main()
