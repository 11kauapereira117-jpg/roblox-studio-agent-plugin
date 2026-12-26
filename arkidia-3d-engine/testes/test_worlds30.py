"""V3.0: V2.9 intacta, remendos encaixam, numeros e lugares ligados."""
import ast, os, subprocess, tempfile, unittest
A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d", "v30"))


class V30(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("gente30", "kit30", "render30", "fecha30"): ast.parse(open(f"{A}/{f}.py").read())
    def test_monta(self):
        self.assertIn("../v29/monta.sh", open(A + "/monta.sh").read())
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["bash", A + "/monta.sh", d + "/p"], capture_output=True, text=True); self.assertNotIn("SCRIPT ERROR", r.stdout + r.stderr); self.assertEqual(r.stderr, "")
            self.assertIn("palco30.gd", open(d + "/p/base18.gd").read()); self.assertIn("cena30.gd", open(d + "/p/principal.tscn").read()); self.assertTrue(os.path.exists(d + "/p/fonte30.ttf"))
    def test_folha_usa_a_cena_nova(self): self.assertIn("$A/projeto/cena30.gd", open(A + "/folha.sh").read())


if __name__ == "__main__": unittest.main()
