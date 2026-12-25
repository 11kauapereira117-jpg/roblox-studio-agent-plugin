import json, os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../mundos3d/v16"))
import direcao16 as D


class Direcao16(unittest.TestCase):
    base = {"musica": [[0, 9, "run_amok", .13]], "nivel": [[0, 1], [9, 1]], "sons": [[1.0, "sininho", .1, .5]], "ritmo": 1.0}

    def em(self, s, t): return float(np.interp(t, *zip(*s["nivel"])))

    def test_pausas_da_voz(self):
        x = np.random.default_rng(1).normal(0, .2, 4 * D.SR); x[int(1.5 * D.SR):2 * D.SR] = 0
        p = D.pausas(x); self.assertEqual(len(p), 1); self.assertAlmostEqual(p[0][0], 1.5, delta=.03); self.assertAlmostEqual(p[0][1], 2.0, delta=.03)

    def test_revelacao_cala_na_pausa_e_volta_cheia(self):
        s = D.junta(self.base, [[4.0, "revelacao", 1.0]], [[3.6, 3.98]], [], 9); self.assertLess(self.em(s, 3.8), .15); self.assertGreater(self.em(s, 4.1), 1.1); self.assertAlmostEqual(self.em(s, 7), 1, delta=.02); self.assertEqual(s["pedir_pausa"], [])

    def test_tensao_desce_aos_poucos(self):
        s = D.junta(self.base, [[2.0, "tensao", 3.0]], [], [], 9); self.assertGreater(self.em(s, 2.2), self.em(s, 3.5)); self.assertAlmostEqual(self.em(s, 4.8), .55, delta=.03)

    def test_efeito_no_instante_e_do_tamanho_da_batida(self):
        s = D.junta(self.base, [], [], [(5.0, "queda", 1.0, .5), (7.0, "queda", .2, .5)], 9); q = [e for e in s["sons"] if e[1] == "pesado"]; self.assertEqual([e[0] for e in q], [5.0, 7.0]); self.assertGreater(q[0][2], 2 * q[1][2])

    def test_voz_nao_muda_e_falta_de_pausa_so_avisa(self):
        with self.assertRaises(SystemExit): D.junta({**self.base, "ritmo": 1.15}, [], [], [], 9)
        s = D.junta(self.base, [[4.0, "humor", .5]], [], [], 9); self.assertEqual(s["ritmo"], 1.0); self.assertEqual(s["pedir_pausa"], [[4.0, "humor"]])


if __name__ == "__main__": unittest.main()
