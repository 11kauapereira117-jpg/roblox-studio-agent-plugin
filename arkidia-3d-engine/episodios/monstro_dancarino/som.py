"""Plano de som e efeitos do episodio: o automatico, sem escurecer a festa.  python3 som.py PASTA_DA_OBRA roteiro.json  (depois de voz.py)"""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RAIZ + "/producao")
import pos

rot, t = json.load(open(sys.argv[2])), json.load(open(sys.argv[1] + "/tempo.json"))
rot.pop("pos", None)
p = pos.planejar(rot, t, json.load(open(RAIZ + "/perfis/" + rot["perfil"] + ".json")))
ini = {q["id"]: q["inicio"] for q in t["planos"]}
p["efeitos"] = [e for e in p["efeitos"] if e["efeito"] != "escurece" and (e["efeito"] != "suspense" or e["plano"] in ("k3", "o1"))]
p["sons"] = [[a, {"ar_longo": "ar_rapido"}.get(n, n), g, d] for a, n, g, d in p["sons"]]
p["silencios"] = [s for s in p["silencios"] if s[0] > ini["m4"]]
for quando, forca in ((ini["m4"] + .27, .35), (ini["q1"] + 1.13, .6), (ini["v3"] + .70, .6)):
    p["efeitos"].append(dict(efeito="tremor", t=round(quando, 3), d=.35, f=forca, plano=max((q for q in ini if ini[q] <= quando), key=ini.get)))
rot["pos"] = p
json.dump(rot, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
