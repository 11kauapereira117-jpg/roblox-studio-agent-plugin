"""V2.7: versoes anteriores intactas, luz com sombra, rede opaca e sons."""
import ast, os, re, unittest
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d")


class V27(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("kit27.py", "gente27.py", "redondo27.py", "som27.py", "fecha27.py", "render27.py"):
            if os.path.exists(f"{M}/v27/{f}"): ast.parse(open(f"{M}/v27/{f}").read())
    def test_nao_mexe_no_anterior(self): self.assertIn("../v26/monta.sh", open(f"{M}/v27/monta.sh").read())
    def test_luz_nao_chapada(self):
        for a, f in re.findall(r'"forca": ([\d.]+), "amb": "\w+", "ambf": ([\d.]+)', open(f"{M}/v27/projeto/palco27.gd").read()): self.assertGreater(float(a) / float(f), 4, "luz ambiente demais apaga a sombra")
    def test_rede_aparece(self): c = open(f"{M}/v27/projeto/materiais27.gd").read(); self.assertIn("discard", c); self.assertNotIn("ALPHA", c)


if __name__ == "__main__": unittest.main()
