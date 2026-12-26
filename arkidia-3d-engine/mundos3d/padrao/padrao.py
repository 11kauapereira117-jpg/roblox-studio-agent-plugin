"""padrao.py: trava contra regressao de qualidade do WORLDS 3D. A regua e a Geladeira (aprovada).
  python padrao.py medir VIDEO [EP.json]            numeros da imagem e recursos REALMENTE usados
  python padrao.py comparar VIDEO EP.json           reprova (saida 1) o que ficou abaixo do minimo
  python padrao.py aprovar NOME VIDEO EP.json       guarda numeros e quadros de um episodio aprovado pelo usuario
Numero nao aprova video: pega luz chapada, neon, falta de detalhe e recurso desligado. Arte, piada e movimento continuam sendo conferidos com os olhos (folha lado a lado: `folha VIDEO SAIDA.jpg`)."""
import json, os, sys
import cv2, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); ARQ = AQ + "/padrao.json"
# nome: (menor aceito, maior aceito) em relacao a Geladeira
FAIXA = {"brilho": (.82, 1.13), "contraste": (.90, 1.25), "cor": (.68, 1.20), "nitidez": (.85, 1.7), "detalhe": (.80, 2.2), "neon": (0, 1.7), "sombra": (.50, 1.6), "movimento": (.60, 2.2)}
USO = {"desfoque": .9, "olha": .6, "troca_rosto": .7, "troca_gesto": .6, "gente_por_plano": .8, "contato_mao": .7, "cameras": .8, "luz_propria": .4}


def quadros(f, n=40):
    c = cv2.VideoCapture(f); N = int(c.get(7)); o = []
    for i in np.linspace(5, N - 6, n).astype(int):
        c.set(1, int(i)); a, x = c.read(); b, y = c.read()
        if a and b: o.append((x, y))
    return o
def imagem(f, n=40):
    L = []
    for x, y in quadros(f, n):
        x = cv2.resize(x, (324, 576), interpolation=cv2.INTER_AREA); y = cv2.resize(y, (324, 576), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY); h = cv2.cvtColor(x, cv2.COLOR_BGR2HSV)
        L.append((g.mean(), g.std(), h[..., 1].mean(), cv2.Laplacian(g, cv2.CV_64F).std(), 100 * (cv2.Canny(g, 60, 140) > 0).mean(), 100 * ((h[..., 1] > 215) & (h[..., 2] > 150)).mean(), 100 * (g < 60).mean(), min(cv2.absdiff(x, y).mean(), 25)))
    return {k: round(float(v), 2) for k, v in zip(("brilho", "contraste", "cor", "nitidez", "detalhe", "neon", "sombra", "movimento"), np.mean(L, 0))}
def uso(ep):
    C = json.load(open(ep)); P = C["planos"]; N = len(P); G = [g for p in P for g in (p.get("gente") or {}).values()]; q = lambda c: round(sum(1 for p in P if c(p)) / N, 3); w = lambda c: round(sum(1 for g in G if c(g)) / max(1, len(G)), 3); lis = lambda v: isinstance(v, list) and len(v) > 1
    return {"planos": N, "segundos_por_plano": round(C["dur"] / N, 2), "mundos": len({p.get("mundo") for p in P}), "cameras": len({(p.get("camera") or {}).get("nome") for p in P}), "gente_por_plano": round(len(G) / N, 2), "frente": q(lambda p: p.get("frente")), "desfoque": q(lambda p: p.get("desfoque")), "luz_propria": q(lambda p: p.get("luz")), "multidao": q(lambda p: p.get("plateia")), "efeitos": q(lambda p: p.get("fx")), "objetos_em_movimento": q(lambda p: p.get("move")),
            "olha": w(lambda g: g.get("olha")), "contato_mao": w(lambda g: g.get("toca") or g.get("segura")), "troca_rosto": w(lambda g: lis(g.get("sente"))), "troca_gesto": w(lambda g: lis(g.get("faz"))), "musicas": len({m[2] for m in (C.get("som") or {}).get("musica", [])}), "sons": len((C.get("som") or {}).get("sons", []))}
def reprova(im, us, base=None):
    B = base or json.load(open(ARQ))["geladeira"]; R = []
    for k, (a, b) in FAIXA.items():
        r = im[k] / max(B["imagem"][k], .01)
        if not a <= r <= b: R.append(f"{k}: {im[k]} (Geladeira {B['imagem'][k]}, aceito de {round(a * B['imagem'][k], 1)} a {round(b * B['imagem'][k], 1)})")
    for k, a in USO.items():
        if us and us[k] < a * B["uso"][k]: R.append(f"recurso {k}: {us[k]} (Geladeira {B['uso'][k]}, minimo {round(a * B['uso'][k], 3)})")
    return R
def folha(f, saida, base="geladeira", n=6):
    v = [cv2.resize(x, (270, 480)) for x, _ in quadros(f, n)]; b = [cv2.resize(cv2.imread(f"{AQ}/{base}/{i}.jpg"), (270, 480)) for i in range(n)]; cv2.imwrite(saida, np.vstack([np.hstack(b), np.hstack(v)]), [1, 90])


if __name__ == "__main__":
    m, a = sys.argv[1], sys.argv[2:]
    if m == "folha": folha(*a[:2]); sys.exit()
    if m == "aprovar":
        n, f, e = a; D = json.load(open(ARQ)) if os.path.exists(ARQ) else {}; D[n] = {"imagem": imagem(f), "uso": uso(e)}; os.makedirs(f"{AQ}/{n}", exist_ok=True); json.dump(D, open(ARQ, "w"), indent=1); [cv2.imwrite(f"{AQ}/{n}/{i}.jpg", cv2.resize(x, (270, 480), interpolation=cv2.INTER_AREA), [1, 82]) for i, (x, _) in enumerate(quadros(f, 6))]; print(D[n]); sys.exit()
    im, us = imagem(a[0]), uso(a[1]) if len(a) > 1 else None; print("imagem", im); print("uso", us)
    if m == "comparar": R = reprova(im, us); print("\n".join("ABAIXO DO PADRAO " + x for x in R) or "DENTRO DO PADRAO GELADEIRA (falta o olho humano)"); sys.exit(bool(R))
