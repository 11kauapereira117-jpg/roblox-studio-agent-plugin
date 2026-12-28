"""CAMERA DIRIGIDA do padrao 3.5 (candidata). from camera35 import *
Toda viagem tem hora e motivo: mov(quando, dur, "porque", ...). Sem acontecimento, a camera fica quieta (so respira). Nada de tremor."""
import math
TAM = dict(mundo=4.6, aberto=3.0, medio=2.0, close=1.15, detalhe=.62)          # metros de cima a baixo no alvo
def _v(x): return TAM.get(x, x)
class Fala:
    """Tempo das palavras: F = Fala(palavras, inicio_do_plano); F("mãe") = segundo, dentro do plano, em que ela comeca. n = qual das repeticoes a partir do inicio; fim=True = quando termina."""
    def __init__(s, palavras, t0=0.0): s.w, s.t0 = palavras, t0
    def em(s, t0): return Fala(s.w, t0)
    def __call__(s, p, n=1, mais=0.0, fim=False):
        lim = lambda x: x.lower().strip(" .,:;!?—"); r = [w for w in s.w if lim(w[0]) == lim(p) and w[2] > s.t0]; assert len(r) >= n, f"palavra '{p}' nao aparece depois de {s.t0:.2f} s"
        return round(r[n - 1][2 if fim else 1] - s.t0 + mais, 3)
def segue(quem, y=1.15, atraso=.04, frente=.24, de=(0, 0, 0), macio=.30): return dict(segue=quem, y=y, atraso=atraso, macio=macio, frente=frente, de=list(de))      # alvo que acompanha quem anda, com espaco na frente dele
def mov(quando, dur, porque, **muda):
    """quando = instante do acontecimento. A viagem COMECA um pouco antes para o quadro ja estar chegando nele."""
    assert porque and muda, "movimento de camera sem motivo ou sem mudanca"; muda = {k: _v(v) if k == "vista" else list(v) if isinstance(v, tuple) else v for k, v in muda.items()}
    return [round(max(0.0, quando - dur * .38), 3), dur, muda, porque]
def foca(quando, alvo, dur=.45): return [round(max(0.0, quando - dur * .4), 3), alvo, dur]         # troca de foco
def dirige(alvo, vista, az=0, el=2, lente=35, movs=(), foco=None, faixa=None, sobe=0.0, impacto=None, **x):
    e = dict(alvo=list(alvo) if isinstance(alvo, tuple) else alvo, vista=_v(vista), az=az, el=el, lente=lente, sobe=sobe); M = sorted(movs, key=lambda m: m[0]); f = dict(e)
    for m in M: f.update(m[2])
    fixo_ = lambda a: a if isinstance(a, list) and not isinstance(a[0], list) else a[0][1:] if isinstance(a, list) else [0, a.get("y", 1.15), 0] if isinstance(a, dict) else [0, 1.3, 0]
    c = dict(nome="DIRIGE", enq=e, movs=M, alvo=fixo_(e["alvo"]), vista=e["vista"], ate=f["vista"], az=az, az2=f["az"], el=el, lente=lente, **x)          # alvo/vista/az de fora: so para as conferencias antigas
    assert not foco or all(f for f in foco), "foco vazio"
    if foco: c["foco35"] = [q if isinstance(q, list) and len(q) == 3 and not isinstance(q[1], (int, float)) else [0, q, 0] for q in foco]
    if faixa: c["faixa35"] = faixa
    if impacto: c["impacto"] = impacto
    return c
def ombro(de, para, y_para=1.35, lado=1, lente=50, atras=.90, afasta=.80, el=5, mostra=.08, **q):
    """Por cima do ombro de quem esta em `de` [x,z], olhando o rosto de quem esta em `para` [x,z]. lado 1/-1 = ombro direito/esquerdo na tela; a cabeca quadrada e larga, por isso a camera fica bem para fora (medidas para 1,2 a 1,5 m entre os dois); manter o MESMO lado da conversa nos dois sentidos (linha de 180 graus: inverter `lado` no contraplano)."""
    dx, dz = de[0] - para[0], de[1] - para[1]; L = math.hypot(dx, dz) + 1e-6; ux, uz = dx / L, dz / L; px, pz = uz * lado, -ux * lado; cx, cz = de[0] + ux * atras + px * afasta, de[1] + uz * atras + pz * afasta
    ax, az_ = para[0] - px * mostra, para[1] - pz * mostra; D = math.hypot(cx - ax, cz - az_); fov = {24: 73.7, 35: 54.4, 50: 39.6, 70: 28.8}[lente]
    q.setdefault("foco", [[0, [para[0], y_para, para[1]], 0]]); q.setdefault("vista", round(2 * D * math.tan(math.radians(fov) / 2), 3))
    return dirige([round(ax, 3), y_para, round(az_, 3)], az=round(math.degrees(math.atan2(cx - ax, cz - az_)), 2), el=el, lente=lente, **q)
