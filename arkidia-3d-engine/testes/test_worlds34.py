"""V3.4: V3.3 intacta por baixo; corpo, direcao e regua reprovam os defeitos que ja aconteceram."""
import ast, copy, json, os, subprocess, sys, tempfile, unittest
A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mundos3d", "v34")); sys.path.insert(0, A)
import direcao34 as D, regressao34 as R
def ep():
    g = lambda i: {"h": dict(q="H", em=[[0, 0, 0], [2, 1, 0]], perna=1.9, faz="solto", sente="calmo"), "f": D.figurante("conversa", "F", -2, 1, 90, i)}
    N = ["rua_funda", "de_cima", "close", "rasteira", "revela"]; P = [dict(t=i * 1.6, camera=D.cam(n, [0, 1, 0]), gente=g(i)) for i, n in enumerate(N)]; P[0]["limite"] = {"y": 2}
    return dict(dur=8.0, planos=P, regra={"diz": "x", "prova": ["limite", "perna"]}, legendas=[[0, 1, "oi *mundo*"]])
erros = lambda d: " / ".join(m for g, t, m in D.conferir(d) if g == "ERRO")
med = lambda **q: dict(dict(plano=0.0, t=1.0, quem="a", pe=0.0, joelho=0.0, mao=0.0, fundo=9.0, esc=1.0, q=[0, 1, 0]), **q)


class V34(unittest.TestCase):
    def test_sintaxe(self):
        for f in ("gente34", "render34", "corpo34", "direcao34", "regressao34"): ast.parse(open(f"{A}/{f}.py").read())
    def test_monta_por_cima_da_v33(self):
        self.assertIn("../v33/monta.sh", open(A + "/monta.sh").read())
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["bash", A + "/monta.sh", d + "/p"], capture_output=True, text=True); self.assertNotIn("SCRIPT ERROR", r.stdout + r.stderr); self.assertEqual(r.stderr, "")
            a = open(d + "/p/ator.gd").read(); c = open(d + "/p/cena30.gd").read()
            for x in ("func joelhos(", "func vive34(", "func contato34(", "vive34(t)", "salto34(t)"): self.assertIn(x, a)
            for x in ("func limite(", "medir34(agora16)"): self.assertIn(x, c)
    def test_episodio_bom_passa(self): self.assertEqual(erros(ep()), "")
    def test_gancho(self):
        d = ep(); del d["planos"][0]["limite"]; self.assertIn("prova da regra", erros(d))
        d = ep(); d.pop("regra"); self.assertIn('falta "regra"', erros(d))
        d = ep(); d["planos"][0]["gente"]["h"]["em"] = [0, 0]; self.assertIn("ninguem se mexe", erros(d))
        d = ep(); d["planos"][1]["t"] = 3.0; self.assertIn("primeiro corte", erros(d))
    def test_camera(self):
        d = ep(); d["planos"][1]["camera"] = copy.deepcopy(d["planos"][0]["camera"]); self.assertIn("corte sem mudar", erros(d))
        d = ep(); d["mao_camera"] = 1; self.assertIn("tremor", erros(d))
        for p in (d := ep())["planos"]: p["camera"]["nome"] = "EMPURRA"
        self.assertIn("movimentos de camera", erros(d))
    def test_figurante_e_efeito(self):
        d = ep(); d["planos"][2]["gente"]["p"] = dict(q="P", em=[3, 0], faz="solto", sente="calmo"); self.assertIn("parado sem acao: p", erros(d))
        d = ep(); d["planos"][2]["gente"]["z"] = dict(copy.deepcopy(d["planos"][2]["gente"]["f"]), q="Z"); self.assertIn("identico", erros(d))
        d = ep(); d["planos"][1]["fx"] = [{}, {}]; self.assertIn("efeito visual", erros(d))
    def test_base_aprovada_se_refaz(self):
        F = A + "/../../fontes/"
        for f in ("FredokaForte.ttf", "FredokaPredios.ttf", "Anton-Regular.ttf", "OFL-Fredoka.txt"): self.assertTrue(os.path.getsize(F + f))
        self.assertEqual(subprocess.run(["bash", "-n", A + "/biblioteca.sh"]).returncode, 0); b = open(A + "/biblioteca.sh").read(); m = json.load(open(A + "/modelo34.json"))
        for k in m["kits"]: self.assertIn(k[:-2], b)
        self.assertEqual(erros(m), ""); self.assertNotIn("voz", m); self.assertLessEqual(json.load(open(A + "/regua34.json"))["contato"]["pe"], .012)
    def test_nada_do_motor_fora_do_github(self):
        r = subprocess.run(["git", "-C", A, "ls-files", "-o", "--", ":(glob)../v*/*.py", ":(glob)../v*/*.sh", ":(glob)../v*/projeto/*.gd"], capture_output=True, text=True); self.assertEqual(r.stdout, "")      # -o sem filtro: mostra tambem o que esta escondido do git
    def test_reacoes_nunca_iguais(self):
        x = [D.reacao(.3, "bravo", n, "c.cabeca", [0, 1, 0]) for n in range(4)]; self.assertEqual(len({r["faz"][1][1] for r in x}), 4); self.assertEqual(len({r["olha"][1][0] for r in x}), 4)
        for r in x: self.assertLess(r["olha"][1][0], r["sente"][1][0]); self.assertLess(r["sente"][1][0], r["faz"][1][0])      # olho, rosto, corpo
    def test_contato(self):
        self.assertEqual(R.contato([med(), med(quem="b", fundo=.171, q=[1.2, 1, 0])]), [])
        for q, m in ((dict(pe=.03), "pe fora"), (dict(joelho=.036), "joelho fora"), (dict(mao=.1), "mao fora"), (dict(corpo=.05), "corpo fora"), (dict(fundo=.47), "flutuando"), (dict(fundo=.08), "dentro do chao")): self.assertIn(m, " ".join(R.contato([med(**q)])))
        self.assertIn("mesmo lugar", " ".join(R.contato([med(), med(quem="b", q=[.2, 1, 0])]))); self.assertTrue(R.contato([]))
    def test_imagem(self):
        b = dict(brilho=140, contraste=55, cor=100, nitidez=40, detalhe=18, movimento=8); self.assertEqual(R.compara(b, b), []); self.assertIn("cor", R.compara(dict(b, cor=50), b)[0])


if __name__ == "__main__": unittest.main()
