"""V2.2 (cachorros): o som le os cachorros do plano e as versoes anteriores continuam iguais."""
import ast, os, re, unittest
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d")


class Cachorros(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("caes22.py", "kit22.py", "som22.py", "fecha22.py", "render22.py"):
            if os.path.exists(f"{M}/v22/{f}"): ast.parse(open(f"{M}/v22/{f}").read())        # kit22.py so entra depois do episodio publicado

    def test_racas_tem_tom_de_latido(self):
        t = open(f"{M}/v22/som22.py").read(); tom = re.search(r"TOM = \{(.*?)\}", t)[1]
        for r in ("CHIHUAHUA", "SALSICHA", "PUG", "BULLDOG", "POODLE", "HUSKY", "GOLDEN", "DALMATA", "ROTTWEILER", "PASTOR"): self.assertIn(f'"{r}"', tom)

    def test_ambiente_por_lugar(self):
        p = open(f"{M}/v22/projeto/palco22.gd").read(); s = open(f"{M}/v22/som22.py").read()
        for w in ("adocao", "lar", "bairro", "parque", "canil", "arena"): self.assertIn(f'"{w}"', p); self.assertIn(f'"{w}": [', s)

    def test_sons_com_origem(self):
        c = open(f"{M}/v22/som/CREDITOS.txt").read()
        for f in os.listdir(f"{M}/v22/som"):
            if f.endswith(".ogg"): self.assertIn(f[:-4], c)


if __name__ == "__main__": unittest.main()
