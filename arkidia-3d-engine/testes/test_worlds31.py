"""V3.1: V3.0 intacta por baixo, remendo encaixa, tecido liso so no personagem."""
import ast, os, subprocess, tempfile, unittest
A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d", "v31"))


class V31(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("gente31", "ator31", "render31"): ast.parse(open(f"{A}/{f}.py").read())
    def test_monta(self):
        self.assertIn("../v30/monta.sh", open(A + "/monta.sh").read())
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["bash", A + "/monta.sh", d + "/p"], capture_output=True, text=True); self.assertNotIn("SCRIPT ERROR", r.stdout + r.stderr); self.assertEqual(r.stderr, "")
            m = open(d + "/p/materiais.gd").read(); self.assertIn("cena30.gd", open(d + "/p/principal.tscn").read()); self.assertIn("sin(tr.x)", m[m.index('"pano17": "'):m.index('"pano31": "')])
            for n in ("pano31", "cabelo31", "sapato31"): i = m.index(f'"{n}": "'); self.assertNotIn("sin(tr.x)", m[i:m.index("\n", i)])


if __name__ == "__main__": unittest.main()
