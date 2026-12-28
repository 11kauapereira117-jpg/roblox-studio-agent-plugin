"""arte20.py PASTA : carimbo.png (8 datas para a testa; 0 = a do dia) e etiquetas.png (folha 4 x 4 de etiquetas coloridas, 512 x 320 cada)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F = os.path.dirname(os.path.abspath(__file__)) + "/../../fontes/Anton-Regular.ttf"; W, H = 1024, 437; r = np.random.default_rng(3)
T = ["VENCE|HOJE", "VALIDADE|01/2030", "VALIDADE|08/2031", "VALIDADE|12/2044", "VALIDADE|100 ANOS", "VENCIDO HÁ|15 ANOS", "CONGELADO|SEM PRAZO", "VENCEU|ONTEM"]


def cabe(t, w, h):
    for z in range(h * 2, 10, -2):
        f = ImageFont.truetype(F, z); b = f.getbbox(t)
        if b[2] - b[0] <= w and b[3] - b[1] <= h: return f, b


def carimbos(sai):
    folha = Image.new("L", (W, H * len(T)))
    for i, t in enumerate(T):
        m = Image.new("L", (W, H)); d = ImageDraw.Draw(m); d.rounded_rectangle((16, 16, W - 17, H - 17), 66, outline=255, width=26); a, b = t.split("|"); y = 62
        for q, h in ((a, 112), (b, 180)): f, bb = cabe(q, W - 150, h); l_ = Image.new("L", (bb[2] - bb[0], bb[3] - bb[1])); ImageDraw.Draw(l_).text((-bb[0], -bb[1]), q, font=f, fill=255); lw = int(min(W - 130, l_.width * 1.75)); m.paste(l_.resize((lw, l_.height), Image.LANCZOS), ((W - lw) // 2, y)); y += h + 26
        n = np.asarray(Image.fromarray((r.random((H // 6, W // 6)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)), float) / 255
        x = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6)), float) * np.clip((n - .20) / .16, .0, 1); folha.paste(Image.fromarray(x.astype("uint8")), (0, i * H))
    folha.save(sai)


#      titulo, linha de baixo, papel, faixa, desenho
E = [("+80 ANOS", "VALIDADE", "FFF1C8", "3E7FC1", None), ("QUEIJO", "MEIA CURA", "FFE08A", "C98A28", "queijo"), ("LEITE", "INTEGRAL", "F2F8FF", "3E6FC1", "gota"), ("+20 ANOS", "VALIDADE", "E8F6DC", "4FA04A", None), ("MORTADELA", "FATIADA", "FFD9D6", "C8453A", "roda"), ("FRESCO", "EU JURO", "DDF3E8", "2F8F86", "folha"), ("OVO", "DÚZIA", "FFF6E8", "E28A2E", "gota"), ("+1 ANO", "PROMOÇÃO", "FFE3EA", "D94A7C", None),
     ("ETERNO", "OU QUASE", "E6DCFA", "7A5AC0", None), ("IOGURTE", "MORANGO", "FFE3EE", "E2577C", "roda"), ("PRESUNTO", "FATIADO 200g", "FFC9C6", "C8303A", "presunto"), ("PEPINO", "CROCANTE", "E0F2D0", "4FA04A", "folha"), ("CONGELAR", "HOJE", "E6F4FF", "2F6FD0", "gelo"), ("PÃO", "VENCE HOJE", "FFF1DC", "D8322F", None), ("MÃE E FILHO", "PARA SEMPRE", "FFF6E8", "E2574C", "coracao"), ("2a LOJA", "SEM TROCA", "FFE08A", "8E2F5A", None)]


def etiquetas(sai):
    f = Image.new("RGB", (2048, 1280)); hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    for i, (a, b, p, c, q) in enumerate(E):
        m = Image.new("RGB", (512, 320), hx(p)); d = ImageDraw.Draw(m); d.rectangle((14, 14, 497, 305), outline=hx(c), width=9); d.rectangle((14, 228, 497, 305), fill=hx(c)); x0 = 40; w = 430
        if q:
            x0, w = 185, 290; o = (36, 60, 170, 190)
            if q == "presunto": d.ellipse((30, 48, 172, 206), fill=(236, 120, 128), outline=(250, 236, 226), width=12); d.ellipse((84, 98, 122, 136), fill=(250, 240, 230)); d.arc((52, 70, 150, 186), 20, 150, fill=(252, 190, 192), width=8)
            elif q == "roda": d.ellipse(o, fill=(232, 110, 118), outline=hx(c), width=8); [d.ellipse((x, y, x + 18, y + 14), fill=(252, 232, 222)) for x, y in ((64, 92), (112, 84), (90, 124), (128, 140), (66, 148))]
            elif q == "queijo": d.polygon([(34, 186), (170, 186), (170, 120), (90, 66)], fill=(246, 185, 58)); [d.ellipse((x, y, x + s, y + s), fill=(214, 140, 36)) for x, y, s in ((70, 146, 26), (116, 116, 30), (136, 158, 18))]
            elif q == "gota": d.ellipse((54, 100, 152, 200), fill=hx(c)); d.polygon([(103, 46), (60, 130), (146, 130)], fill=hx(c))
            elif q == "folha": d.ellipse((48, 70, 158, 180), fill=(110, 180, 80)); d.line((48, 180, 158, 70), fill=(70, 130, 50), width=8)
            elif q == "gelo": [d.line((103 - 66 * np.cos(k), 125 - 66 * np.sin(k), 103 + 66 * np.cos(k), 125 + 66 * np.sin(k)), fill=hx(c), width=13) for k in (0, 1.047, 2.094)]
            elif q == "coracao": d.ellipse((40, 66, 108, 134), fill=hx(c)); d.ellipse((98, 66, 166, 134), fill=hx(c)); d.polygon([(45, 114), (161, 114), (103, 198)], fill=hx(c))
        for t, h, y, cor, xx, ww in ((a, 118, 66, (36, 28, 44), x0, w), (b, 48, 243, (255, 250, 240), 40, 430)):
            z, bb = cabe(t, 10 ** 6, h); l_ = Image.new("L", (bb[2] - bb[0], bb[3] - bb[1])); ImageDraw.Draw(l_).text((-bb[0], -bb[1]), t, font=z, fill=255); lw = int(min(ww, l_.width * 1.35)); l_ = l_.resize((lw, l_.height), Image.LANCZOS); m.paste(cor, (xx + (ww - lw) // 2, y), l_)
        f.paste(m, (512 * (i % 4), 320 * (i // 4)))
    f.save(sai)


if __name__ == "__main__": carimbos(sys.argv[1] + "/carimbo.png"); etiquetas(sys.argv[1] + "/etiquetas.png")
