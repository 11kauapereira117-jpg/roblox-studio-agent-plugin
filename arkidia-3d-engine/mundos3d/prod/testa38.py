"""Teste da agua, dos materiais molhados e dos DOIS formatos: python3 testa38.py [aprova]. Monta o exemplo aprovado em shorts e youtube, confere, mede pe e trancos e compara com as fotos aprovadas (padrao38_*.jpg). 'aprova' grava novas fotos: so depois do sim do dono."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import prod as p
if os.path.abspath(sys.executable) != os.path.abspath(p.L["py"]) and not os.environ.get("PROD"): os.environ["PROD"] = "1"; os.execv(p.L["py"], [p.L["py"], *sys.argv])
import cv2, numpy as np
X = []; Q = [20, 72, 98, 130, 146, 196, 230, 256]
for fm, tam in (("shorts", (1080, 1920)), ("youtube", (1920, 1080))):
    P = f"{p.L['trab']}/_teste38_{fm}"; REF = f"{p.AQ}/padrao38_{fm}.jpg"
    if not os.path.exists(P + "/estado.json"): p.novo(P)
    subprocess.run([sys.executable, p.V35 + "/exemplo38.py", P + "/ep.json", fm], check=True); d, f = p.limpo(P); w, h = p.menor(d, 270)
    if p.formato(d) != tam: X.append(f"{fm}: tamanho {p.formato(d)}")
    p.confere(P) and X.append(fm + ": confere"); p.elenco(P) and X.append(fm + ": elenco")
    if fm == "shorts": p.mede(P) and X.append("motor com erro"); X += [f"plano {s[1]} {s[3]}" for s in p.ler(P + "/estado.json")["sinais"] if s[0] == "contato"]      # a acao e a mesma nos dois: medir uma vez
    O, er = p.folha(P, "foto", f"{w}x{h}", Q, f); X += er[:3]; I = [cv2.imread(f"{O}/q_{q:04d}.png") for q in Q]
    if any(i is None or i.shape[:2] != (h, w) for i in I): X.append(fm + ": quadro sem desenho ou em outro tamanho"); continue
    A = np.hstack(I); X += [f"{fm}: quadro {q} escuro ou liso" for q, i in zip(Q, I) if i.mean() < 32 or i.std() < 12]; cv2.imwrite(P + "/foto.jpg", A, [1, 88])
    if "aprova" in sys.argv: cv2.imwrite(REF, A, [1, 88])
    R = cv2.imread(REF); D = [float(np.abs(cv2.blur(A, (5, 5)).astype(float) - cv2.blur(R, (5, 5)))[:, i * w:(i + 1) * w].mean()) for i in range(len(Q))] if R is not None and R.shape == A.shape else [99]
    print(fm, "diferenca para a foto aprovada:", " ".join(f"{x:.1f}" for x in D), "(limite 4)"); X += [fm + ": aparencia mudou"] * (max(D) > 4)
print("AGUA E FORMATOS OK" if not X else "REPROVADO: " + "; ".join(X)); sys.exit(bool(X))
