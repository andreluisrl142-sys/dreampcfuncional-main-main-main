"""Testes do verificador automatico de memoria (FRONT_END/DDRcompative.js).

Roda a funcao verificarDDR de verdade no Node.js. Se o Node nao estiver
instalado, os testes sao pulados (no GitHub Actions o Node ja vem instalado).
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

FRONT_END = Path(__file__).resolve().parent.parent / "FRONT_END"
DDR_SCRIPT = FRONT_END / "DDRcompative.js"
NODE = shutil.which("node")


def verificar(ram_type, socket):
    code = (
        f"const {{ verificarDDR }} = require({json.dumps(str(DDR_SCRIPT))});"
        f"console.log(JSON.stringify(verificarDDR({json.dumps(ram_type)}, {json.dumps(socket)})));"
    )
    output = subprocess.run([NODE, "-e", code], capture_output=True, text=True, check=True).stdout
    return json.loads(output)


@unittest.skipUnless(NODE, "Node.js nao instalado")
class VerificarDDRTests(unittest.TestCase):
    def test_ddr5_on_am4_is_incompatible(self):
        result = verificar("DDR5", "AM4")
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["title"], "Incompatible")

    def test_ddr4_on_am4_is_compatible(self):
        self.assertEqual(verificar("DDR4", "AM4")["status"], "ok")

    def test_ddr4_on_am5_is_incompatible(self):
        self.assertEqual(verificar("DDR4", "AM5")["status"], "error")

    def test_ddr5_on_am5_is_compatible(self):
        self.assertEqual(verificar("DDR5", "AM5")["status"], "ok")

    def test_lga1700_depends_on_the_board(self):
        for ram_type in ("DDR4", "DDR5"):
            with self.subTest(ram_type=ram_type):
                self.assertEqual(verificar(ram_type, "LGA1700")["status"], "warn")

    def test_waits_until_ram_and_platform_are_selected(self):
        self.assertEqual(verificar("", "AM4")["status"], "waiting")
        self.assertEqual(verificar("DDR4", "")["status"], "waiting")


class IndexPageWiringTests(unittest.TestCase):
    """A tela inicial carrega o verificador e mostra o card de memoria."""

    def test_index_loads_ddr_script_before_main_script(self):
        html = (FRONT_END / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="ram-compat-msg"', html)
        self.assertLess(html.index('src="DDRcompative.js"'), html.index('src="indexJAVASCRIPT.js"'))

    def test_every_ram_option_declares_its_type(self):
        html = (FRONT_END / "index.html").read_text(encoding="utf-8")
        ram_select = html[html.index('id="ram-select"'):]
        ram_select = ram_select[:ram_select.index("</select>")]
        options = [line for line in ram_select.splitlines() if "<option" in line and 'value=""' not in line]
        self.assertTrue(options)
        for option in options:
            self.assertRegex(option, r'data-ram-type="DDR[45]"')


if __name__ == "__main__":
    unittest.main()
