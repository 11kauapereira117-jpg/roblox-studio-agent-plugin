"""Tabela de cor que aproxima o Godot do Blender: calibrar_cor.py saida.json godot1.png blender1.png [godot2 blender2 ...] --teste godot blender

Regressao suave de 2o grau (nao decora pixels), avaliada numa grade 17x17x17 lida por principal.gd."""
import json
import subprocess
import sys

import numpy as np

W, H, N = 90, 160, 17


def ler(arq):
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", arq, "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H * W, 3) / 255


def base(c):
    r, g, b = c.T
    return np.stack([np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, r * b, g * b], 1)


def ajustar(x, y, lam=3.0):
    B, alvo = base(x), y - x
    p = np.ones(len(x))
    for _ in range(8):                      # pesos robustos: sombra ou borda fora do lugar nao manda na cor
        P = B * p[:, None]
        k = np.linalg.solve(B.T @ P + lam * np.eye(10), P.T @ alvo)
        p = 1 / (1 + (np.linalg.norm(alvo - B @ k, axis=1) / .06) ** 2)
    return k


def main():
    a = sys.argv[1:]
    t = a.index("--teste")
    pares, teste = a[1:t], a[t + 1:]
    x, y = (np.concatenate([ler(p) for p in pares[i::2]]) for i in (0, 1))
    k = ajustar(x, y)

    def erro(g, b):
        g, b = ler(g), ler(b)
        return abs(g - b).mean() * 255, abs(np.clip(g + base(g) @ k, 0, 1) - b).mean() * 255
    for i in range(0, len(teste), 2):
        print("[ARKIDIA] erro medio por canal (0 a 255) em quadro nao usado no ajuste: antes %.1f, depois %.1f" % erro(teste[i], teste[i + 1]))
    e = np.linspace(0, 1, N)
    b, g, r = np.meshgrid(e, e, e, indexing="ij")
    c = np.stack([r, g, b], -1).reshape(-1, 3)
    s = np.clip(c + base(c) @ k, 0, 1)
    json.dump(dict(lado=N, rgb=[round(float(v), 4) for v in s.ravel()]), open(a[0], "w"))


main()
