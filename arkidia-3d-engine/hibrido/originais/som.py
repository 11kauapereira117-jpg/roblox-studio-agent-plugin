"""Som automatico do teste: passos no quadro exato em que o pe pousa, objeto trocando de mao, viradas e ambiente. Sons da biblioteca (CC0, ver biblioteca/som/CREDITOS.md).
python som.py ATORES DIRECAO.json saida.wav"""
import glob, json, os, sys
import numpy as np
import soundfile as sf

BIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "biblioteca", "som", "efeitos")
TX = 48000


def ler(n, tom=1.0):
    x, r = sf.read(f"{BIB}/{n}.ogg", dtype="float32", always_2d=True)
    x = x.mean(1)
    t = np.arange(0, len(x), r / TX * tom)
    return np.interp(t, np.arange(len(x)), x).astype("float32")


def trilha(atores, dirc, saida):
    d = json.load(open(dirc))
    fps, E = d["fps"], d["escala"]
    qs = [json.load(open(f)) for f in sorted(glob.glob(atores + "/q_*.json"))]
    n = int(len(qs) / fps * TX)
    y = np.zeros((n, 2), "float32")

    def por(t, nome, ganho, tom=1.0, lado=0.0):
        x = ler(nome, tom)
        pico = np.abs(x).max() or 1
        i = max(0, int(t * TX))
        x = x[: n - i] / pico * ganho
        y[i:i + len(x)] += x[:, None] * np.array([1 - max(0, lado), 1 + min(0, lado)], "float32")

    for nome, g in d.get("ambiente", []):
        x = ler(nome)
        x = np.tile(x, n // len(x) + 1)[:n]
        y += (x / (np.sqrt((x ** 2).mean()) + 1e-6) * g)[:, None]
    sorte, pousos = np.random.default_rng(7), 0
    for a in qs[0]["atores"]:
        for p in ("footF", "footB"):
            h = np.array([-q["atores"][a]["osso"][p][1] for q in qs])
            chao, alto, ult = h.min(), False, -9
            for i, v in enumerate(h):
                if v > chao + .035 / E:
                    alto = True
                elif alto and v < chao + .012 / E and i - ult > 5:
                    vel = abs(qs[i]["atores"][a]["x"] - qs[i - 1]["atores"][a]["x"]) * E * fps
                    por(i / fps, "passo_chao", .20 + .16 * min(vel / 2, 1), sorte.uniform(.9, 1.12))
                    alto, ult, pousos = False, i, pousos + 1
    for o in qs[0]["objetos"]:
        dono = [q["objetos"][o]["dono"] for q in qs]
        for i in range(1, len(dono)):
            if dono[i] != dono[i - 1] and dono[i]:
                por(i / fps, "metal", .34, 1.25)
    for t, nome, g, *tom in d.get("sons", []):
        por(t, nome, g, *tom)
    y *= min(1.0, .89 / max(np.abs(y).max(), 1e-6))
    k = int(.25 * TX)
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    sf.write(saida, y, TX)
    print("SOM", pousos, "passos, pico", round(float(np.abs(y).max()), 2))


if __name__ == "__main__":
    trilha(*sys.argv[1:4])
