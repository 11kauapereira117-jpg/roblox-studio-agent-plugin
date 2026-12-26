"""V2.8: versoes anteriores intactas, remendo do ator encaixa, som sem audio de terceiros sem fonte, conferidor de direcao."""
import ast, os, re, subprocess, sys, tempfile, unittest
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d"); A = os.path.abspath(M + "/v28"); sys.path.insert(0, A)


class V28(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("ator28", "diretor28", "som28", "fecha28", "render28"): ast.parse(open(f"{A}/{f}.py").read())
    def test_monta_sem_mexer_na_v27(self):
        self.assertIn("../v27/monta.sh", open(A + "/monta.sh").read())
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["bash", A + "/monta.sh", d + "/p"], capture_output=True, text=True); self.assertNotIn("SCRIPT ERROR", r.stdout + r.stderr)
            c = open(d + "/p/ator.gd").read(); self.assertNotIn("@@MEIO@@", c)
            for e in ("vergonha28", "sarcasmo", "indignado28", "surpresa28", "medo28"): self.assertEqual(len(re.findall(rf'^\s+"{e}"', c, re.M)), 2, e + ": precisa de rosto e de corpo")
            for l in re.findall(r'^\t"\w+": \[(.*)\],?$', c, re.M): self.assertEqual(len(l.split(",")), 24)
    def test_som_tem_fonte(self):
        leia = open(A + "/LEIA.md").read()
        for f in os.listdir(A + "/som"): self.assertIn(f[:-4], leia)
    def test_diretor(self):
        import diretor28 as D
        p = lambda t, n, v, e="calmo": {"t": t, "mundo": "m", "camera": {"nome": n, "vista": v, "lente": 35}, "gente": {"a": {"sente": e}, "b": {"sente": "calmo"}}}
        bom = {"dur": 4, "planos": [p(0, "REVELA", 12, "susto"), p(2, "EMPURRA", 1.8, "medo28")], "som": {"sons": [[1, "bum_choque", .5]]}}; self.assertEqual(D.olhar(bom), [])
        ruim = {"dur": 4, "planos": [p(0, "PUXA", 3), p(2, "PUXA", 3)], "som": {"sons": [[1, "grilos", .5], [2, "errou", .5]] * 3}}; m = " ".join(x[1] for x in D.olhar(ruim))
        for q in ("zoom sem motivo", "ninguem reage", "mesma camera", "nunca aparece inteiro", "efeitos demais", "perde a graca"): self.assertIn(q, m)


if __name__ == "__main__": unittest.main()
