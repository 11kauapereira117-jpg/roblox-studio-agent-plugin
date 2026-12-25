"""Junta os blocos, poe legenda no estilo aprovado e o som, e confere o arquivo. python3 fecha.py PASTA_BLOCOS SOM.wav PALAVRAS.json INICIO_DA_VOZ QUADROS SAIDA.mp4 [FIM_DA_VOZ, no tempo da narracao]"""
import sys, os, json, subprocess, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__)); bl, som, pal, t0, n, sai = sys.argv[1:7]; fala = float(sys.argv[7]) if len(sys.argv) > 7 else 1e9; t0 = float(t0); n = int(n); dur = n / 24
w = [x for x in json.load(open(pal)) if t0 - .05 <= x[1] and x[2] <= min(t0 + dur + .3, fala)]; g = [[]]
for x in w:
    g[-1].append(x)
    if x[0][-1] in ".,!?" or len(" ".join(y[0] for y in g[-1])) > 22: g.append([])
g = [x for x in g if x]; h = lambda t: "%d:%02d:%05.2f" % (t // 3600, t % 3600 // 60, t % 60)
r = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginV",
     "Style: L,Poppins SemiBold,80,&H00FFFFFF,&H002A1018,&H80000000,0,1,5,2,2,58", "[Events]", "Format: Layer, Start, End, Style, Text"]
for i, x in enumerate(g): fim = min(x[-1][2] + .22, g[i + 1][0][1] if i + 1 < len(g) else 1e9) - t0; r.append(f"Dialogue: 0,{h(max(0, x[0][1] - t0))},{h(min(fim, dur))},L,{' '.join(y[0] for y in x).rstrip('.,')}")
d = tempfile.mkdtemp(); open(d + "/l.ass", "w").write("\n".join(r) + "\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", bl + "/lista.txt", "-i", som, "-vf", f"ass={d}/l.ass:fontsdir={AQUI}/../fontes,format=yuv420p", "-frames:v", str(n), "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-c:a", "aac", "-b:a", "256k", "-t", f"{dur:.3f}", "-movflags", "+faststart", sai], check=True, stdin=subprocess.DEVNULL)
m = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames,width,height", "-of", "csv=p=0", sai], capture_output=True, text=True).stdout.strip(); print("arquivo:", m); assert int(m.split(",")[-1]) == n, "faltam quadros"
p = subprocess.run(["ffmpeg", "-i", sai, "-vf", "blackdetect=d=0.04:pix_th=0.08,freezedetect=n=-62dB:d=0.4", "-af", "loudnorm=print_format=summary", "-f", "null", "-"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stderr
print("\n".join(l.strip() for l in p.splitlines() if any(k in l for k in ("black_start", "freeze_start", "freeze_duration", "Input Integrated", "Input True Peak"))))
