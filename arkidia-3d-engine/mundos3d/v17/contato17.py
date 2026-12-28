"""contato17.py CENAS.json VIDEO SAIDA.jpg [colunas] : 3 quadros de cada plano (comeco, meio, fim), com o tempo escrito. E a unica imagem de conferencia da etapa."""
import json, sys
import cv2, numpy as np
C = json.load(open(sys.argv[1])); k = cv2.VideoCapture(sys.argv[2]); F = []; n = int(sys.argv[4]) if len(sys.argv) > 4 else 6; t = [round(p["t"] * 30) for p in C["planos"]] + [round(C["dur"] * 30)]; Q = [q for a, b in zip(t, t[1:]) for q in (a + 3, (a + b) // 2, b - 3)]; i = 0; I = []
while True:
    ok, x = k.read()
    if not ok: break
    if i in Q: x = cv2.resize(x, (405, 720), interpolation=cv2.INTER_AREA); [cv2.putText(x, f"{i / 30:.1f}s", (10, 34), 0, .85, c, e, 16) for c, e in (((0, 0, 0), 6), ((255, 255, 255), 2))]; I.append(x)
    i += 1
while len(I) % n: I.append(np.full_like(I[0], 24))
cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[j:j + n]) for j in range(0, len(I), n)]), [1, 90])
