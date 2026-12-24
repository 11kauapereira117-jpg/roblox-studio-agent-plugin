"""Os tres motores separados: nada de um perfil muda sem teste e aceite, e cada versao estavel pode ser aberta."""
import os
import subprocess
import sys
import tempfile
import unittest

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, M + "/producao")
import motor  # noqa: E402


class Motores(unittest.TestCase):
    def test_nada_mudou_sem_aceite(self):
        for n, m in motor.registro()["motores"].items():
            with self.subTest(n):
                self.assertEqual([x for x in motor.conferir(n, m)[1] if x[1] != "aceito"], [])

    def test_shorts_3d_e_longo_tem_diretores_proprios(self):
        q = lambda f: [n for n, m in motor.registro()["motores"].items() if motor.usa(m, "arkidia-3d-engine/producao/" + f)]
        self.assertNotIn("ARKIDIA_YOUTUBE_LONG", q("direcao.py"))
        import direcao
        self.assertTrue(hasattr(direcao, "Diretor"))

    def test_mudanca_aparece(self):
        m = dict(motor.registro()["motores"]["ARKIDIA_SHORTS_2D"], aceitos={})
        self.assertIn(("arkidia-3d-engine/producao/montar.py", "mudou"), motor.conferir("x", m)[1])

    def test_abrir(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, M + "/producao/motor.py", "abrir", "ARKIDIA_SHORTS_2D", d + "/x"], check=True, capture_output=True)
            self.assertTrue(os.path.isfile(d + "/x/arkidia-3d-engine/godot2d/palco.gd"))


if __name__ == "__main__":
    unittest.main()
