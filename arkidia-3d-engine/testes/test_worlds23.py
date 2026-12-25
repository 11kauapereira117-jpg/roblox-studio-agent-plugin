"""V2.3 (gigante coletivo): passo gigante no instante do contato, lugares registrados e versoes anteriores intactas."""
import ast, os, sys, unittest
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d")


class Gigante(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("kit23.py", "gente23.py", "som23.py", "fecha23.py", "render23.py"):
            if os.path.exists(f"{M}/v23/{f}"): ast.parse(open(f"{M}/v23/{f}").read())        # kit23.py e gente23.py so entram depois do episodio publicado

    def test_lugares(self):
        p = open(f"{M}/v23/projeto/palco23.gd").read(); s = open(f"{M}/v23/som23.py").read()
        for w in ("vale", "floresta", "muralha"): self.assertIn(f'"{w}"', p); self.assertIn(f'"{w}": [', s)

    def test_nao_mexe_no_anterior(self):
        t = open(f"{M}/v23/monta.sh").read(); self.assertIn("../v22/monta.sh", t); self.assertNotIn("$A/../v22/projeto", t)

    def test_passo_gigante(self):
        try: import numpy, scipy, soundfile  # noqa
        except ImportError: self.skipTest("sem as bibliotecas de som")
        sys.path.insert(0, f"{M}/v23"); import som23
        # passo 5: um ciclo = 28 m, dois apoios por ciclo; 28 m andados = 2 passos
        C = {"dur": 2.0, "planos": [{"t": 0, "mundo": "vale", "camera": {"vista": 60}, "gente": {}, "colosso": {"em": [[0, 0, 0, 0], [2, 0, 28.1, 0]], "H": {"anda": 1, "passo": 5}}}]}
        F = [q for q in som23.automatica(C)[0] if q[1] == "passo_gigante"]; self.assertEqual(len(F), 2); self.assertAlmostEqual(F[1][0] - F[0][0], 1.0, delta=.05)


if __name__ == "__main__": unittest.main()
