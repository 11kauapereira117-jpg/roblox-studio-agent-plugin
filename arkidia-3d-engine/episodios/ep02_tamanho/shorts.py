"""Shorts 1080x1920 (24 quadros) tirados do episodio 2 pronto: nada e redesenhado e nenhum motor muda.

python shorts.py OBRA SAIDA 1|2|3 [--folha]     OBRA = pasta da montagem (bl/ sem legenda, j/, w/ep14.wav, palavras_bruto.json, capa)
Camera = (centro x, centro y, largura) em fracao do quadro; .3164 enche a tela, acima disso fica sobre fundo desfocado. Lista de duas = tela dividida.
Cada corte: segundo do episodio, camera no inicio, camera no fim. O trecho e continuo, entao serve o som ja mixado do episodio."""
import json, os, re, subprocess, sys
import cv2
import numpy as np
import soundfile as sf
OBRA, SAI, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); M = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); L, A, FPS, CARTAO, F = 1080, 1920, 24, 3.2, .3164
def c(x, w=F, y=.5): return (x, y, w)
Y = "{\\c&H00E1FF&}"; B11, B12 = 297.583333, 333.375
SH = {
 1: dict(ps=["03a"], o=52., a=52.02, b=82.3, voz=[("03", 52.)], musica="CalltoAdventure", ty=200, titulo="Você aumentou o\\Ncachorro " + Y + "DEMAIS", cortes=[
  (52., c(.52, .36), c(.56, .42)), (55., c(.56, .5), c(.56, .5)), (58.7, c(.44, .74), c(.42, .74)), (60.583, c(.5), c(.49, .36)),
  (63.292, c(.43), c(.44)), (64.9, c(.60, .66), c(.60, .62)), (66.917, c(.53, .40), c(.52, .36)), (70.292, c(.66, .38), c(.66, .38)), (71.4, c(.40, .54), c(.38, .54)),
  (73.417, c(.48, .34), c(.47, .34)), (77., [c(.26, .42, .47), c(.70, .42, .47)], [c(.27, .40, .47), c(.71, .40, .47)]), (79.958, c(.51, .54), c(.51, .50))]),
 2: dict(ps=["07a", "07b", "07c"], o=176., a=176.08, b=202.8, voz=[("07", 176.)], musica="CalltoAdventure", ty=1090, titulo="O ladrão mexeu\\Ncom a pessoa " + Y + "ERRADA", cortes=[
  (176., c(.5), c(.55)), (179.292, c(.48), c(.41, .46)), (181.833, c(.5), c(.5, .36)), (184.583, c(.43, .40), c(.42, .36)),
  (189.417, c(.40, .38), c(.46, .46)), (194.583, c(.48, .5), c(.48, .5)), (196.417, c(.40, .70), c(.44, .62)), (199.083, c(.56, .46), c(.57, .44)), (202.417, c(.55, .46), c(.55, .46))]),
 3: dict(ps=["11a", "12a"], o=B11, a=317.96, b=358.3, voz=[("11", B11), ("12", B12)], musica="ImpendingBoom", ty=1090, titulo="O prédio vai\\N" + Y + "CAIR", cortes=[
  (317.96, c(.5), c(.48)), (320.542, c(.5), c(.55)), (322.792, c(.52, .5), c(.52, .5)), (326.375, c(.46, .36), c(.45)), (330.667, c(.44, .36), c(.43, .36)),
  (333.375, c(.5, .5), c(.42, .42)), (334.542, c(.43, .36), c(.44, .36)), (336.667, c(.41), c(.41)), (339.125, c(.48), c(.50)), (342.792, c(.40), c(.34)),
  (345.958, c(.5), c(.5)), (348.667, c(.42, .5), c(.52, .40)), (352.208, c(.54, .42), c(.54, .42)), (354.958, c(.53), c(.44)), (356.792, c(.51, .42), c(.51, .42))])}[N]
a0, b0 = SH["a"], SH["b"]; CORPO = b0 - a0; DUR = CORPO + CARTAO; CO = [(max(t - a0, 0), a, b) for t, a, b in SH["cortes"]]; CO = [(t, CO[i + 1][0] if i + 1 < len(CO) else CORPO, a, b) for i, (t, a, b) in enumerate(CO)]

