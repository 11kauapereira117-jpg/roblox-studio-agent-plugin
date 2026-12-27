"""Modo de producao: comando curto, nada do motor muda, defeito plantado e acusado."""
import json, os, re, sys, tempfile, unittest
A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d")); sys.path.insert(0, A + "/prod")
import prod
MOD = json.load(open(A + "/v34/modelo34.json"))


class Producao(unittest.TestCase):
    def test_manual_pequeno_e_verdadeiro(self):
        m = open(A + "/prod/MANUAL.md").read(); self.assertLess(len(m), 9000); self.assertLess(len(open(A + "/../../CLAUDE.md").read()), 2600)
        for c in re.findall(r"`P (\w+)", m): self.assertIn(f'"{c}"', open(A + "/prod/prod.py").read())
        for f in re.findall(r"`(v34/[\w.]+)`", m): self.assertTrue(os.path.exists(f"{A}/{f}"), f)
    def test_sem_segredo_nem_caminho_local(self):
        for f in ("prod.py", "voz.py", "catalogo.json", "consumo.json", "MANUAL.md"): self.assertNotIn("scratchpad", open(f"{A}/prod/{f}").read())
        self.assertIn("local.json", open(A + "/prod/.gitignore").read())
    def test_chave_da_producao_nao_chega_ao_motor(self):
        with tempfile.TemporaryDirectory() as t:
            json.dump(dict(MOD, olhar=[3.0]), open(t + "/ep.json", "w")); d, f = prod.limpo(t); self.assertIn("olhar", d); self.assertEqual(json.load(open(f)), MOD)
    def test_folha_escolhe_gancho_climax_e_sinal(self):
        Q = prod.importantes(dict(MOD, olhar=[6.5]), {"sinais": [["imagem", 3, 3.4, "x"]]}); self.assertEqual((Q[0], Q[195], Q[102]), ("gancho", "climax", "sinal")); self.assertLessEqual(len(Q), 20)
        g = dict(MOD, dur=80.0, planos=[dict(p, t=p["t"] + 8 * k) for k in range(10) for p in MOD["planos"]]); self.assertLessEqual(len(prod.importantes(g, {})), 16)
    def test_regras_guardadas_e_instalador_travado(self):
        r = open(A + "/../memoria/ARKIDIA_WORLDS_3D_REGRAS.md").read()
        for x in ("**Historia.**", "**Camera.**", "**Cenario.**", "**Imagem.**", "**Personagens.**", "**Edicao.**", "**Tempo e tokens.**"): self.assertIn(x, r)
        i = open(A + "/prod/instalar.sh").read(); self.assertGreaterEqual(len(re.findall(r"[0-9a-f]{64}", i)), 6); self.assertEqual(len(open(A + "/prod/biblioteca.sha256").read().splitlines()), 99)
    def test_pacote_vai_e_volta(self):
        with tempfile.TemporaryDirectory() as t:
            v = dict(prod.L); prod.L.update(trab=t + "/a", lib=t); os.makedirs(t + "/a/ep1/voz"); open(t + "/a/ep1/ep.json", "w").write("{}"); open(t + "/a/ep1/final.mp4", "w").write("x")
            try: prod.pacote(t + "/a/ep1"); prod.L["trab"] = t + "/b"; os.makedirs(t + "/b"); self.assertEqual(prod.abrir(t + "/a/ep1_privado.tar.gz"), 0); self.assertEqual(open(t + "/b/ep1/ep.json").read(), "{}"); self.assertFalse(os.path.exists(t + "/b/ep1/final.mp4"))
            finally: prod.L.clear(); prod.L.update(v)
    def test_tokens_so_numeros(self):
        s = prod.soma([(1, 10, 2, 1, 3), (2, 10, 2, 1, 3)]); self.assertEqual((s["passos"], prod.total(s), s["cache_lido"], s["cache_gravado"], s["novos"], s["saida"], prod.contexto(s)), (2, 32, 20, 4, 2, 6, 13))
        for e in json.load(open(A + "/prod/consumo.json"))["episodios"]: self.assertTrue({"passos", "cache_lido", "cache_gravado", "novos", "saida", "min"} <= set(e))
    def test_varredura_acusa(self):
        try: import cv2, numpy as np
        except ImportError: self.skipTest("sem cv2")
        r = np.random.default_rng(1); base = cv2.resize(r.integers(60, 200, (16, 9, 3), np.uint8), (270, 480)); F = [np.roll(base, 3 * i, 1) for i in range(60)]; F[20] = F[20] * 0; F[30:60] = [base] * 30
        with tempfile.TemporaryDirectory() as t:
            w = cv2.VideoWriter(t + "/a.mp4", cv2.VideoWriter_fourcc(*"mp4v"), 30, (270, 480)); [w.write(x) for x in F]; w.release(); S, n = prod.varre(t + "/a.mp4", {"planos": [{"t": 0}, {"t": 1.0}]})
        x = " ".join(s[2] for s in S); self.assertEqual(n, 60); self.assertIn("lisa", x); self.assertIn("piscada", x); self.assertIn("parado", x)


if __name__ == "__main__": unittest.main()
