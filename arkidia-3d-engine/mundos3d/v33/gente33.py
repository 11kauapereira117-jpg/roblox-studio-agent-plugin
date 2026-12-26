"""PADRAO OFICIAL V3.3: bonecos blocados do "Desenho vira realidade" (gente24/25/29, malha intacta) com a simplicidade da "Cidade da pia" (olho de pontinho e tecido liso, ator32/ator31).
Ombro 10% mais estreito e so. Pessoa nova = uma linha em E com pecas que ja existem. blender -b -P gente33.py -- SAIDA NOME..."""
import os, sys, json
A33 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A33 + "/../v%d" % i for i in (29, 28, 27, 26, 25, 24, 23)]
import gente29 as G29
from gente29 import *
from gente24 import P_, H, bloco, FR, FC, zt
from gente24 import *
KX = .9235                                                                  # medido: MIGUEL original 1,724 de ombro a ombro; aqui 1,551 (-10%)
E.update({"TEO": H("E3A97E", "CF5A3C", "3A4766", "EFE9DC", "3B241B", ["espetado24", "casaco33:F1E8D6", "mao"]),
          "CAMILA": H("9A6243", "3F6C9A", "6E2F46", "E9C46A", "2A1B18", ["coque17", "casaco33:E9B44C", "brinco24", "mao"]),
          "DUDU": P_("CF9468", "6F9A5C", "B49A6C", "3C3440", "8A5A30", ["curta24:5C834B", "polo24", "bermudao25:B49A6C", "curto", "oculos24", "mao"]),
          "BRUNA": P_("EDBE98", "D9708C", "3E5476", "F1E8D6", "B8803A", ["curta24:BF5A76", "longo17", "mao"]),
          "NAMORADO": H("C08A62", "57508A", "8C7B5E", "2E2A34", "1E1614", ["curto", "social25:C8443A", "mao"])})
def roupa(n, casaco, calca, sapato, *tira_poe, tira=()):                       # mesma pessoa, outra roupa
    f = dict(E[n], casaco=casaco, calca=calca, sapato=sapato); f.pop("manga", None); f["x"] = [x for x in f["x"] if x.split(":")[0] not in ("casaco33", "curta24", "polo24", "bermudao25", "social25", "raio24", "sofa25", *tira)] + list(tira_poe); return f
E.update({"JULIA": P_("E6B48C", "E8C35A", "4C6A86", "F1E8D6", "5A2A22", ["curta24:D0A83E", "longo17", "brinco24", "mao"]), "PORTEIRO": E["MOTORISTA"]})
E.update({"TEO_F": roupa("TEO", "4A66A8", "3C5288", "1E2230", "social25:C8443A"), "DUDU_F": roupa("DUDU", "F1E8D6", "7A6250", "2E2622", "social25:4F8A5A"),
          "JULIA_F": roupa("JULIA", "4FA79A", "3F8A80", "F1E8D6", "colar24"), "CAMILA_F": roupa("CAMILA", "8E3450", "742A42", "E9C46A", "colar24"), "BRUNA_F": roupa("BRUNA", "B0527E", "8E3F66", "F1E8D6", "colar24"),
          "X1_F": roupa("ALUNO2", "3E4A72", "2E3654", "22252E", "social25:E0A03A"), "X2_F": roupa("ALUNA1", "C8745A", "A85C48", "F1E8D6", "colar24"), "X3_F": roupa("MIGUEL", "5A6A5C", "3A443C", "22252E", "social25:8A3A4A"), "X4_F": roupa("ALUNA3", "7A62A0", "624E84", "F1E8D6")})
_v33 = G.veste
def veste33(nome, f, por):
    q = nome.split(":")
    if q[0] != "casaco33": return _v33(nome, f, por)
    por(bloco(.150, .022, .640, zt - .004, .008, 5, (0, FR - .010)), q[1], "pano17", barra)          # camiseta aparecendo entre as abas; gola em duas chapas
    for s in (1, -1): v, F = bloco(.062, .034, zt - .150, zt - .002, .012, 4, (s * .098, FR - .018)); por((v, F), np.clip(hx(f["casaco"]) * .84, 0, 1), "pano17", barra)
G.veste = veste33
_a33 = K.ator
def ator33(n, f, d=1.0):
    S = _a33(n, f, d); cb = K.OSSOS.index("cabeca")
    for q in S:
        v = np.array(q[0], float); h = np.asarray(q[4])[:, cb]; v[:, 0] *= KX * (1 - h) + h; q[0] = v
        if isinstance(q[3], str): q[3] = {"pano17": "pano31", "m16_cabelo": "cabelo31"}.get(q[3], q[3])
    if n in ("MIGUEL", "TEO"): print("OMBRO", n, round(max(float(np.abs(q[0][:, 0]).max()) for q in S) * 2, 3))
    return S
K.ator = ator33
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; K.limpar(); G5.medidas(); os.makedirs(a[0], exist_ok=True); K.G.CAB = 1.0
    K.exportar(a[0], {n: dict(pele=E[n]["pele"], cabc=E[n]["cabc"], tcab=G5.ESC, iris="4A2E1A") for n in a[1:]}, lambda n: 1.0); j = json.load(open(a[0] + "/atores.json"))
    for n in a[1:]: g = j["gente"][n]; g["junta"] = {k: [v[0] * KX, *v[1:]] for k, v in j["junta"].items()}; g["rosto"] = [3.0, 0.0, .2, .82, M["topo"] - .004]; g["olho"] = E[n]["olho"]; g["curativo"] = 0
    json.dump(j, open(a[0] + "/atores.json", "w"))
