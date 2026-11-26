import unittest
from pathlib import Path


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "FRONT_END"


class MobileLayoutTests(unittest.TestCase):
    def _read(self, filename):
        return (FRONTEND_DIR / filename).read_text(encoding="utf-8")

    def test_simulator_pages_have_mobile_viewport(self):
        for filename in ("compatibilidadeRAM.html", "compatibilidadeSSD.html", "calculaGargalo.html"):
            with self.subTest(filename=filename):
                page = self._read(filename)
                self.assertIn('name="viewport"', page)
                self.assertIn("width=device-width", page)

    def test_simulator_pages_share_mobile_width_scale(self):
        expected_width = "width:min(100%, 560px)"
        for filename in ("compatibilidadeRAM.html", "compatibilidadeSSD.html", "calculaGargalo.html"):
            with self.subTest(filename=filename):
                page = self._read(filename).replace(" ", "")
                self.assertIn(expected_width.replace(" ", ""), page)
                self.assertIn("font-size:clamp(28px,8vw,36px)", page)


if __name__ == "__main__":
    unittest.main()
