"""V2.1: o que nao pode quebrar em silencio."""
import copy, glob, importlib, os, re, sys, unittest
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d"); V = os.path.join(RAIZ, "v21"); sys.path.insert(0, V)
import diretor21 as D, ganchos21, prova21, render21


def ler(p):
    with open(os.path.join(RAIZ, p), encoding="utf-8") as f: return f.read()


def cenas():
    P = [{"t": i * 1.0, "mundo": "casa", "camera": {"nome": "EMPURRA"}, "gente": {"a": {"q": "BETO", "em": [0, i]}}} for i in range(4)]
    P[2]["gente"]["a"] = {"continua": True}; return {"dur": 4.0, "planos": P, "voz": [], "legendas": []}


class V21(unittest.TestCase):
    def chaves(self, C): return [render21.chave(C, (i * 30, i * 30 + 29, i), "m", "9x16") for i in range(4)]

    def test_camada_por_cima_da_v20(self):
        m = ler("v21/monta.sh"); self.assertIn("../v20/monta.sh", m); self.assertIn("ator21.py", m); self.assertIn("SCRIPT ERROR", m)

    def test_cache_refaz_so_o_que_mudou(self):
        a = self.chaves(cenas()); C = cenas(); C["planos"][3]["gente"]["a"]["em"] = [9, 9]; b = self.chaves(C); self.assertEqual([x != y for x, y in zip(a, b)], [False, False, False, True])

    def test_cache_segue_quem_continua(self):
        a = self.chaves(cenas()); C = cenas(); C["planos"][1]["gente"]["a"]["em"] = [9, 9]; b = self.chaves(C); self.assertEqual([x != y for x, y in zip(a, b)], [False, True, True, False])

    def test_cache_ignora_legenda_som_e_nivel(self):
        C = cenas(); C["legendas"] = [[0, 1, "oi"]]; C["som"] = {"sons": []}; C["planos"][0]["nivel"] = "A"; self.assertEqual(self.chaves(cenas()), self.chaves(C))

    def test_lotes_nao_perdem_nem_repetem(self):
        C = cenas(); B = [(i * 30, i * 30 + 29, i) for i in range(4)]; self.assertEqual(sorted(b for l in render21.lotes(B, C, 260) for b in l), B)

    def test_cinco_aberturas(self):
        for m, mundo in ganchos21.MODELOS:
            L = D.gancho(m, mundo, "BETO", ("CENOURA", "TOMATE", "MAE"), {"acontece": .5}); self.assertGreaterEqual(len(L), 4); self.assertEqual(L[0]["t"], 0); self.assertTrue(all(b["t"] > a["t"] for a, b in zip(L, L[1:]))); self.assertEqual({p["nivel"] for p in L}, {"A"})
        self.assertIn("colosso", D.gancho("gigante_aparece", "geladeira", "BETO", ("CENOURA", "TOMATE", "MAE"), {})[0]["gente"])

    def test_casa_nao_mostra_o_fim_do_piso(self):
        q = [p["camera"] for p in D.gancho("contagem", "casa", "BETO", ("MAE",) * 3, {}) if p["camera"]["_i"] == "revelacao"][0]; self.assertLessEqual(q["ate"], 7)

    def test_camera_nao_repete(self):
        a = D.camera_da_acao("fala", "x"); b = D.camera_da_acao("conversa", "x", a); self.assertNotEqual((a.get("az"), a["vista"]), (b.get("az"), b["vista"]))

    def test_gestos_existem_no_ator(self):
        t = "".join(open(f, encoding="utf-8").read() for f in glob.glob(RAIZ + "/../**/ato*.gd", recursive=True)) + (ler("v20/ator20.py") + "\n" + ler("v17/materiais17.py") + ler("v15/monta.sh").replace("\\t", "\t")).replace('\\"', '"').replace("\\t", "\t").replace("\\n", "\n")
        nomes = {x for l in re.findall(r'^\t+((?:"\w+",? ?)+):', t, re.M) for x in re.findall(r"\w+", l)} | set(re.findall(r'"(\w+)":(?:\s+#| \[[\d.-]+, [\d.-]+, )', t)) | set(re.findall(r"\"(\w+)\"\s*:", ler("v20/ator20.py").replace(chr(92), ""))) | {"solto", "acenar"}
        for n, a in D.ATOS.items():
            for c in ("faz", "sente"):
                for q in a[c]: self.assertIn(q[1], nomes, n)
        self.assertNotIn("comemora", nomes)

    def test_confere_acusa_plano_ruim(self):
        C = cenas(); C["dur"] = 9.0; C["legendas"] = [[0, 1, "legenda com palavras demais aqui"]]; r = " ".join(x[2] for x in D.confere(C)); self.assertIn("parado demais", r); self.assertIn("legenda fora", r)

    def test_som_do_contato(self):
        try: import scipy, soundfile  # noqa
        except ImportError: self.skipTest("sem scipy")
        s = importlib.import_module("som21"); C = {"dur": 2.0, "planos": [{"t": 0, "mundo": "casa", "camera": {"vista": 3, "chega": .1}, "gente": {"a": {"em": [0, 0], "reage": [[.5, 1, 0, 1]]}, "b": {"continua": True}}, "contato": [{"tipo": "abraco", "a": "a", "b": "b", "t": .4}]}]}; o = copy.deepcopy(C)
        n = [f[1] for f in s.automatica(C)[0]]; self.assertIn("pano", n); self.assertIn("pesado", n); self.assertIn("ar_longo", n); self.assertEqual(C, o)

    def test_nada_de_episodio_no_repositorio(self):
        self.assertEqual([f for _, _, F in os.walk(V) for f in F if f.endswith((".json", ".png", ".jpg", ".mp4", ".mp3"))], [])


if __name__ == "__main__": unittest.main()
