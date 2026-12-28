# planos_medidos.py PASTA LETRAS : copia cada teste ATUAL trocando so o cenario e a lista de pontos, para o mede35.py medir o que foi rendido
import json, sys
P = [["peE"], ["peD"], ["torso"], ["cabeca"], ["maoE"], ["maoD"]]
for k in sys.argv[2]:
    c = json.load(open(f"{sys.argv[1]}/{k}35.json"))
    for p in c["planos"]:
        if "gente" in p: q = next(iter(p["gente"])); p["mede"] = [["T" if "T" in p["gente"] else q, o[0], [0, 0, 0]] for o in P]
    json.dump(c, open(f"{sys.argv[1]}/{k}35m.json", "w"))
