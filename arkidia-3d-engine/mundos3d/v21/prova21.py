"""prova21.py SAIDA.json : cenas curtas so para conferir contato e gigantes (nenhuma historia). Quadros bons para olhar: QUADROS"""
import json, sys
g = lambda q, x, z, a=0, **k: dict({"q": q, "em": [x, z], "giro": a}, **k); w = lambda q, em, **k: dict({"q": q, "em": em}, **k)
C = lambda nome, alvo, vista, az=0, el=3, lente=50, **k: dict({"nome": nome, "alvo": alvo, "vista": vista, "ate": vista * .95, "az": az, "az2": az + 3, "el": el, "lente": lente}, **k)
P = []; pl = lambda t, m, c, gente, **k: P.append(dict({"t": t, "mundo": m, "camera": c, "gente": gente}, **k))
def abraco(az, vista=2.6): return C("EMPURRA", [0, 1.05, .8], vista, az)
casal = lambda **k: {"a": w("BETO", [[0, -1.7, .8]], faz=[[0, "solto"], [.30, "esticar_abraco", .2]], sente=[[0, "triste"], [.9, "feliz", .3]], foco=True), "b": g("MAE", .25, .8, -90, faz=[[0, "solto"], [.25, "esticar_abraco", .25]], sente=[[0, "surpreso"], [.7, "feliz", .3]], foco=True)}
pl(0, "casa", abraco(0), casal(), contato=[{"tipo": "abraco", "a": "a", "b": "b", "t": .75}])
pl(2, "casa", abraco(62, 1.9), {"a": {"continua": True, "foco": True}, "b": {"continua": True, "foco": True}}, contato=[{"tipo": "abraco", "a": "a", "b": "b", "t": -1.25}])
pl(3, "mercado", C("EMPURRA", [0, .95, .8], 2.6, 32), {"a": w("BETO", [[0, 0, .3], [1.3, 0, .3], [2.4, .5, 1.6]], giro=0, faz="solto", sente="forca", foco=True, carrega={"peca": "caixa_mudanca", "t": .55, "de": [0, .06, .85], "peso": .9, "esc": .62})})
pl(5.4, "geladeira", C("EMPURRA", [0, 1.1, .8], 2.8, 20), {"a": g("BETO", 0, .8, 90, faz="solto", sente=[[0, "bravo"], [.5, "susto", .05]], foco=True, reage=[[.5, -1, 0, 1.0]]), "b": g("TOMATE", .85, .8, -90, faz=[[0, "solto"]], sente="bravo", foco=True, toca=[[.5, .62, "D", {"quem": "a", "osso": "torso", "de": [.05, .32, .20]}]])})
pl(6.6, "gelo", C("EMPURRA", [0, 1.0, .8], 2.7, 0), {"a": g("BETO_F", -.36, .8, 10, faz="solto", sente="feliz", foco=True, peso=[[0, -1], [.6, 1]]), "b": g("CENOURA_F", .42, .8, -10, faz="solto", sente="feliz", foco=True, toca=[[-1, 9, "D", {"quem": "a", "osso": "maoE", "de": [0, -.05, 0]}]])})
for i, (q, s) in enumerate((("MOCO", "surpreso"), ("MAE", "feliz"), ("GERALDO", "bravo"))):
    pl(7.8 + i, "geladeira", C("EMPURRA", [-1.0, 4.6, 7.4], 17, 180, -4, 24, alvo2=[-1.0, 4.7, 7.8]), {"g": g(q, -2.5, 24, 180, y=-17.5, esc=19, faz="solto", sente=s, olha=[[0, [.5, 1.5, 4]]], firme=False), "beto": g("BETO", .8, 2.7, 0, faz="espanto", sente="susto", olha=[[0, [-2, 8, 20]]], foco=True), "x": g("CENOURA", -1.6, 4.0, 0, faz="maoscabeca12", sente="susto", olha=[[0, [-2, 8, 20]]])}, desfoque=.8)
KITS = ["cidade18", "gigante", "casa20", "aula20", "mercado20", "lixo20", "gelo20", "mesa20", "soltas20"]
CEN = ["S_18_a", "S_18_b", "S_18_c", "S_18_d", "S_18_e", "S_18_f", "S_18_g", "S_18_h", "S_18_i", "S_18_j", "S_18_k", "S_18_l", "S_18_m", "S_18_n", "S_18_rua", "S_18_piso", "S_18_casca", "S_18_teto", "S_18_fundo"]
QUADROS = [15, 24, 45, 75, 100, 107, 115, 140, 155, 176, 179, 184, 210, 225, 245, 275, 305]
if __name__ == "__main__": json.dump({"dur": 10.8, "legendas": [], "som": {}, "porta": [[0, 60]], "kits": KITS, "cenario": CEN, "planos": P}, open(sys.argv[1], "w"))
