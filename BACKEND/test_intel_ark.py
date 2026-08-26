import unittest
from unittest.mock import Mock, patch

from intel_ark import detect_intel_model, fetch_intel_specifications, parse_intel_specifications


SAMPLE_HTML = """
<html><body>
<div>Número de núcleos</div><div>14</div>
<div>Total de threads</div><div>20</div>
<div>Frequência turbo max</div><div>5.3 GHz</div>
<div>Cache</div><div>24 MB Intel Smart Cache</div>
<div>Potência básica do processador</div><div>125 W</div>
<div>Energia turbo máxima</div><div>181 W</div>
<div>Soquetes suportados</div><div>FCLGA1700</div>
<div>Tipos de memória</div><div>Up to DDR5 5600 MT/s Up to DDR4 3200 MT/s</div>
</body></html>
"""


class IntelArkTests(unittest.TestCase):
    def test_detects_model_from_message_or_selected_cpu(self):
        self.assertEqual(detect_intel_model("dados do i5 14600K"), "i5-14600k")
        bundle = {"CPU": [{"name": "Intel Core i7-14700K"}]}
        self.assertEqual(detect_intel_model("qual o consumo?", bundle), "i7-14700k")

    def test_parses_only_explicit_official_fields(self):
        specs = parse_intel_specifications(SAMPLE_HTML)
        self.assertEqual(specs["cores"], "14")
        self.assertEqual(specs["max_turbo_power"], "181 w")
        self.assertEqual(specs["socket"], "fclga1700")
        self.assertNotIn("pcie", specs)

    @patch("intel_ark.requests.get")
    def test_fetches_allowlisted_intel_page(self, get):
        response = Mock(url="https://www.intel.com.br/content/www/br/pt/products/sku/236799/test/specifications.html", text=SAMPLE_HTML)
        response.raise_for_status.return_value = None
        get.return_value = response
        result = fetch_intel_specifications("Intel i5-14600K")
        self.assertEqual(result["source"], "Intel Product Specifications")
        self.assertEqual(result["specifications"]["threads"], "20")

    @patch("intel_ark.requests.get", side_effect=__import__("requests").RequestException("blocked"))
    def test_uses_verified_snapshot_when_live_page_blocks_request(self, _get):
        result = fetch_intel_specifications("Intel i5-14600K")
        self.assertEqual(result["specifications"]["max_turbo_power"], "181 w")
        self.assertIn(result["retrieval"], {"live", "official_snapshot"})


if __name__ == "__main__":
    unittest.main()
