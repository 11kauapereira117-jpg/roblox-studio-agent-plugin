"""Teste automatico do padrao 3.5: python3 testa35.py [aprova]. Confere pacote, elenco, erros, pe no chao, trancos e aparencia contra as fotos aprovadas (padrao35.jpg). 'aprova' grava novas fotos: so depois do sim do dono."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import prod as p
if os.path.abspath(sys.executable) != os.path.abspath(p.L["py"]) and not os.environ.get("PROD"): os.environ["PROD"] = "1"; os.execv(p.L["py"], [p.L["py"], *sys.argv])
import cv2, numpy as np
P = p.L["trab"] + "/_teste35"; X = []; REF = p.AQ + "/padrao35.jpg"; Q = [5, 20, 50, 75, 95, 115, 135, 160]
if not os.path.exists(P + "/estado.json"): p.novo(P)
r = subprocess.run(["sha256sum", "--quiet", "-c", p.AQ + "/padrao35.sha256"], cwd=p.L["lib"] + "/..", capture_output=True, text=True); r.returncode and X.append("pacote 3.5 incompleto: rodar instalar.sh"); p.pacote35() or X.append("modelos mudaram e o pacote nao: rodar guarda35.sh")
subprocess.run([sys.executable, p.V35 + "/camera35.py"], check=True)
subprocess.run([sys.executable, p.V35 + "/exemplo35.py", P + "/ep.json"], check=True); p.elenco(P) and X.append("elenco"); p.mede(P) and X.append("motor com erro"); X += [f"plano {s[1]} {s[3]}" for s in p.ler(P + "/estado.json")["sinais"] if s[0] == "contato"]
O, er = p.folha(P, "foto", "270x480", Q, P + "/motor.json"); X += er[:3]; I = [cv2.imread(f"{O}/q_{q:04d}.png") for q in Q]
if any(i is None for i in I): X.append("quadro sem desenho")
else:
    F = np.hstack(I); X += [f"quadro {q} escuro ou liso" for q, i in zip(Q, I) if i.mean() < 32 or i.std() < 12]; cv2.imwrite(P + "/foto.jpg", F, [1, 88])
    if "aprova" in sys.argv: cv2.imwrite(REF, F, [1, 88])
    R = cv2.imread(REF); d = [float(np.abs(cv2.blur(F, (5, 5)).astype(float) - cv2.blur(R, (5, 5)))[:, i * 270:(i + 1) * 270].mean()) for i in range(len(Q))] if R is not None and R.shape == F.shape else [99]
    print("diferenca para a foto aprovada:", " ".join(f"{x:.1f}" for x in d), "(limite 4)"); X += ["aparencia mudou"] * (max(d) > 4)
print("PADRAO 3.5 OK" if not X else "REPROVADO: " + "; ".join(X)); sys.exit(bool(X))
