"""troca_gancho22.py VIDEO.mp4 ANTES.json NOVO.json NARRACAO PASTA_DOS_BLOCOS FONTE.ttf SAIDA.mp4 SEGUNDO
Troca so o comeco de um video pronto. SEGUNDO = corte (tem de ser quadro-chave do VIDEO). A imagem dali em diante e copiada, sem recodificar; o som novo entra com o mesmo ganho e e emendado
no trecho igual, e os pacotes seguintes tambem sao copiados. O original nao e tocado. ANTES.json e NOVO.json sao os arquivos de cenas inteiros; PASTA tem so os blocos novos."""
import glob, hashlib, json, os, shutil, subprocess as sp, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__)); FA = 1024 / 48000
ff = lambda *a: sp.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
prova = lambda *a: sp.run(["ffprobe", "-v", "error", "-select_streams", "v", *map(str, a)], capture_output=True, text=True, check=True).stdout


def pacotes(d):
    """Separa um AAC (ADTS) nos seus pacotes."""
    p = 0; q = []
    while p + 7 <= len(d): t = ((d[p + 3] & 3) << 11) | (d[p + 4] << 3) | (d[p + 5] >> 5); assert t > 7, "AAC invalido"; q.append(d[p:p + t]); p += t
    return q


def somas(f, trilha): return [x.split(",")[-1].strip() for x in sp.run(["ffmpeg", "-v", "error", "-i", f, "-map", trilha, "-c", "copy", "-f", "framemd5", "-"], capture_output=True, text=True, check=True).stdout.splitlines() if x[:1] != "#"]


def main(video, antes, novo, narr, pasta, fonte, sai, seg):
    import numpy as np, soundfile as sf
    sys.path[:0] = [AQUI, AQUI + "/../v21", AQUI + "/../v20", AQUI + "/../v17"]; import som22; from fecha17 import legenda
    assert os.path.abspath(video) != os.path.abspath(sai), "a saida nao pode ser o original"; nq = round(float(seg) * 30); tc = nq / 30; T = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(sai)))
    try:
        K = [float(x.split(",")[0]) for x in prova("-show_entries", "packet=pts_time,flags", "-read_intervals", f"%+{tc + 2}", "-of", "csv=p=0", video).split() if ",K" in x]; assert any(abs(x - tc) < .002 for x in K), f"{tc} nao e quadro-chave: {K}"
        A, B = json.load(open(antes)), json.load(open(novo)); w, h = map(int, prova("-show_entries", "stream=width,height", "-of", "csv=p=0", video).strip().split(","))
        ff("-i", video, "-vn", "-c:a", "pcm_f32le", T + "/o.wav"); o, sr = sf.read(T + "/o.wav"); a, b = som22.montar(A, narr)[0], som22.montar(B, narr)[0]
        i0 = int((tc + 1) * sr); L = 3 * sr; at = int(np.correlate(o[i0:i0 + L, 0], a[i0 + 2000:i0 + L - 2000, 0], "valid").argmax()) - 2000                         # atraso do limitador
        O, X = o[i0:i0 + 40 * sr], a[i0 - at:i0 - at + 40 * sr]; n = min(len(O), len(X)); O, X = O[:n], X[:n]; g = float((O * X).sum() / (X ** 2).sum()); ig = float(np.corrcoef(O[:, 0], X[:, 0])[0, 1]); assert ig > .98, f"som nao bate com o video ({ig:.3f})"
        fim = int((tc + 3) * sr); sf.write(T + "/b.wav", b[:fim] * g, sr, subtype="FLOAT"); ff("-i", T + "/b.wav", "-af", "alimiter=limit=0.80:attack=3:release=60:level=false", "-c:a", "pcm_f32le", T + "/bl.wav"); bl = sf.read(T + "/bl.wav")[0]
        x0, x1 = int((tc - .09) * sr), int((tc - .01) * sr); k = np.linspace(0, np.pi / 2, x1 - x0)[:, None]; m = o[:fim].copy(); m[:x0] = bl[:x0]; m[x0:x1] = bl[x0:x1] * np.cos(k) + o[x0:x1] * np.sin(k); sf.write(T + "/m.wav", m, sr)
        ff("-i", T + "/m.wav", "-c:a", "aac", "-b:a", "192k", T + "/n.aac"); ff("-i", video, "-vn", "-c:a", "copy", T + "/v.aac"); N, V = (pacotes(open(T + x, "rb").read()) for x in ("/n.aac", "/v.aac")); c = int((tc + .24) / FA); open(T + "/a.aac", "wb").write(b"".join(N[:c] + V[c:]))
        os.makedirs(T + "/f"); shutil.copy(fonte, T + "/f/"); legenda(B["legendas"], 1080, 1920, T + "/l.ass"); open(T + "/b.txt", "w").write("".join(f"file '{os.path.abspath(x)}'\n" for x in sorted(glob.glob(pasta + "/[0-9]*.mp4"))))
        ff("-f", "concat", "-safe", "0", "-i", T + "/b.txt", "-vf", f"ass={T}/l.ass:fontsdir={T}/f,scale={w}:{h}:flags=lanczos,format=yuv420p", "-r", "30", "-frames:v", nq, "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-maxrate", "8M", "-bufsize", "16M", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", T + "/g.mp4")
        ff("-ss", tc + .001, "-i", video, "-an", "-c", "copy", "-avoid_negative_ts", "make_zero", "-video_track_timescale", "15360", T + "/r.mp4"); open(T + "/c.txt", "w").write(f"file '{T}/g.mp4'\nfile '{T}/r.mp4'\n")
        ff("-f", "concat", "-safe", "0", "-i", T + "/c.txt", "-c", "copy", T + "/i.mp4"); ff("-i", T + "/i.mp4", "-itsoffset", -FA, "-i", T + "/a.aac", "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", sai)
        va, vb, sa, sb = somas(video, "0:v"), somas(sai, "0:v"), somas(video, "0:a"), somas(sai, "0:a"); r = {"quadros": len(vb), "imagem_igual_apos_corte": va[nq:] == vb[nq:], "som_igual_apos_emenda": sa[c + 1:] == sb[c + 1:], "ganho": round(g, 3), "igualdade_som": round(ig, 4)}
        print(json.dumps(r)); assert len(va) == len(vb) and r["imagem_igual_apos_corte"] and r["som_igual_apos_emenda"], "o resto do video mudou"
    finally: shutil.rmtree(T)


if __name__ == "__main__": main(*sys.argv[1:])
