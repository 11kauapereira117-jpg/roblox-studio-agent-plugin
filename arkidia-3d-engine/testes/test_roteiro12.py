"""O diretor de roteiro do WORLDS 3D cobra as regras: o exemplo passa e cada estrago e recusado."""
import copy, json, os, sys, unittest
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/mundos3d/v12"
sys.path.insert(0, V)
import roteiro12 as R  # noqa: E402

BOM = json.load(open(V + "/exemplo/coxinha.json"))
cor = lambda P, i: next(k for c in P["cenas"] for k in c["cortes"] if k["id"] == i)


class Roteiro(unittest.TestCase):
    def erros(self, f=None):
        P = copy.deepcopy(BOM)
        if f: f(P)
        return " | ".join(m for _, m in R.Plano(P).conferir()[0])

    def test_exemplo_passa(self):
        self.assertEqual(self.erros(), "")

    def test_cada_regra_recusa(self):
        def fala(i, t): return lambda P: cor(P, i)["fala"][0].update(texto=t)
        casos = {
            "resumo": (fala("a4", "Dois anos depois, nada."), "resumo"),
            "sem crise": (lambda P: P.pop("crise"), "crise unica"),
            "e depois": (lambda P: P["cenas"][1].update(elo="e depois"), "nascer da anterior"),
            "tensao cai": (lambda P: P["cenas"][1].update(tensao=1), "tensao"),
            "regra tarde": (lambda P: P["regra"].update(corte="b7"), "1o ato"),
            "pista cedo": (lambda P: P["pista"].update(paga="b4"), "paga cedo"),
            "pista some": (lambda P: cor(P, "a2").update(mostra=[]), "nao aparece"),
            "sem eco": (lambda P: (fala("d6", "Tchau!")(P), cor(P, "d6").update(mostra=[])), "nao repete nada"),
            "secundario mudo": (lambda P: [k.pop("fala") for c in P["cenas"] for k in c["cortes"] if k.get("fala") and k["fala"][0]["quem"] == "NANDO"], "secundario"),
            "roupa": (lambda P: cor(P, "b1")["atores"]["TEL"].update(veste="terno"), "visual"),
            "sem funcao": (lambda P: cor(P, "b1").update(funcao="bonito"), "uma das quatro"),
            "troca de lado": (lambda P: P["cenas"][1]["cortes"][3]["atores"]["TEL"]["vai"].update(para=[2.0, -.5]), "trocam de lado|mudou de lugar"),
            "teleporte": (lambda P: P["cenas"][2]["mapa"]["pos"].update(TEL=[-3, 4]), "mudou de lugar"),
            "sem ameaca": (lambda P: P["cenas"][0]["mapa"].pop("ameaca"), "ameaca"),
            "quebra sem motivo": (lambda P: cor(P, "b6").update(quebra_eixo="sim"), "motivo"),
            "parado falando": (lambda P: (cor(P, "a3").pop("move"), cor(P, "a3")["atores"]["NANDO"].pop("faz")), "parado falando"),
            "mesmo plano": (lambda P: [cor(P, i).update(plano="medio") for i in ("b6", "b7", "b8")], "tres cortes"),
            "sem intencao": (lambda P: cor(P, "a3")["fala"][0].pop("intencao"), "intencao"),
            "sem gancho": (lambda P: cor(P, "b2").pop("som"), "gancho"),
            "sem ligacao": (lambda P: cor(P, "b2").pop("liga"), "ligacao"),
            "olhar falso": (lambda P: cor(P, "c1")["atores"]["TEL"].update(olha="NANDO") or cor(P, "c1")["atores"]["NANDO"].update(olha="TEL"), "ninguem olha"),
            "curto": (lambda P: P["cenas"][1]["cortes"].__delitem__(slice(4, 9)), "60 a 120"),
            "gesto": (lambda P: cor(P, "a4")["atores"]["TEL"].update(faz="levitar"), "nao existe"),
        }
        for n, (f, esperado) in casos.items():
            with self.subTest(n): self.assertRegex(self.erros(f), esperado)

    def test_quebra_de_eixo_vira_a_camera(self):
        a, b = R.Plano(copy.deepcopy(BOM)), copy.deepcopy(BOM); cor(b, "b8")["quebra_eixo"] = "Nando abandona Tel e o mundo dele vira"; b = R.Plano(b)
        x, y = a.por["b8"], b.por["b8"]; l = lambda p, k: p.tela(k, "TEL", k["t0"])[0] - p.tela(k, "NANDO", k["t0"])[0]
        self.assertLess(l(a, x), 0); self.assertGreater(l(b, y), 0)

    def test_fichas_tem_os_seis_campos(self):
        f = R.Plano(copy.deepcopy(BOM)).fichas(); n = sum(len(c["cortes"]) for c in BOM["cenas"])
        for q in ("Beat/Funcao", "Mapa Espacial", "Enquadramento & Movimento", "Acao/Reacao", "Fala/Audio", "Ligacao com o Proximo Corte"): self.assertEqual(f.count(f"- **{q}:**"), n)


if __name__ == "__main__":
    unittest.main()
