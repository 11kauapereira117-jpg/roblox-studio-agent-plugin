"""Elenco da V2.3 sobre o corpo aprovado: IRMAO (irmaozinho do Beto) e PREFEITO. blender -b -P gente23.py -- SAIDA NOME..."""
import os, sys, json
A23 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A23 + "/../v20"]
import gente20 as G20
from gente20 import *
E.update({"IRMAO": H("F0BE93", "35B0A0", "4A4F6A", "F1EBDD", "5A3527", ["fofa", "capuz", "tufo", "estrela23", "mao"]), "PREFEITO": H("E3BB9A", "3C4A78", "2E3450", "2A2624", "EDEAE2", ["curto", "cartola23", "bigode17", "faixa23", "mao"])})


def veste23(nome, f, por):
    T = TB; tr = barra
    if nome == "cartola23":
        v, F = gira(.36, lambda u: .30 if u < .07 else (.205 + .025 * u), None, Z0 + ch - .02, 40, 28); por((v, F), "2E3450", "pano17", T); a = np.linspace(0, 2 * np.pi, 41); por(tubo([(.216 * np.cos(q), .216 * np.sin(q), Z0 + ch + .055) for q in a], .026, 8)[:2], "E2453A", "pano17", T)
    elif nome == "faixa23":
        for s, y in ((1, FR - .026), (-1, td / 2 + .026)):
            v, F = bloco(.105, .022, .55, zt - .015, .010, 16); v = v.copy(); t = (v[:, 2] - .55) / (zt - .56); v[:, 0] += .19 - .36 * t; v[:, 1] += y; li = np.abs(v[:, 0] - (.19 - .36 * t)) < .03; por((v, F), np.where(li[:, None], hx("FFE27A"), hx("E9A820")), "pano17", tr)
        bolas(por, [((.17, FR - .050, .60), .050)], ["FFE27A"], "m16_metal", 18)
    elif nome == "estrela23":
        a = np.arange(10) * np.pi / 5 + np.pi / 2; r = np.where(np.arange(10) % 2 == 0, .085, .040); P = [(r[i] * np.cos(a[i]), y, .92 + r[i] * np.sin(a[i])) for y in (FR - .055, FR - .030) for i in range(10)]
        por((np.array(P), [tuple(range(10)), tuple(range(10, 20))[::-1]] + [(i, i + 10, (i + 1) % 10 + 10, (i + 1) % 10) for i in range(10)]), "FFD84A", "pano17", tr)
    else: return False
    return True


v20_ = G.veste; G.veste = lambda n, f, por: None if veste23(n, f, por) else v20_(n, f, por)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc=E[n]["cabc"], tcab=G5.ESC, iris="4A2E1A") for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: j["gente"][n]["junta"] = j["junta"]; j["gente"][n]["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; j["gente"][n]["olho"] = E[n]["olho"]; j["gente"][n]["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