# ---------- conferencia do episodio inteiro: avisa, nunca obriga a cortar
def tamanho(v): return "mundo" if v > 3.7 else "aberto" if v > 2.45 else "medio" if v > 1.5 else "close" if v > .85 else "detalhe"
def _acoes(p, du):
    c = p["camera"]; M = [m[0] for m in c.get("movs", [])] + [f[0] for f in c.get("foco35", [])[1:]] + [i[0] for i in c.get("impacto") or []]
    for g in p.get("gente", {}).values():
        for k in ("sente", "olha", "toca"):
            if isinstance(g.get(k), list) and g[k] and isinstance(g[k][0], list): M += [q[0] for q in g[k] if isinstance(q[0], (int, float))]
    return sorted(m for m in M if .05 < m < du)
def ritmo(d, bloco=14.0):
    P = d["planos"]; T = [p["t"] for p in P] + [d["dur"]]; A = []; forca = []
    for i, p in enumerate(P):
        c = p["camera"]; du = T[i + 1] - T[i]; v, a = c["vista"], c.get("ate") or c["vista"]
        M = [0.0] + _acoes(p, du) + [du]; vazio = max(b - x for x, b in zip(M, M[1:]))
        if vazio > 2.6 and not p.get("respiro"): A.append((T[i], f"plano {i}: {vazio:.1f} s sem acontecimento (acao, olhar, foco ou camera); se for pausa de emocao, marcar respiro=1"))
        forca.append(c["nome"] in ("REVELA", "RASTEIRA", "ORBITA", "DE_CIMA") or abs(math.log(a / v)) > .22 or abs(c.get("az2", c.get("az", 0)) - c.get("az", 0)) > 20 or any(isinstance(m[2].get("alvo"), dict) for m in c.get("movs", [])) or isinstance((c.get("enq") or {}).get("alvo"), dict))
    n = max(1, round(d["dur"] / bloco)); R = []
    for b in range(n):
        a0, a1 = d["dur"] * b / n, d["dur"] * (b + 1) / n; I = [i for i in range(len(P)) if a0 <= T[i] < a1]
        if not I: continue
        t_ = {tamanho(x) for i in I for x in (P[i]["camera"]["vista"], P[i]["camera"].get("ate") or P[i]["camera"]["vista"])}; f = sum(forca[i] for i in I) / len(I); calmo = sum(bool(P[i].get("respiro")) for i in I); R.append((len(I), len(t_), f))
        if len(I) >= 3 and len(t_) < 3: A.append((a0, f"de {a0:.0f} a {a1:.0f} s so ha plano {' e '.join(sorted(t_))}: alternar aberto, medio, close e detalhe"))
        if len(I) >= 4 and f > .7: A.append((a0, f"de {a0:.0f} a {a1:.0f} s a camera viaja em {f:.0%} dos planos: deixar alguns quietos"))
        if len(I) >= 4 and f < .15 and not calmo: A.append((a0, f"de {a0:.0f} a {a1:.0f} s nenhum movimento forte de camera: algum acontecimento merece um"))
    if n > 2 and R[0][2] > .2 and all(r[2] < R[0][2] * .4 for r in R[len(R) // 2:]): A.append((d["dur"] / 2, "a camera so trabalha no comeco: levar acompanhamento, ombro e foco para a segunda metade"))
    return A
def _prova():
    F = Fala([["a", 1.0, 1.2], ["mãe.", 2.0, 2.4], ["mãe", 5, 5.3]], .5); assert F("mãe") == 1.5 and F("mãe", 2) == 4.5 and F("mãe", fim=True) == 1.9
    try: mov(1, .5, ""); raise SystemExit("aceitou movimento sem motivo")
    except AssertionError: pass
    o = ombro([0, 1], [0, 0]); r = ombro([0, 0], [0, 1], lado=-1); assert abs(o["az"]) < 45 and abs(abs(r["az"]) - 180) < 45 and math.sin(math.radians(o["az"])) * math.sin(math.radians(r["az"])) > 0      # as duas cameras do mesmo lado da linha
    base = lambda v, nome="FIXA_VIVA", **x: dict(camera=dict(nome=nome, vista=v, ate=v, az=0), gente=dict(A=dict(sente=[[0, "a"], [1, "b"]])), **x)
    boa = [dict(base([3, 1.9, 1.1, 2.1, .6][i % 5], "ORBITA" if i % 3 == 0 else "FIXA_VIVA"), t=i * 2.0) for i in range(21)]; ruim = [dict(base(1.9), t=i * 2.0) for i in range(21)]; parado = [dict(base(1.9), t=0)]
    assert not ritmo(dict(dur=42, planos=boa)), ritmo(dict(dur=42, planos=boa)); assert ritmo(dict(dur=42, planos=ruim)); assert ritmo(dict(dur=9, planos=parado)); assert not ritmo(dict(dur=9, planos=[dict(parado[0], respiro=1)]))
if __name__ == "__main__": _prova(); print("CAMERA 3.5 OK")
