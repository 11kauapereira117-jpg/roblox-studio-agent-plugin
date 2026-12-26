"""V2.4 (giz que vira objeto): sons do giz no instante certo, legenda so do episodio e versoes anteriores intactas."""
import ast, os, sys, tempfile, unittest
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d")


class Giz(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("kit24.py", "gente24.py", "som24.py", "fecha24.py", "render24.py"):
            if os.path.exists(f"{M}/v24/{f}"): ast.parse(open(f"{M}/v24/{f}").read())

    def test_nao_mexe_no_anterior(self):
        t = open(f"{M}/v24/monta.sh").read(); self.assertIn("../v23/monta.sh", t); self.assertNotIn("$A/../v23/projeto", t)

    def _som(self):
        try: import numpy, scipy, soundfile  # noqa
        except ImportError: self.skipTest("sem as bibliotecas de som")
        sys.path.insert(0, f"{M}/v24"); import som24, fecha24; return som24, fecha24

    def test_giz_no_tempo(self):
        som24, _ = self._som()
        C = {"dur": 3.0, "planos": [{"t": 1.0, "mundo": "rua", "camera": {"vista": 6}, "gente": {}, "magia": {"a": {"risca": [0, .5], "nasce": [.6, .3], "apaga": [1.5, .3]}}}]}
        F = {q[1]: q[0] for q in som24.automatica(C)[0]}; self.assertAlmostEqual(F["risca_giz"], 1.0); self.assertAlmostEqual(F["nasce_giz"], 1.6); self.assertAlmostEqual(F["some_giz"], 2.5)

    def test_legenda_do_episodio(self):
        _, f = self._som(); f.E.update(fonte="X", tam=90, realce="76E6BC", contorno="111111", margem=300)
        with tempfile.NamedTemporaryFile("r", suffix=".ass") as a:
            f.legenda([[0, 1, "um *dois*|tres"]], 1080, 1920, a.name); t = open(a.name).read()
        self.assertIn("&HBCE676&", t); self.assertIn("\\N", t); self.assertNotIn("*", t); f.E.clear()


if __name__ == "__main__": unittest.main()
