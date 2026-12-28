"""ANATOMIA EM BLOCO: cabeca compacta quase cilindrica, corpo em bloco firme, rosto discreto. Mesmo esqueleto e mesmas animacoes.
So age em nome terminado em N35 (TEOHN35, DUDUN35...). Os outros nomes passam pelo gente35.py sem nenhuma mudanca.  blender -b -P anat35.py -- SAIDA NOME"""
import os, sys, re
AQ = os.path.dirname(os.path.abspath(__file__)); V35 = os.environ.get("V35") or AQ; sys.path.insert(0, V35); L_ = lambda n: open(V35 + "/" + n).read()
NOME = sys.argv[sys.argv.index("--") + 2]; NOVA = NOME.endswith("N35") ; src, qd, te = L_("gente35.py"), L_("quadrado35.py"), L_("gente_teo35.py"); viv = V35 + "/../prod/mundo_vivo/gente_ep.py"
v_ = open(viv).read(); a = v_.index("NOVO = '''") + 10; FAIXA = v_[a:v_.index("'''", a)]; i, f = te.index('    def faixa(z0, inc, meia, o, c, mat="pano35", nz=9):'), te.index("    faixa(.905, .86, .066, .0125, BRANCO)"); te = te[:i] + FAIXA + te[f:]      # faixa presa ao pano, como no episodio
def tr(s, x, y, n=1): assert s.count(x) == n, (s.count(x), x[:80]); return s.replace(x, y)
if NOVA:
    # --- corpo: bloco de quina curta, dobra so na junta, barra da camisa reta
    src = tr(src, "larg=.062", "larg=.036"); src = tr(src, 'C_, .070,', 'C_, .042,'); src = tr(src, "min(a, b) * .52", "min(a, b) * .36"); src = tr(src, 'if QUAD and f.get("heroi") and cn: rug = 0\n            elif QUAD:', "if QUAD:")
    src = tr(src, "td * 1.05 + .030 * np.clip((.84 - z) / .16, 0, 1)", "td * 1.05 + .022 * np.clip((.84 - z) / .16, 0, 1)"); src = tr(src, "tw * .98, td * 1.05 + .036, .05", "tw * .98, td * 1.05 + .027, .05"); src = tr(src, "tw * 1.01, td * 1.05 + .044 + ba * .5", "tw * 1.0, td * 1.05 + .026 + ba * .5", 2)
    te = tr(te, "td * 1.10 + .012", "td * 1.10 + .004", 2); te = tr(te, "td * 1.05 + .030)", "td * 1.05 + .023)"); te = tr(te, "td * 1.05 + .046", "td * 1.05 + .026", 2); te = tr(te, "td * 1.05 + .052", "td * 1.05 + .030", 2)
    src = tr(src, "pw * 1.0, pw * 1.14)", "pw * 1.0, pw * 1.02)"); src = tr(src, "pw * 1.02, pw * 1.15)", "pw * 1.02, pw * 1.03)"); src = tr(src, "pw * (1.04 if QUAD else 1.13)", "pw * .58", 2); src = tr(src, "pw * (.98 if QUAD else 1.05)", "pw * .48", 2); src = tr(src, "(zq - .07, pw * 1.02, pw * 1.03)", "(zq - .10, pw * 1.02, pw * 1.03), (zq - .05, pw * 1.0, pw * .76)");      # topo da coxa mais raso: nao fura a barra quando a perna sobe
    src = tr(src, "max(pw * 1.05, td * .95)", "td * .90"); src = tr(src, "tw * .87, td * .94, .062", "tw * .87, td * .88, .062")
    # ombro reto: a manga termina em bloco, nao em ponta; braco e canela com a mesma largura do comeco ao fim
    src = tr(src, "bw * .95, bw * 1.08), (zo + .044, bw * .76, bw * .90), (zo + .062, bw * .34, bw * .40)", "bw * .98, bw * 1.08), (zo + .052, bw * .96, bw * 1.06), (zo + .070, bw * .84, bw * .94)"); src = tr(src, "bw * .94, bw * 1.06), (zo + .044, bw * .75, bw * .88), (zo + .062, bw * .34, bw * .40)", "bw * .98, bw * 1.06), (zo + .052, bw * .96, bw * 1.04), (zo + .070, bw * .84, bw * .92)")
    src = tr(src, "[(zm - .020, .030, .036), (zm + .02, .033, .040), (zm + .08, .044, .050), (zc - .02, .052, .056), (zc + .04, .052, .056), (zo - .06, .058, .062)]", "[(zm - .020, bx_ * .50, bx_ * .54), (zm + .02, bx_ * .55, bx_ * .59), (zm + .08, bx_ * .63, bx_ * .67), (zc - .02, bx_ * .78, bx_ * .82), (zc + .04, bx_ * .78, bx_ * .82), (zo - .06, bx_ * .78, bx_ * .82)]")
    src = tr(src, "[(zp - .01, .040, .046), (zp + .05, .042, .048), (zj - .06, .058, .066), (zj + .02, .058, .064), (zj + .10, .070, .076)]", "[(zp - .01, px_ * .62, px_ * .66), (zp + .05, px_ * .70, px_ * .74), (zj - .06, px_ * .70, px_ * .74), (zj + .02, px_ * .72, px_ * .76), (zj + .10, px_ * .72, px_ * .78)]")
    te = tr(te, ".150)], .040, .012, c, .98", ".170)], .026, .009, c, .98")
    src = tr(src, "        zc = zo - A_; zm = zc - B_\n", "        zc = zo - A_; zm = zc - B_; bx_ = bw * (.76 if longa else 1)\n"); src = tr(src, "ox = tw + bw - .064", "ox = tw + bw - .018"); src = tr(src, "ombro(dob(", "(dob("); src = tr(src, "ombro(rig(", "(rig(")
    src = tr(src, 'baixo = f.get("baixo", "jeans"); mc =', 'baixo = f.get("baixo", "jeans"); px_ = pw * (.74 if baixo != "bermuda" else 1); mc =')
    # --- nariz discreto
    src = tr(src, "v, F = caixa(.040 * ng, .030, zn - .056, zn - .026, .009, 0, FC - .002, 4)", "v, F = caixa(.029 * ng, .022, zn - .050, zn - .029, .007, 0, FC - .001, 4)")
    # --- mecha curta e baixa
    te = tr(te, "V(.050, yf - .045, Z0 + .425), V(-.012, yf - .105, Z0 + .420), V(-.070, yf - .072, Z0 + .300), V(-.100, yf - .038, Z0 + .235), V(-.158, yf - .042, Z0 + .268)], 34); mk = .72", "V(.045, yf - .030, Z0 + .385), V(-.002, yf - .070, Z0 + .385), V(-.044, yf - .052, Z0 + .318), V(-.066, yf - .030, Z0 + .270), V(-.104, yf - .034, Z0 + .284)], 34); mk = .60")
    # --- bloco grande ganha pontos no meio do lado, para poder arredondar junto com a cabeca
    src = tr(src, "for sx, sy, t0 in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi)) for q in g]\n", "for sx, sy, t0 in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi)) for q in g]\n    if max(a, b) > .14:\n        an0 = an\n        def an(z, k): R_ = an0(z, k); return [R_[i] * (1 - u) + R_[(i + 1) % len(R_)] * u for i in range(len(R_)) for u in (np.linspace(0, 1, 9)[:-1] if (i + 1) % n == 0 else [0])]\n")
    src = tr(src, "r * (1 - np.sin(q)) * .999) for q in g[::-1]]; m = 4 * n", "r * (1 - np.sin(q)) * .999) for q in g[::-1]]; m = len(L[0])")
    FIMQ = '''
ECAB = 2.06                                                                 # contorno da cabeca visto de cima: 2 = cilindro, 5 = cubo
_medida0 = (cw, cd_, ch, FC); _barra0 = barra
def ficha_nova(f):
    lg = f.get("largo", 1.0); g = f.get("grosso", 1.0); r = dict(f, largo=1.09 + (lg - 1) * (.40 if lg > 1 else .5), grosso=1.33 + (g - 1) * (.4 if g > 1 else .7), barriga=f.get("barriga", 0) * .6, queixo=.97, mechas=0, compacto=1.0, mao=1.0)
    if f.get("heroi"): r["afina"] = .93
    return r
def barra(p):                                                               # cintura firme: o tronco dobra numa faixa curta, o peito nao estica
    W = np.zeros((len(p), len(K.OSSOS))); K.tenda(W, sm(.625, .765, p[:, 2]), "bacia", "cintura", "torso"); q = np.clip(1 - (p[:, 2] - .606) / .075, 0, 1) ** 1.2 * .45; e = np.clip(.5 + p[:, 0] / .10, 0, 1); W *= (1 - q)[:, None]; W[:, I["coxaE"]] += q * e; W[:, I["coxaD"]] += q * (1 - e); return W
LMAO = [.2, .2]
def maoQ(s, l, cx_, zm, hg, pele, solto, SKIN):                             # mao da referencia: ponta do braco em bloco, sem dedinhos; polegar curto para segurar, e o bloco da frente fecha no objeto
    cx = lambda a, b, z0, z1, x, y, o, r=.014, t=1.0: solto(caixaQ(a, b, z0, z1, r, cx_ + x, y, 4), np.clip(hx(pele) * t, 0, 1), SKIN, rig(o + l))
    cx(LMAO[0], LMAO[1], zm - .104, zm + .016, 0, 0, "mao", .020)
def cranioQ(C, w, d, h, r=0, rz=.062):                                      # quase cilindro: lateral em arco, frente macia, topo e base com quina curta e redonda
    a = np.linspace(0, np.pi / 2, 9); N_ = 72; t = np.linspace(0, 2 * np.pi, N_, endpoint=False); L = [(rz * (1 - np.cos(q)), rz * (1 - np.sin(q))) for q in a] + [(rz + (h - 2 * rz) * u, 0) for u in np.linspace(.06, .94, 12)] + [(h - rz * (1 - np.cos(q)), rz * (1 - np.sin(q))) for q in a[::-1]]; V_ = []
    for z, k in L: f = quadro_(np.cos(t), np.sin(t), 5.0); V_.append(np.c_[C[0] + np.cos(t) * f * (w / 2 - k), C[1] + np.sin(t) * f * (d / 2 - k), np.full(N_, C[2] - h / 2 + z)])
    m = len(L); return np.concatenate(V_), [(i * N_ + j, i * N_ + (j + 1) % N_, (i + 1) * N_ + (j + 1) % N_, (i + 1) * N_ + j) for i in range(m - 1) for j in range(N_)] + [tuple(range(N_))[::-1], tuple((m - 1) * N_ + j for j in range(N_))]
_velho = corpo35
def corpo35(nome):
    global cw, cd_, ch, FC
    f = T35[nome]; tronco = 2 * .262 * f["largo"] * .97; cw = tronco * .635; cd_ = cw * .97; ch = .362; FC = -cd_ / 2
    LMAO[:] = [2 * .092 * f['grosso'] * 1.10 * .62, 2 * .092 * f['grosso'] * 1.10 * .66]; S = _velho(nome); PE_ = [I[o + l] for l in 'ED' for o in ('pe', 'bico', 'topo', 'sola', 'nu')]; PERNA_ = PE_ + [I[n] for n in I if n[:-1] in ('canela', 'coxa', 'joelho')]
    S[:] = [p for p in S if p[3] != 'nariz35' and not (np.asarray(p[4])[:, I['cabeca']].min() > .9 and p[3] in ('pele35', 'm16_metal')) and np.asarray(p[4])[:, PE_].sum(1).mean() < .5 and not (f.get('baixo', 'jeans') != 'bermuda' and p[3] == 'pele35' and np.asarray(p[4])[:, PERNA_].sum(1).mean() > .5)]      # sem nariz, orelha nem tenis solto
    pw = .112 * 1.03 * (1 + (f['largo'] - 1) * .5); kp = f.get('perna', 1.15); zp = .62 - .53 * kp; zs = zp - .09; hero = f.get('heroi'); ctp = 'FBFAF5' if hero else f['cs']; ctp = f['pele'] if f.get('sapato') == 'descalco' else ctp
    for l in 'ED':                                                          # o pe e a ponta da perna: mesmo bloco, sapato pintado e sola de outra cor
        x = J['coxa' + l][0]
        for z0, z1, o, c in ((zs + .020, zp + .036, 0, ctp), (zs, zs + .026, .004, TURQ if hero else '2A2624' if f.get('sapato') == 'social' else 'F1ECE0')):
            v, F = caixaQ(2 * pw * 1.05 + o, 2 * pw * 1.10 + .030 + o, z0, z1, .016, x, -.011, 4); v = K.abre(np.asarray(v, float), l, True); S.append([v, F, np.broadcast_to(np.clip(hx(c), 0, 1), (len(v), 3)).copy(), 'malha35', K.rigido(v, 'pe' + l)])
    hw, hd, topo = cw / 2, cd_ / 2, Z0 + ch; ic = I["cabeca"]; it = [I["tufo"], I["tufo2"]]
    for p in S:
        v = p[0]; W = np.asarray(p[4]); cab = W[:, ic] + W[:, it].sum(1)
        if cab.min() > .9:
            u, y = v[:, 0] / hw, v[:, 1] / hd; r5 = (abs(u) ** 5 + abs(y) ** 5) ** .2 + 1e-9; rn = (abs(u) ** ECAB + abs(y) ** ECAB) ** (1 / ECAB) + 1e-9; k = r5 / rn; k = 1 + (k - 1) * np.clip(r5 / .35, 0, 1)
            if p[3] in ("cabelo35", "heroi35", "pano35"):                   # cabelo e bone mais baixos e mais rentes
                q = np.ones(len(v)) if p[3] == "cabelo35" else sm(.205, .245, v[:, 2] - Z0); e = np.clip(r5 - 1.02, 0, None); fo = np.where(y > .3, .72, .55); k = k * (1 - q * e * (1 - fo) / r5); al = np.clip(v[:, 2] - topo, 0, None); v[:, 2] -= q * al * .45
            v[:, 0] *= k; v[:, 1] *= k
        if p[3] in ("pano35", "jeans35", "canelado35") and cab.max() < .5: p[3] = "malha35"
        elif p[3] == "heroi35": p[3] = "heroim35"
    cw, cd_, ch, FC = _medida0; return S
def ator35(n, f, d=1.0): return corpo35(n) if n in T35 else _a35(n, f, d)
K.ator = ator35
for n_, f_ in list(T35.items()):
    if f_ and not n_.endswith(("X35", "N35")): T35[n_[:-2] + "N35"] = ficha_nova(f_)
'''
else: FIMQ = ""
p = "exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), \"%s\")).read(),"
src = tr(src, p % "quadrado35.py", "exec(compile(QD_,"); src = tr(src, p % "gente_teo35.py", "exec(compile(TE_,"); src = tr(src, '\nif __name__ == "__main__":', "\n" + FIMQ + '\nif __name__ == "__main__":'); src = tr(src, 'mulher=f.get("mulher", 0), forma', 'mulher=f.get("mulher", 0), compacto=f.get("compacto", 0.0), forma')
QD_, TE_ = qd, te; __file__ = V35 + "/gente35.py"; exec(compile(src, "gente35.py", "exec"))
