"""folha_personagem17.py PASTA(q_0000 frente, q_0002 lado, q_0010..0017 expressoes) Anton.ttf SAIDA.jpg NOME"""
import sys
from PIL import Image, ImageDraw, ImageFont
P, F, O, N = sys.argv[1:5]; q = lambda i: Image.open(f"{P}/q_{i:04d}.png").convert("RGB"); T = Image.new("RGB", (2160, 2400), "#1A2230"); d = ImageDraw.Draw(T)
def nome(x, y, t, s): f = ImageFont.truetype(F, s); d.text((x, y), t, font=f, fill="white", stroke_width=max(3, s // 12), stroke_fill="#141820", anchor="mb")
for i, (k, t) in enumerate(((0, "FRENTE"), (2, "LADO"), (10, "CLOSE"))): T.paste(q(k), (720 * i, 0)); nome(720 * i + 360, 940, t, 54)
for i, t in enumerate(("FELIZ", "SUSTO", "MEDO", "RAIVA", "TRISTE", "DESCONFIADO", "PENSANDO", "ORGULHOSO")): x, y = 540 * (i % 4), 960 + 720 * (i // 4); T.paste(q(10 + i).resize((540, 720), Image.LANCZOS), (x, y)); nome(x + 270, y + 704, t, 46)
d.text((30, 20), N, font=ImageFont.truetype(F, 72), fill="#FFC429", stroke_width=6, stroke_fill="#141820"); T.save(O, quality=92)
