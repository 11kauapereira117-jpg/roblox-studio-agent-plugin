"""V2.5 (sombra viva e perda de gravidade): voo sem salto, volta com o pe no chao, sons validos e versoes anteriores intactas."""
import ast, os, sys, unittest
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d")


class Sombra(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("kit25.py", "gente25.py", "voo25.py", "som25.py", "fecha25.py", "render25.py"):
            if os.path.exists(f"{M}/v25/{f}"): ast.parse(open(f"{M}/v25/{f}").read())

    def test_nao_mexe_no_anterior(self):
        t = open(f"{M}/v25/monta.sh").read(); self.assertIn("../v24/monta.sh", t); self.assertNotIn("$A/../v24/projeto", t)

    def test_voo(self):
        sys.path.insert(0, f"{M}/v25"); import voo25
        K = voo25.voo(1, 2, .5, 2.0, giro=30, rola=88, fim=6); self.assertEqual(K[0][:4], [.5, 1, .82, 2]); self.assertTrue(all(a[0] < b[0] for a, b in zip(K, K[1:])), "tempo tem de andar")
        for a, b in zip(K, K[1:]): self.assertLess(abs(b[2] - a[2]) / (b[0] - a[0]), 5.0, "subida com salto")
        self.assertGreater(K[-1][2], 2.5); D = voo25.desce(1, 3, 2); self.assertAlmostEqual(D[-1][2], .82)

    def test_sons(self):
        try: import numpy as np, scipy, soundfile  # noqa
        except ImportError: self.skipTest("sem as bibliotecas de som")
        sys.path.insert(0, f"{M}/v25"); import som25
        for f in som25.MEUS: x = np.asarray(f()); self.assertTrue(np.isfinite(x).all() and np.abs(x).max() > .05, f.__name__)


if __name__ == "__main__": unittest.main()
