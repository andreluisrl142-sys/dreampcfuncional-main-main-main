import re
import unittest
from pathlib import Path

from amazon_ram_products import AMAZON_PSU_PRODUCTS, find_amazon_offer
from connection import get_catalog_bundle, search_catalog, summarize_bundle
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

    def test_brl_build_uses_only_fixed_psus_with_exact_price_and_link(self):
        bundle = get_catalog_bundle("como montar um pc gamer de 7 mil reais?")
        approved = {product["name"]: product for product in AMAZON_PSU_PRODUCTS}
        required_watts = bundle["_meta"]["recommended_psu_watts"]

        self.assertTrue(bundle["Fonte"])
        for psu in bundle["Fonte"]:
            self.assertIn(psu["name"], approved)
            self.assertGreaterEqual(psu["wattage"], required_watts)
            self.assertEqual(psu["price_brl"], approved[psu["name"]]["price_brl"])
            self.assertEqual(psu["purchase_url"], approved[psu["name"]]["url"])
            self.assertEqual(
                find_amazon_offer(psu["name"], "Fonte")["url"],
                approved[psu["name"]]["url"],
            )

        context = summarize_bundle(bundle)
        primary_psu = bundle["Fonte"][0]
        self.assertIn(primary_psu["purchase_url"], context)

        report = build_simulation_report("como montar um pc gamer de 7 mil reais?", bundle)
        build = report["build_options"][0]
        selected_name = build["parts"]["Fonte"]
        selected_offer = build["amazon_offers"]["Fonte"]
        self.assertEqual(selected_offer["price_brl"], approved[selected_name]["price_brl"])
        self.assertEqual(selected_offer["url"], approved[selected_name]["url"])

    def test_generic_psu_names_do_not_invent_a_brand(self):
        products = {product["name"]: product for product in AMAZON_PSU_PRODUCTS}
        self.assertIn("Fonte 600W", products)
        self.assertIn("Fonte 1000W", products)
        self.assertNotRegex("Fonte 600W", r"MSI|Corsair|Cooler Master")
        self.assertNotRegex("Fonte 1000W", r"MSI|Corsair|Cooler Master")

    def test_fixed_psu_data_matches_frontend_and_knowledge_table(self):
        project_root = Path(__file__).resolve().parent.parent
        frontend_html = (project_root / "FRONT_END" / "fonte.html").read_text(encoding="utf-8")
        frontend_rows = re.findall(
            r'<h2 class="product-name">([^<]+)</h2>\s*'
            r'<p class="product-price">R\$\s*([\d.]+),\d{2}</p>\s*'
            r'<a class="buy-button" href="([^"]+)">',
            frontend_html,
        )
        frontend_products = [
            {"name": name, "price_brl": int(price.replace(".", "")), "url": url}
            for name, price, url in frontend_rows
        ]
        self.assertEqual(frontend_products, AMAZON_PSU_PRODUCTS)

        knowledge_text = (
            project_root / "BACKEND" / "knowledge" / "diretrizes_orcamento_hardware_precos_reais (1).md"
        ).read_text(encoding="utf-8")
        for product in AMAZON_PSU_PRODUCTS:
            wattage = re.search(r"\b(\d{3,4})W\b", product["name"]).group(1)
            price = f"{product['price_brl']:,}".replace(",", ".")
            expected_row = (
                f"| **{product['name']}** | **{wattage} W** | "
                f"**R$ {price}** | **{product['url']}** |"
            )
            self.assertIn(expected_row, knowledge_text)

    def test_brl_catalog_search_does_not_return_external_psu_models(self):
        results = search_catalog("fonte para pc em reais", limit=20)
        approved_names = {product["name"] for product in AMAZON_PSU_PRODUCTS}
        psu_results = [item for item in results if item.get("_table") == "psu"]

        self.assertEqual({item["name"] for item in psu_results}, approved_names)
        self.assertTrue(all(item.get("purchase_url") for item in psu_results))


if __name__ == "__main__":
    unittest.main()
