"""ganchos21.py SAIDA.json : os 5 modelos de abertura em mundos e luzes diferentes, sem historia. Serve de amostra e de teste do diretor21."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diretor21 as D, prova21
MODELOS = [("gigante_aparece", "geladeira"), ("regra_no_corpo", "mercado"), ("queda_no_mundo", "gelo"), ("contagem", "casa"), ("mundo_errado", "geladeira")]
def monta():
    P = []; t = 0.0
    for m, mundo in MODELOS:
        gelo = mundo == "gelo"; q = ("CENOURA_F", "CENOURA_F", "CENOURA_F") if gelo else ("CENOURA", "TOMATE", "MAE")
        L = D.gancho(m, mundo, "BETO_F" if gelo else "BETO", q, {"acontece": .5}, t); P += L; t = round(L[-1]["t"] + 1.6, 3)
    return {"dur": t, "legendas": [], "som": {}, "porta": [[0, 60]], "kits": prova21.KITS, "cenario": prova21.CEN, "planos": P}
if __name__ == "__main__":
    C = monta(); json.dump(C, open(sys.argv[1], "w")); [print(a) for a in D.confere(C)]
    print("QUADROS", ",".join(str(round((p["t"] + .75) * 30)) for p in C["planos"]))
