"""junta_atores.py SAIDA PASTA... : junta exportacoes feitas em paralelo num atores.bin/json so"""
import json, sys
b, J = b"", None
for p in sys.argv[2:]:
    j = json.load(open(p + "/atores.json")); d = open(p + "/atores.bin", "rb").read()
    for g in j["gente"].values():
        for s in g["sup"]:
            for k in ("v", "no", "c", "uv", "uv2", "b", "w", "ix"): s[k] += len(b)
    b += d
    if J: J["gente"].update(j["gente"])
    else: J = j
open(sys.argv[1] + "/atores.bin", "wb").write(b); json.dump(J, open(sys.argv[1] + "/atores.json", "w"))
