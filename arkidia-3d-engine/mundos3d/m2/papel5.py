"""PAPEL 5: desenha uma folha de caderno com 1 a 4 linhas de texto, para Papel4. folha(saida.png, ("LINHA", "cor"), ...)"""
import os, sys, json, subprocess
F = os.path.dirname(os.path.abspath(__file__)) + "/../../fontes/LilitaOne.ttf"
def folha(sai, *L):                                                          # o Python do Blender nao tem PIL: desenha pelo Python do motor
    try: from PIL import Image, ImageDraw, ImageFont
    except ImportError: subprocess.run(["/opt/arkidia/py/bin/python", os.path.abspath(__file__), sai, json.dumps(L)], check=True); return sai
    I = Image.new("RGB", (1080, 810), "#FFFDF2"); d = ImageDraw.Draw(I); [d.line([(0, y), (1080, y)], fill="#A9CBEA", width=5) for y in range(120, 810, 92)]; d.line([(110, 0), (110, 810)], fill="#F09AA0", width=6); p = 600 // max(3, len(L)); f0 = 140 if len(L) < 4 else 110
    for i, (t, c) in enumerate(L): f = ImageFont.truetype(F, f0); k = min(1, 780 / d.textlength(t, font=f)); f = ImageFont.truetype(F, int(f0 * k)); d.text((570 - d.textlength(t, font=f) / 2, 130 + i * p), t, font=f, fill="#" + c)
    I.save(sai); return sai
if __name__ == "__main__" and len(sys.argv) == 3: folha(sys.argv[1], *json.loads(sys.argv[2]))
