"""V2.0: o que nao pode quebrar em silencio."""
import json, os, re, sys, unittest
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d")

def ler(p):
    with open(os.path.join(RAIZ, p), encoding="utf-8") as f: return f.read()


class V20(unittest.TestCase):
    def test_camada_por_cima_da_v18(self):
        m = ler("v20/monta.sh"); self.assertIn("../v18/monta.sh", m); self.assertIn('extends "res://palco18.gd"', ler("v20/projeto/palco20.gd")); self.assertIn('extends "res://base20.gd"', ler("v20/projeto/cena20.gd"))

    def test_troca_do_ator_ainda_encaixa(self):
        a = ler("v13/projeto/ator.gd")
        for l in re.findall(r'^troca\("(.+?)", "', ler("v20/ator20.py"), re.M): self.assertEqual(a.count(l.encode().decode("unicode_escape")), 1, l)

    def test_mundos_tem_cenario_no_kit(self):
        k = ler("v20/kit20.py"); g = ler("v20/projeto/palco20.gd"); b = g[g.index("const MUNDOS"):g.index("var mundo ")]
        for s in set(re.findall(r'"(S_20_\w+)"', b)): self.assertIn(s, k)

    def test_material_usado_existe(self):
        usados = set(re.findall(r"m20_\w+", ler("v20/kit20.py") + ler("v20/gente20.py"))); self.assertTrue(usados <= set(re.findall(r'"(m20_\w+)":', ler("v20/projeto/materiais20.gd"))))

    def test_som_automatico(self):
        try: import scipy, soundfile  # noqa
        except ImportError: self.skipTest("sem scipy")
        sys.path.insert(0, os.path.join(RAIZ, "v20")); import som20
        P = [{"t": 0, "mundo": "gelo", "gente": {"a": {"em": [[0, 0, 0], [1, 0, 4]], "foco": True}}, "camera": {"vista": 4}, "fx": [{"nome": "estouro", "t": .5}]}, {"t": 1.5, "gente": {}, "camera": {"vista": 9}, "mao": {"chaves": [[0, 0, 9, 0], [.5, 0, 2, 0]], "leva": {"quem": "a", "t": .6}}}]
        F, A = som20.automatica({"dur": 3, "planos": P}); n = [f[1] for f in F]
        self.assertGreaterEqual(n.count("passo_neve"), 4); self.assertIn("gelo_trinca", n); self.assertIn("plop_grave", n); self.assertIn("ar_longo", n); self.assertEqual({a[0] for a in A if a[2] == 0}, {"vento_frio", "murmurio"})

    def test_musica_nova_com_licenca(self):
        c = json.loads(ler("trilha/catalogo.json"))
        for k in ("congelador_valsa", "emocao_piano", "climax_reacao"): self.assertIn(c[k]["licenca"], ("CC0", "CC-BY 4.0")); self.assertTrue(os.path.exists(os.path.join(RAIZ, "trilha", k + ".ogg")))

    def test_nada_de_episodio_no_repositorio(self):
        self.assertEqual([f for _, _, F in os.walk(os.path.join(RAIZ, "v20")) for f in F if f.endswith((".json", ".png", ".mp4", ".mp3"))], [])


if __name__ == "__main__": unittest.main()
