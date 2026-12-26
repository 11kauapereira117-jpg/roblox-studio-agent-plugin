"""V3.3: V3.2 intacta por baixo, remendo encaixa, tecido liso so no personagem."""
import ast, os, subprocess, tempfile, unittest
A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d", "v33"))


class V33(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("gente33", "render33"): ast.parse(open(f"{A}/{f}.py").read())
    def test_monta(self):
        self.assertIn("../v32/monta.sh", open(A + "/monta.sh").read())
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["bash", A + "/monta.sh", d + "/p"], capture_output=True, text=True); self.assertNotIn("SCRIPT ERROR", r.stdout + r.stderr); self.assertEqual(r.stderr, "")
            m = open(d + "/p/materiais.gd").read(); self.assertIn("cena30.gd", open(d + "/p/principal.tscn").read()); self.assertIn("sin(tr.x)", m[m.index('"pano17": "'):m.index('"pano31": "')])
            for n in ("pano31", "cabelo31", "sapato31"): i = m.index(f'"{n}": "'); self.assertNotIn("sin(tr.x)", m[i:m.index("\n", i)])
    def test_padrao_blocado(self):
        g = open(A + "/gente33.py").read(); self.assertIn("import gente29", g); self.assertIn("KX = .9235", g)      # malha aprovada + ombro 10% menor
        for n in ("TEO", "CAMILA", "DUDU"): self.assertIn(f'"{n}":', g)
        p = open(A + "/PADRAO.md").read()
        for x in ("acima da cabeca", "primeiro segundo", "verde-menta", "-15 LUFS"): self.assertIn(x, p)


if __name__ == "__main__": unittest.main()
