import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../mundos3d/v22"))
import ganchos22, troca_gancho22


class Ganchos22(unittest.TestCase):
    def test_pequeno_manda(self):
        P = ganchos22.pequeno_manda("bairro", "BETO", x=1.0, z=.5)
        self.assertEqual([p["t"] for p in P], [0, .8, 1.75]); self.assertLessEqual(P[0]["camera"]["vista"], .8)                   # rosto grande no quadro 0
        self.assertLess(P[0]["caes"]["chi"]["late"][0][0], .1); self.assertLess(P[0]["caes"]["chi"]["olha"][0][1][1], 0)          # late na hora, olhando para baixo
        for p in P: self.assertTrue(all(g["para"] in p["gente"] and g["de"]["cao"] in p["caes"] for g in p["guias"]))
        self.assertEqual(len({p["camera"]["nome"] for p in P}), 3)

    def test_pacotes_aac(self):
        q = lambda n: bytes([255, 241, 0x4c, (n >> 11) & 3, (n >> 3) & 255, ((n & 7) << 5) | 31, 252]) + bytes(n - 7)
        self.assertEqual([len(x) for x in troca_gancho22.pacotes(q(20) + q(300) + q(9))], [20, 300, 9])


if __name__ == "__main__": unittest.main()
