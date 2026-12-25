"""Motor longo V2 (experimental): atuacao, contato e camera sao reprovados por numero, sem renderizar."""
import os, sys, unittest
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, "..", "longo2"))
try: import numpy as np
except ImportError: np = None


@unittest.skipIf(np is None, "numpy ausente")
class Longo2(unittest.TestCase):
    def setUp(s):
        import atuacao, camera
        s.A, s.C = atuacao, camera; atuacao.Trilha.corte = []

    def test_osso_nao_estica(s):
        a = np.zeros(3); m, p = s.A.dois(a, np.array([5.0, 0, 0]), .3, .3, np.array([0, 1.0, 0])); s.assertAlmostEqual(np.linalg.norm(m - a), .3, 5); s.assertAlmostEqual(np.linalg.norm(p - m), .3, 5)

    def test_andar_sem_patinar(s):
        h = s.A.Ator("h", "heroi", pos=[0, 0, 0]); h.anda(.5, 2.5, [0, 0, 1.6]); r = s.A.conferir(h, s.A.quadros(h, 0, 80)); s.assertEqual([x for x in r if "patinando" in x[3] or "TRANCO" in x[3]], [])

    def test_mao_fora_do_alcance_e_reprovada(s):
        h = s.A.Ator("h", "heroi"); h.mao(.2, "d", [-3, 1, 0], .3, mundo=True); s.assertTrue(any("longe do alvo" in x[3] for x in s.A.conferir(h, s.A.quadros(h, 0, 30))))

    def test_camera_dentro_do_movel_e_rosto_tampado(s):
        h = s.A.Ator("h", "heroi"); q = {"h": s.A.quadros(h, 0, 24)}
        c = s.C.Camera(); c.plano(0, 1, (0, 1.3, 3), (0, 1.2, 0), 45, foco="h"); s.assertEqual(c.conferir_foco(q, []), [])
        s.assertTrue(any("tampado" in x for x in c.conferir_foco(q, [("armario", (-1, 0, 1.4), (1, 2, 1.8))]))); s.assertTrue(any("dentro" in x for x in c.conferir_foco(q, [("armario", (-1, 0, 2.8), (1, 2, 3.2))])))


if __name__ == "__main__": unittest.main()
