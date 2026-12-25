"""fecha17.py CENAS.json PASTA_DOS_BLOCOS FONTE.ttf SAIDA.mp4 [NARRACAO] : junta os blocos, poe legenda, musica e efeitos (tudo lido do MESMO arquivo de cenas) e mixa em -15 LUFS.
"legendas": [[ini, fim, "DUAS A *QUATRO* PALAVRAS"]] (asterisco = palavra colorida) | "som": mesmo formato das pistas do som12 | confere quadros, preto, congelado e volume no fim."""
import glob, json, os, re, shutil, subprocess, sys, tempfile
import soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI + "/../v12"]
import som12
roda = lambda *c: subprocess.run(["ffmpeg", "-v", "error", "-y", *c], check=True)
hora = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"


def legenda(L, w, h, arq):
    e = h / 1920; cab = f"[Script Info]\nPlayResX: {w}\nPlayResY: {h}\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,ScaleX,Spacing,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: L,Anton,{128 * e:.0f},&H00FFFFFF,&H00201410,&H80000000,0,106,{1.5 * e:.1f},1,{9 * e:.1f},{4 * e:.1f},2,20,20,{400 * e:.0f}\n[Events]\nFormat: Layer,Start,End,Style,Text\n"
    for a, b, t in L:
        assert 1 <= len(t.split()) <= 4 and "|" not in t, f"legenda fora da regra (1 linha, ate 4 palavras): {t}"
        t = re.sub(r"\*(.+?)\*", r"{\\1c&H29C4FF&}\1{\\1c&HFFFFFF&}", t); cab += f"Dialogue: 0,{hora(a)},{hora(b)},L,{{\\fscx88\\fscy88\\t(0,90,\\fscx108\\fscy102)}}{t}\n"
    open(arq, "w").write(cab)


def lufs(arq):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-i", arq, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; s = s[s.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", s)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", s)[1])


def main(cenas, pasta, fonte, sai, narr=None):
    C = json.load(open(cenas)); T = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(sai))); q = round(C["dur"] * 30)
    try:
        B = sorted(glob.glob(pasta + "/[0-9]*.mp4")); open(T + "/l.txt", "w").write("".join(f"file '{os.path.abspath(b)}'\n" for b in B)); roda("-f", "concat", "-safe", "0", "-i", T + "/l.txt", "-c", "copy", T + "/v.mp4")
        w, h, n = map(int, subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=width,height,nb_read_packets", "-of", "csv=p=0", T + "/v.mp4"], capture_output=True, text=True).stdout.strip().split(",")); assert n == q, f"quadros {n}, esperado {q}"
        os.makedirs(T + "/f"); shutil.copy(fonte, T + "/f/"); legenda(C["legendas"], w, h, T + "/l.ass")
        t, cat = som12.montar(C["som"], [], C["dur"], narr); sf.write(T + "/s.wav", t, som12.SR); alvo = -15.0; g = alvo - lufs(T + "/s.wav")[0]
        for _ in range(3): roda("-i", T + "/s.wav", "-af", f"volume={g:.2f}dB,alimiter=limit=0.80:attack=3:release=60:level=false", "-ar", "48000", T + "/m.wav"); g += alvo - lufs(T + "/m.wav")[0]
        roda("-i", T + "/v.mp4", "-i", T + "/m.wav", "-vf", f"ass={T}/l.ass:fontsdir={T}/f,format=yuv420p", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(C["dur"]), sai)
        d = subprocess.run(["ffmpeg", "-hide_banner", "-i", sai, "-vf", "blackdetect=d=0.05,freezedetect=n=0.0005:d=0.25", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        i, p = lufs(sai); print(json.dumps({"tela": f"{w}x{h}", "quadros": n, "LUFS": i, "pico_dBTP": p, "preto": d.count("black_start"), "congelado": d.count("freeze_start")}))
        open(sai[:-4] + "_creditos.txt", "w").write("\n".join(sorted({f"\"{cat[m[2]]['titulo']}\" por {cat[m[2]]['autor']}, licenca {cat[m[2]]['licenca']}: {cat[m[2]]['origem']}" for m in C["som"].get("musica", []) if cat[m[2]]["licenca"] != "CC0"})) + "\n")
    finally: shutil.rmtree(T)


if __name__ == "__main__": main(*sys.argv[1:])
