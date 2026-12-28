"""carimbo17.py SAIDA.png [linha1|linha2 x 4] : folha com 4 carimbos (0 = o do dia). Tinta gasta, borda dupla. A testa e as placas leem daqui."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F = os.path.dirname(os.path.abspath(__file__)) + "/../../fontes/Anton-Regular.ttf"; T = sys.argv[2:6] or ["VALIDADE|01/2030", "VALIDADE|08/2031", "VALIDADE|12/2044", "VALIDADE|03/2098"]; W, H = 1024, 437
r = np.random.default_rng(3); folha = Image.new("L", (W, H * 4))
def cabe(t, w, h):
    for z in range(h * 2, 10, -2):
        f = ImageFont.truetype(F, z); b = f.getbbox(t)
        if b[2] - b[0] <= w and b[3] - b[1] <= h: return f, b
for i, t in enumerate(T):
    m = Image.new("L", (W, H)); d = ImageDraw.Draw(m); d.rounded_rectangle((16, 16, W - 17, H - 17), 66, outline=255, width=26); a, b = t.split("|"); y = 62
    for q, h in ((a, 112), (b, 180)): f, bb = cabe(q, W - 150, h); l_ = Image.new("L", (bb[2] - bb[0], bb[3] - bb[1])); ImageDraw.Draw(l_).text((-bb[0], -bb[1]), q, font=f, fill=255); lw = int(min(W - 130, l_.width * 1.75)); m.paste(l_.resize((lw, l_.height), Image.LANCZOS), ((W - lw) // 2, y)); y += h + 26
    n = np.asarray(Image.fromarray((r.random((H // 6, W // 6)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)), float) / 255
    x = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6)), float) * np.clip((n - .20) / .16, .0, 1); folha.paste(Image.fromarray(x.astype("uint8")), (0, i * H))
folha.save(sys.argv[1])
