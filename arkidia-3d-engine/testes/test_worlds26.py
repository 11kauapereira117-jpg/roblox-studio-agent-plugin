"""V2.6: tropeco antes de subir, descida que freia, legenda menta e V2.5 intacta."""
import ast, importlib, json, os, sys, unittest
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d")


class Refino(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("kit26.py", "gente26.py", "voo26.py", "render26.py"):
            if os.path.exists(f"{M}/v26/{f}"): ast.parse(open(f"{M}/v26/{f}").read())

    def test_nao_mexe_no_anterior(self):
        t = open(f"{M}/v26/monta.sh").read(); self.assertIn("../v25/monta.sh", t); self.assertNotIn("$A/../v25/projeto", t)

    def test_movimento(self):
        sys.path.insert(0, f"{M}/v26"); v = importlib.import_module("voo26")
        for t0 in (0, .1, .5):
            K = v.voo(1, 2, t0, 2.0, 30, 0, 88, tropeco=.4); self.assertTrue(all(a[0] < b[0] for a, b in zip(K, K[1:])))
            self.assertLess(K[2][2], .95, "no tropeco o pe ainda esta perto do chao"); self.assertLess(K[1][5] * K[2][5], 0, "tomba para um lado e depois para o outro")
            D = v.desce(1, 4, 2, t0=t0); self.assertTrue(all(a[0] < b[0] for a, b in zip(D, D[1:]))); self.assertEqual(D[-1][2], .82)
            D = D[1:] if t0 else D; q = [(a[2] - b[2]) / (b[0] - a[0]) for a, b in zip(D, D[1:4])]; self.assertGreater(q[0], q[2] * 2, "tem de frear perto do chao")

    def test_legenda(self):
        d = json.load(open(f"{M}/v26/legenda_menta.json")); self.assertEqual((d["texto"], d["realce"], d["contorno"], d["linhas"]), ("FFFFFF", "76E6BC", "111111", 2))


if __name__ == "__main__": unittest.main()
