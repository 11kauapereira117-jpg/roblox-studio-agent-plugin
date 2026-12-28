"""Mesmo elenco 3.5, com a faixa do heroi presa ao pano: ela ganha pontos ao longo do peito e usa o MESMO peso da camisa na mesma altura,
por isso a camisa nao engole mais a faixa quando o tronco dobra na corrida. Nao muda modelo aprovado: vale so no episodio que tiver este arquivo."""
import os, sys
V35 = os.environ.get("V35") or next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), *(".." for _ in range(n)), q, "v35") for n in range(1, 5) for q in ("", "mundos3d", "arkidia-3d-engine/mundos3d")) if os.path.exists(p + "/gente35.py"))
V35 = os.path.abspath(V35); sys.path.insert(0, V35)
VELHO_I, VELHO_F = "    def faixa(z0, inc, meia, o, c, mat=\"pano35\", nz=9):", "    faixa(.905, .86, .066, .0125, BRANCO)"
NOVO = '''    def faixa(z0, inc, meia, o, c, mat="pano35", nz=9, nx=18):
        o = o + .0025; R0 = an(1, o); J_ = len(R0); G, PE = [], []; cols = []
        for j in range(J_):
            k = (j + 1) % J_; cols.append((j, j, 0.0))
            if abs(R0[j][0] - R0[k][0]) > .08: cols += [(j, k, q / nx) for q in range(1, nx)]      # frente e costas: pontos ao longo da reta
        for d in np.linspace(-meia, meia, nz):
            for a, b, u in cols:
                z = z0 + d
                for _ in range(9): L = an(z, o); z = float(np.clip(z0 + d + inc * (L[a][0] * (1 - u) + L[b][0] * u), .585, 1.192))
                L = an(z, o); G.append(L[a] * (1 - u) + L[b] * u); PE.append((pt_(L[a:a + 1]) * (1 - u) + pt_(L[b:b + 1]) * u)[0])
        n_ = len(cols); por((np.array(G), [(i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j) for i in range(nz - 1) for j in range(n_)]), c, mat, np.array(PE))
'''
def troca(s): i, f = s.index(VELHO_I), s.index(VELHO_F); return s[:i] + NOVO + s[f:]
src = open(V35 + "/gente35.py").read(); A_, B_ = 'exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gente_teo35.py")).read(),', 'exec(compile(troca(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gente_teo35.py")).read()),'
assert src.count(A_) == 1; __file__ = V35 + "/gente35.py"; exec(compile(src.replace(A_, B_), "gente35.py", "exec"))
