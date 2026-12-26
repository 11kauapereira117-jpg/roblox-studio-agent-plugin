"""V2.9: V2.8 intacta, remendos encaixam, numero e cabelo novos ligados."""
import ast, os, subprocess, tempfile, unittest
A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d", "v29"))


class V29(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("ator29", "gente29", "redondo29", "render29"): ast.parse(open(f"{A}/{f}.py").read())
    def test_monta(self):
        self.assertIn("../v28/monta.sh", open(A + "/monta.sh").read())
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["bash", A + "/monta.sh", d + "/p"], capture_output=True, text=True); self.assertNotIn("SCRIPT ERROR", r.stdout + r.stderr); self.assertEqual(r.stderr, "")
            c = open(d + "/p/ator.gd").read(); self.assertIn("corpo28", c); self.assertIn("tanh(2.6", c)
    def test_corpo_encaixa_no_v27(self):                                      # se o redondo27 mudasse, as trocas em memoria falhariam caladas
        s = open(A + "/redondo29.py").read(); base = open(A + "/../v27/redondo27.py").read()
        for n in ast.walk(ast.parse(s)):
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "troca" and len(n.args) == 2 and "[(-.13" in n.args[0].value: self.assertIn(n.args[0].value, base)
    def test_fonte_existe(self): self.assertTrue(os.path.exists(A + "/../../fontes/Anton-Regular.ttf"))


if __name__ == "__main__": unittest.main()
