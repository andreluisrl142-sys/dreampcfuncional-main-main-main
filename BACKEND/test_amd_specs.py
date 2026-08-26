import unittest
from unittest.mock import Mock, patch

from amd_specs import detect_amd_model, fetch_amd_specifications, parse_amd_specifications


SAMPLE_HTML = """
<html><body>
<div>Processor Architecture</div><div>Zen 4</div>
<div># of CPU Cores</div><div>6</div><div># of Threads</div><div>12</div>
<div>Max. Boost Clock</div><div>Up to 5.1 GHz</div><div>Base Clock</div><div>3.8 GHz</div>
<div>L3 Cache</div><div>32 MB</div><div>Default TDP</div><div>65W</div>
<div>CPU Socket</div><div>AM5</div>
</body></html>
"""


class AmdSpecsTests(unittest.TestCase):
    def test_detects_model_from_message_or_bundle(self):
        self.assertEqual(detect_amd_model("Ryzen 5 7600"), "ryzen 5 7600")
        self.assertEqual(detect_amd_model("AMD Ryzen 5 5600GT"), "ryzen 5 5600gt")
        self.assertEqual(detect_amd_model("Ryzen 9 9950X3D"), "ryzen 9 9950x3d")
        bundle = {"CPU": [{"name": "AMD Ryzen 7 7800X3D"}]}
        self.assertEqual(detect_amd_model("qual o tdp?", bundle), "ryzen 7 7800x3d")

    def test_parses_explicit_fields(self):
        specs = parse_amd_specifications(SAMPLE_HTML)
        self.assertEqual(specs["cores"], "6")
        self.assertEqual(specs["architecture"], "zen 4")
        self.assertEqual(specs["socket"], "am5")

    @patch("amd_specs.requests.get")
    def test_fetches_allowlisted_amd_page(self, get):
        response = Mock(url="https://www.amd.com/en/products/processors/test.html", text=SAMPLE_HTML)
        response.raise_for_status.return_value = None
        get.return_value = response
        result = fetch_amd_specifications("Ryzen 5 7600")
        self.assertEqual(result["source"], "AMD Product Specifications")
        self.assertEqual(result["specifications"]["tdp"], "65w")


if __name__ == "__main__":
    unittest.main()
