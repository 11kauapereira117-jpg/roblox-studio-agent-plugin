"""Filma uma cena: blender -b -P anima2.py -- CENA SAIDA [q0 q1 [passo [escala [amostras]]]]. Cena = cenas2/CENA.py com monta(E) -> dict(dur, quadro(t))."""
import sys, os, time, importlib; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/cenas2"]
from estudio2 import *; a = sys.argv[sys.argv.index("--") + 1:]; cena, sai = a[:2]; r = [float(x) for x in a[2:]]; q0, q1, pas, esc, am = (r + [0, 1e9, 1, 1, 14][len(r):]); DADOS = os.environ.get("M2", "/tmp/m2")
s = comeca(int(720 * esc), int(1280 * esc), int(am)); m = importlib.import_module(cena).monta(DADOS); os.makedirs(sai, exist_ok=True); n = int(round(m["dur"] * 24)); T = time.time(); k = 0
for f in range(int(q0), int(min(q1, n)), int(pas)):
    arq = f"{sai}/{f:05d}.png"
    if os.path.exists(arq) and os.path.getsize(arq) > 1000: continue
    (quadro_vivo(m["quadro"], f / 24) if m.get("vivo") else m["quadro"](f / 24)); tira(arq[:-4] + "_.png"); os.replace(arq[:-4] + "_.png", arq); k += 1
print("FILMOU", k, "quadros", round((time.time() - T) / max(1, k), 2), "s/quadro")