def legenda():
    P = json.load(open(OBRA + "/palavras_bruto.json")); W = [(p, x + o - a0, z + o - a0) for k, o in SH["voz"] for p, x, z in P[k] if a0 - .06 <= x + o < b0 - .02]; h = lambda t: "0:%02d:%05.2f" % (t // 60, t % 60)
    s = f"[Script Info]\nScriptType: v4.00+\nPlayResX: {L}\nPlayResY: {A}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: L,Poppins SemiBold,146,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,-1,0,0,0,100,100,0,0,1,9,3,5,60,60,60,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    G, g = [], []
    for w in W:
        if g and (len(g) == 3 or len(" ".join(x[0] for x in g)) + len(w[0]) > 14 or g[-1][0][-1] in ".,?!:" or w[1] - g[-1][2] > .3): G.append(g); g = []
        g.append(w)
    G.append(g)
    for i, g in enumerate(G):
        fim = min(g[-1][2] + .25, G[i + 1][0][1] if i + 1 < len(G) else CORPO); div = any(isinstance(q[2], list) and q[0] - .05 <= g[0][1] < q[1] - .05 for q in CO)
        for k, w in enumerate(g):
            t = " ".join(Y + x[0] + "{\\c&HFFFFFF&}" if j == k else x[0] for j, x in enumerate(g)).rstrip(",.:")
            s += f"Dialogue: 0,{h(max(w[1], 0))},{h(g[k + 1][1] if k + 1 < len(g) else fim)},L,,0,0,0,,{{\\pos({L // 2},{960 if div else 1440})}}{t}\n"
    s += f"Dialogue: 2,{h(0)},{h(2.6)},L,,0,0,0,,{{\\pos({L // 2},{SH['ty']})\\fs128}}{SH['titulo']}\n"
    for t0, y, tam, tx in ((.05, 470, 118, "Quer saber o que\\N" + Y + "aconteceu depois?"), (.5, 1440, 112, "Assista ao\\N" + Y + "vídeo completo{\\c&HFFFFFF&}\\Naqui no canal")):
        s += f"Dialogue: 1,{h(CORPO + t0)},{h(DUR)},L,,0,0,0,,{{\\pos({L // 2},{y})\\fs{tam}\\fscx70\\fscy70\\t(0,130,\\fscx100\\fscy100)}}{tx}\n"
    open(f"{SAI}/s{N}.ass", "w").write(s); return len(G), W[-1]

def recorte(im, cam, w, h):
    H, B = im.shape[:2]; x, y, f = cam; lw = f * B; lh = min(lw * h / w, H); lw = lh * w / h; x0 = min(max(x * B - lw / 2, 0), B - lw); y0 = min(max(y * H - lh / 2, 0), H - lh); e = w / lw
    return cv2.warpAffine(im, np.float32([[e, 0, -x0 * e], [0, e, -y0 * e]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def quadro(im, cam):
    if isinstance(cam, list): o = np.full((A, L, 3), 255, np.uint8); o[:956] = recorte(im, cam[0], L, 956); o[964:] = recorte(im, cam[1], L, 956); return o
    if cam[2] <= F + .002: return recorte(im, cam, L, A)
    h = int(L / cam[2] * im.shape[0] / im.shape[1]) // 2 * 2; p = cv2.resize(recorte(im, (cam[0], .5, F), 270, 480), (54, 96), interpolation=cv2.INTER_AREA); o = (cv2.resize(cv2.GaussianBlur(p, (0, 0), 5), (L, A), interpolation=cv2.INTER_CUBIC) * .8).astype(np.uint8)
    y = min(max(880 - h // 2, 0), A - h); x0 = cam[0]; meia = cam[2] / 2; x0 = min(max(x0, meia), 1 - meia); B = im.shape[1]; e = L / (cam[2] * B); o[y:y + h] = cv2.warpAffine(im, np.float32([[e, 0, -(x0 - meia) * B * e], [0, e, 0]]), (L, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); return o

def som():
    f = OBRA + "/w/ep14.wav"; sr = sf.info(f).samplerate; x, _ = sf.read(f, start=int(a0 * sr), stop=int((b0 + .06) * sr), always_2d=True); n = int(.06 * sr); x[:480] *= np.linspace(0, 1, 480)[:, None]; x[-n:] *= np.linspace(1, 0, n)[:, None]
    g = f"{OBRA}/w/{SH['musica']}.wav"; r = sf.info(g).samplerate; assert r == sr, r; m, _ = sf.read(g, start=32 * r, frames=int((CARTAO + .3) * r), always_2d=True); m = np.repeat(m, 2, 1) if m.shape[1] == 1 else m; rms = lambda v: np.sqrt((v ** 2).mean())
    m = m / rms(m) * rms(x) * .5; k = int(.3 * r); m[:k] *= np.linspace(0, 1, k)[:, None]; m[-r // 2:] *= np.linspace(1, 0, r // 2)[:, None]; o = np.zeros((int(DUR * sr), 2)); o[:len(x)] += x; i = len(o) - len(m); o[i:] += m; sf.write(f"{SAI}/s{N}.wav", o, sr, subtype="FLOAT")

def quadros():
    i = round(SH["o"] * FPS); q0 = int(a0 * FPS + .01)
    for f in [f for p in SH["ps"] for f in re.findall(r"file '(.*)'", open(f"{OBRA}/bl/{p}/lista.txt").read())]:
        n = int(cv2.VideoCapture(f).get(7))
        if i + n <= q0: i += n; continue
        v = cv2.VideoCapture(f)
        while True:
            ok, im = v.read()
            if not ok: break
            if i >= q0: yield i, im
            i += 1

if __name__ == "__main__":
    folha = "--folha" in sys.argv; print(N, legenda()); T = round(DUR * FPS); capa = cv2.imread(OBRA + "/hipotiverso_ep2_thumbnail_v3.jpg"); fz = (cv2.resize(cv2.GaussianBlur(cv2.resize(recorte(capa, c(.5), 270, 480), (54, 96)), (0, 0), 4), (L, A), interpolation=cv2.INTER_CUBIC) * .45).astype(np.uint8)
    vf = f"ass={SAI}/s{N}.ass:fontsdir={M}/fontes"; ent = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{L}x{A}", "-r", str(FPS), "-i", "-"]
    if folha: ff = subprocess.Popen(ent + ["-vf", vf + ",select='not(mod(n-6\\,18))',scale=200:-1,tile=16x4", "-frames:v", "1", "-fps_mode", "vfr", f"{SAI}/f{N}.jpg"], stdin=subprocess.PIPE)
    else:
        som(); v = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{SAI}/s{N}.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; ga = -14 - float(v.rsplit("I:", 1)[1].split()[0])
        ff = subprocess.Popen(ent + ["-i", f"{SAI}/s{N}.wav", "-vf", vf + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-af", f"volume={ga:.2f}dB,alimiter=limit=.84:level=0", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{T / FPS:.3f}", f"{SAI}/s{N}.mp4"], stdin=subprocess.PIPE)
    G = quadros(); at, im = next(G); suave = lambda u: u * u * (3 - 2 * u); mist = lambda a, b, u: tuple(p + (q - p) * u for p, q in zip(a, b)); q0 = at
    for n in range(T):
        t = n / FPS
        if t < CORPO:
            while at < q0 + n: at, im = next(G)
            k = next(k for k in reversed(CO) if at >= round((k[0] + a0) * FPS) or k is CO[0]); u = suave(min(1, max(0, (t - k[0]) / (k[1] - k[0])))); o = quadro(im, [mist(a, b, u) for a, b in zip(k[2], k[3])] if isinstance(k[2], list) else mist(k[2], k[3], u))
        else:
            s = t - CORPO; w = int((940 + 40 * s / CARTAO) * (.6 + .4 * min(1, s / .2))) // 2 * 2; h = w * capa.shape[0] // capa.shape[1] // 2 * 2; o = fz.copy(); y, x = 930 - h // 2, (L - w) // 2; o[y - 8:y + h + 8, x - 8:x + w + 8] = 255; o[y:y + h, x:x + w] = cv2.resize(capa, (w, h), interpolation=cv2.INTER_AREA)
        try: ff.stdin.write(o.tobytes())
        except BrokenPipeError: break
    try: ff.stdin.close()
    except BrokenPipeError: pass
    assert ff.wait() == 0; print(N, f"{DUR:.2f} s, {T} quadros, {len(CO)} cortes")
