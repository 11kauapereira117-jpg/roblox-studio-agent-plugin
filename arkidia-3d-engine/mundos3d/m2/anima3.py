"""Filma uma cena: blender -b -P anima2.py -- CENA SAIDA [q0 q1 [passo [escala [amostras]]]]. Cena = cenas2/CENA.py com monta(E) -> dict(dur, quadro(t))."""
import sys, os, time, importlib; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ + "/cenas2"]
from estudio2 import *; a = sys.argv[sys.argv.index("--") + 1:]; cena, sai = a[:2]; r = [float(x) for x in a[2:]]; q0, q1, pas, esc, am = (r + [0, 1e9, 1, 1, 14][len(r):]); DADOS = os.environ.get("M2", "/tmp/m2")
import estudio2, corpo2; AC = [q for q in (AQ + "/cenas2/" + cena + ".py", AQ + "/" + cena + ".py") if os.path.exists(q)]
if not (AC and "VISUAL_ANTIGO" in open(AC[0]).read()): estudio2.CINE[0] = True; corpo2.PREGA[0] = 0                 # visual liso e vivo: tem de ligar ANTES dos materiais
s = comeca(int(720 * esc), int(1280 * esc), int(am)); m = importlib.import_module(cena).monta(DADOS); RAP = os.environ.get('MODO') == 'rapido'; os.makedirs(sai, exist_ok=True); n = int(round(m["dur"] * 24)); T = time.time(); k = 0
if RAP: import leve4; leve4.liga(s)
MAC = os.environ.get('MODO') == 'macio'
if MAC: import macio6; macio6.liga(s)
QS = os.environ['QS']
if QS == 'auto':                                                             # quadros do proprio bloco (cena com planos)
    a_ = [p["a"] for p in m["planos"]] + [sys.modules[cena].TERMINO]; ms = os.environ.get("QSM", "todos"); ks = dict(meio=(.55,), tres=(.08, .5, .9), seis=(.03, .2, .4, .6, .8, .97)).get(ms); N0, N1 = int(round(a_[0] * 24)), int(round(a_[-1] * 24)); pt = os.environ.get("PARTE", "0 1").split()
    QS = " ".join(str(int(round(x * 24 + (y - x) * 24 * k))) for x, y in zip(a_, a_[1:]) for k in ks) if ks else " ".join(map(str, range(N0 + int(pt[0]), N1, int(pt[1])))) if ms == "todos" else " ".join(q for q in ms.split() if N0 <= int(q) < N1)
    if ks: QS = " ".join(QS.split()[int(pt[0])::int(pt[1])])
for f in map(int, QS.split()):
    if os.path.exists(f'{sai}/{f:05d}.png'): continue
    arq = f"{sai}/{f:05d}.png"
    (quadro_vivo(m["quadro"], f / 24) if m.get("vivo") and not RAP and not MAC else m["quadro"](f / 24)); tira(arq[:-4] + "_.png"); os.replace(arq[:-4] + "_.png", arq); k += 1
print("FILMOU", k, "quadros", round((time.time() - T) / max(1, k), 2), "s/quadro")
