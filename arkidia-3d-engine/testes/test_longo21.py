"""Motor longo V2.1: contato, ombro que ajuda a mao, corrida, montaria, tamanho e cor da emenda."""
import os, sys, unittest, subprocess, tempfile, shutil
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "longo21"); sys.path.insert(0, A)
try: from gestos import *; TEM = True
except ImportError: TEM = False


@unittest.skipUnless(TEM, "precisa do numpy")
class V21(unittest.TestCase):
    def setUp(s): Trilha.corte = []

    def test_ombro_aproxima_a_mao(s):
        r = []
        for K in (Ator, Gente): a = K("a", "heroi"); a.poe(0, **DEPE); a.crua(0, dict(mdW=[-.62, 1.02, .30], mdw=1)); r.append(a.junta(.5)["falta"][0])
        s.assertGreater(r[0], .02); s.assertLess(r[1], r[0] - .02)

    def test_corrida_nao_escorrega(s):
        for t in ("homem", "moca", "crianca", "forte"): a = Gente("a", t); a.poe(0, **DEPE); a.corre(0, 2, [0, 0, 8], susto=True); s.assertEqual([e for e in conferir(a, quadros(a, 0, 44)) if "PE" in e[3] or "dentro" in e[3]], [])

    def test_montado_segue_o_bicho_e_segura(s):
        c = Cao(); c.poe(0, esc=5.2, pesc=[36, 0]); c.vai(0, 2, [0, 0, 30], "galope"); h = Gente("h", "heroi"); h.grupo = montado(c, tras=-.028); h.poe(0, **{**DEPE, "pos": [0, -.62, 0], "esp": [14, 0, 0]}); gruda(h, .2, 2, "e", redea(c, 1), .1, "punho", cot=[1, -.3, -.4])
        for t in (.5, 1.0, 1.5): s.assertLess(h.resolve(t)["falta"][1], .10); s.assertLess(abs(h.resolve(t)["esp"][0][0][2] - c.resolve(t)["esp"][4][0][2]), 1.2)

    def test_tamanho_termina_no_valor(s): c = Cao(); c.poe(0, esc=1.0); tamanho(c, 1, 1.0, 3.0); s.assertAlmostEqual(float(c.val("esc", 2.0)), 3.0, 5); s.assertLess(float(c.val("esc", 1.0)), 1.0); s.assertGreater(max(float(c.val("esc", 1 + i / 24)) for i in range(20)), 3.05)

    def test_carinho_e_abraco(s):
        c = Cao(); c.poe(0, pos=[.34, 0, .30], ang=-12, senta=1); a = Gente("a", "heroi"); a.poe(0, **{**DEPE, **JOELHO, "pos": [-.24, 0, .16], "ang": 34, "esp": [12, 4, 4]}); carinho(a, c, 0, 1.6); s.assertLess(max(a.resolve(t)["falta"][1] for t in (.3, .8, 1.4)), .03); s.assertGreater(abs(float((c.val("cab", .7) - c.val("cab", 0))[2])), 5)
        h = Gente("h", "heroi"); m = Gente("m", "mae"); h.poe(0, **{**DEPE, "pos": [.34, 0, .40], "ang": -90, "esp": [7, 0, -11], "cab": [-6, 14, -13]}); m.poe(0, **{**DEPE, "pos": [-.01, 0, .28], "ang": 90, "esp": [12, 0, -11], "cab": [-10, 16, -14]}); abraco(m, h, 0, 2, (0, 0, 1))
        B, C = bolas(m, m.resolve(1.2))["cab"], bolas(h, h.resolve(1.2))["cab"]; f = B[1] + C[1] - np.linalg.norm(B[0] - C[0]); s.assertGreater(f, .02); s.assertLess(f, .09)

    @unittest.skipUnless(shutil.which("ffmpeg"), "precisa do ffmpeg")
    def test_emenda_nao_muda_a_cor(s):
        d = tempfile.mkdtemp(); f = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True); f("-f", "lavfi", "-i", "color=0xE4573D:s=320x180:r=24:d=1", "-pix_fmt", "yuv420p", d + "/b.mp4"); f("-f", "lavfi", "-i", "sine=d=1", d + "/s.wav"); subprocess.run(["bash", "-c", "echo \"file '$0/b.mp4'\" > $0/lista.txt", d], check=True)
        r = subprocess.run(["bash", A + "/junta.sh", d + "/o.mp4", d + "/s.wav", "-", "24", "-", d], capture_output=True, text=True); s.assertEqual(r.returncode, 0, r.stderr); x, y = [[float(k) for k in p.split()] for p in r.stdout.split("cor do bloco:")[1].split("\n")[0].split("final:")]; [s.assertLess(abs(p - q), 1.5) for p, q in zip(x, y)]


if __name__ == "__main__": unittest.main()
