"""Trava contra regressao de qualidade do WORLDS 3D: a Geladeira e o minimo."""
import copy, glob, importlib.util, json, os, unittest
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d", "padrao")
try:
    import cv2; TEM = True
except ImportError: TEM = False


class Padrao(unittest.TestCase):
    def setUp(self): self.D = json.load(open(A + "/padrao.json"))
    def test_referencias_guardadas(self):
        for n in ("geladeira", "desenhos"):
            self.assertIn(n, self.D); self.assertEqual(len(glob.glob(f"{A}/{n}/*.jpg")), 6)
    @unittest.skipUnless(TEM, "sem opencv")
    def test_trava(self):
        s = importlib.util.spec_from_file_location("padrao", A + "/padrao.py"); p = importlib.util.module_from_spec(s); s.loader.exec_module(p); g = self.D["geladeira"]
        self.assertEqual(p.reprova(g["imagem"], g["uso"]), [], "a propria Geladeira tem de passar")
        for grupo, k, v in (("imagem", "sombra", 5), ("imagem", "neon", 25), ("imagem", "contraste", 45), ("imagem", "movimento", 3), ("uso", "troca_rosto", .02), ("uso", "desfoque", 0)):
            x = copy.deepcopy(g); x[grupo][k] = v; self.assertTrue(p.reprova(x["imagem"], x["uso"]), f"{k} ruim tem de reprovar")


if __name__ == "__main__": unittest.main()
