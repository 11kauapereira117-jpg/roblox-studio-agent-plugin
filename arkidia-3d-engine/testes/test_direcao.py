"""python3 -m unittest testes/test_direcao.py   A direcao automatica tem de ser repetivel, variada e recusar o que nao existe."""
import copy
import json
import math
import os
import sys
import unittest

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, M + "/producao")
import direcao  # noqa: E402

H = json.load(open(M + "/episodios/quiet_town/historia.json"))


class Direcao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = direcao.Diretor(H)
        cls.r = cls.d.rodar()

    def test_repetivel(self):
        self.assertEqual(json.dumps(self.r), json.dumps(direcao.Diretor(H).rodar()))

    def test_mudar_o_fim_preserva_o_comeco(self):
        h = copy.deepcopy(H)
        h["cenas"][-1]["texto"][-1] = "{LEO pavor} The end came quietly that night."
        n = sum(1 for p in self.r["planos"] if p["cena"] != "quarto_noite")
        self.assertEqual(self.r["planos"][:n], direcao.Diretor(h).rodar()["planos"][:n])

    def test_vertical(self):
        r = direcao.Diretor(dict(H, formato="vertical")).rodar()
        self.assertGreater(len(r["planos"]), len(self.r["planos"]))

    def test_sem_repeticao_e_sem_encostar(self):
        u = [q for q in self.d.usos if q[0] != "longe"]
        self.assertFalse(any(a == b for a, b in zip(u, u[1:])))
        self.assertEqual(len({p["id"] for p in self.r["planos"]}), len(self.r["planos"]))
        for p in self.r["planos"]:
            e = [a["em"] for a in p["atores"].values()]
            for i, a in enumerate(e):
                self.assertTrue(all(math.dist(a, b) > .95 for b in e[i + 1:]), p["id"])

    def test_recusa(self):
        for t in ("{LEO voar} One two three.", "{som buzina} One two three.", "{mostra BIA} One two three."):
            with self.assertRaises(SystemExit):
                direcao.Diretor(dict(H, cenas=[dict(lugar="rua_noite", entra="LEO alegre", texto=[t])])).rodar()
        with self.assertRaises(SystemExit):
            direcao.Diretor(dict(H, cenas=[dict(lugar="lua_noite", texto=["One two three."])])).rodar()


if __name__ == "__main__":
    unittest.main()
