"""render21.py LIB CENAS.json SAIDA LARGxALT [--np 4] [--lote 260] [--so 0,29] [--so-cenas]   (dentro da caixa, GODOT definido)
Corta o video em blocos nas trocas de plano. Bloco que nao mudou vem do cache; os outros vao em lotes: um Godot aberto desenha varios blocos seguidos.
Se um lote cair no meio, os blocos completos sao aproveitados e o resto volta para a fila (ate 3 vezes). --so-cenas: motor mudou, mas de um jeito que nao altera os blocos prontos."""
import argparse, glob, hashlib, json, math, os, shutil, signal, subprocess, sys, threading, time
AQUI = os.path.dirname(os.path.abspath(__file__)); LUZ = "curves=master='0/0.01 0.10/0.115 0.36/0.385 0.78/0.800 1/0.975',eq=saturation=1.06"; QUENTE = 2


def blocos(C):
    """[(primeiro, ultimo quadro, indice do plano)]"""
    t = [round(p["t"] * 30) for p in C["planos"]] + [round(C["dur"] * 30)]; B = []
    for i, (a, b) in enumerate(zip(t, t[1:])):
        n = max(1, math.ceil((b - a) / 48)); B += [(a + (b - a) * k // n, a + (b - a) * (k + 1) // n - 1, i) for k in range(n)]
    return B


def chave(C, b, motor, tam):
    """Tudo o que decide a imagem do bloco: o plano dele, o comeco do seguinte, a voz do trecho e o motor. Legenda e som ficam de fora."""
    a, z, i = b; P = C["planos"]; geral = {k: v for k, v in C.items() if k not in ("planos", "legendas", "som", "voz", "dur")}
    fim = P[i + 1]["t"] if i + 1 < len(P) else C["dur"]; ini = round(P[i]["t"] * 30)
    j = i
    while j and any(g.get("continua") for g in P[j].get("gente", {}).values()): j -= 1          # plano que continua o anterior muda quando o anterior muda
    limpo = [{k: v for k, v in p.items() if k != "nivel"} for p in P[j:i + 1]]
    return hashlib.sha256(json.dumps([a, z, limpo, fim, geral, C.get("voz", [])[max(0, ini - 30):round(fim * 30) + 30], motor, tam], sort_keys=True).encode()).hexdigest()[:20]


def lotes(B, C, alvo, np_=4):
    """Junta blocos do mesmo mundo ate `alvo` quadros; os maiores primeiro, para as maquinas acabarem juntas."""
    alvo = min(alvo, max(48, math.ceil(sum(b[1] - b[0] + 1 for b in B) / np_))); L = []; at = []; n = 0
    for b in sorted(B, key=lambda b: (C["planos"][b[2]].get("mundo", "geladeira"), b[0])):
        q = b[1] - b[0] + 1
        if at and n + q > alvo * 1.1: L.append(at); at = []; n = 0
        at.append(b); n += q
    if at: L.append(at)
    return sorted(L, key=lambda l: -sum(b[1] - b[0] for b in l))


def digital(pastas):
    h = hashlib.sha256()
    for p in pastas:
        for f in sorted(glob.glob(p + "/**", recursive=True)):
            if os.path.isfile(f) and not f.endswith((".import", ".uid")): h.update(os.path.relpath(f, p).encode()); h.update(open(f, "rb").read())
    return h.hexdigest()


def vigia(p, log, avi, limite):
    """O Godot com erro de programa nao fecha: grava para sempre e enche o disco. Aqui ele e encerrado na hora (so o grupo deste processo)."""
    t = time.time(); motivo = ""
    while p.poll() is None:
        time.sleep(1); txt = open(log, errors="replace").read(200000)
        if "Parse Error" in txt or "Failed to load script" in txt: motivo = "SCRIPT ERROR: programa nao abriu"
        elif shutil.disk_usage(os.path.dirname(log)).free < 250e6: motivo = "SCRIPT ERROR: disco cheio"
        elif time.time() - t > limite: motivo = "tempo esgotado"
        if motivo:
            os.killpg(p.pid, signal.SIGKILL); p.wait(); open(log, "a").write("\n" + motivo + "\n"); return


def main():
    A = argparse.ArgumentParser(); [A.add_argument(k) for k in ("lib", "cenas", "saida", "tam")]; A.add_argument("--np", type=int, default=4); A.add_argument("--lote", type=int, default=260); A.add_argument("--so", default=""); A.add_argument("--so-cenas", action="store_true"); A.add_argument("--cena", default=AQUI + "/projeto/cena21.gd"); a = A.parse_args()
    assert a.np <= 4, "mais de 4 desenhos ao mesmo tempo reinicia a maquina"
    a.lib, a.cenas = os.path.abspath(a.lib), os.path.abspath(a.cenas); T0 = time.time(); O = os.path.abspath(a.saida); K = O + "/cache"; os.makedirs(K, exist_ok=True); C = json.load(open(a.cenas)); pj = O + "/proj"; shutil.rmtree(pj, ignore_errors=True)
    r = subprocess.run(["bash", AQUI + "/monta.sh", pj, a.cena], capture_output=True, text=True); assert "SCRIPT ERROR" not in r.stdout, r.stdout; w, h = a.tam.split("x"); f = pj + "/project.godot"; s = open(f).read().replace("viewport_width=720", "viewport_width=" + w).replace("viewport_height=1280", "viewport_height=" + h); open(f, "w").write(s)
    motor = digital([pj, a.lib]); m_ = O + "/motor.txt"
    if a.so_cenas and os.path.exists(m_): motor = open(m_).read()
    open(m_, "w").write(motor); B = blocos(C); so = {int(x) for x in a.so.split(",") if x}; B = [b for b in B if not so or b[0] in so]; chaves = {b: chave(C, b, motor, a.tam) for b in B}
    nome = lambda b: f"{b[0]:05d}"; pronto = lambda b: os.path.exists(f"{K}/{chaves[b]}.mp4"); falta = [b for b in B if not pronto(b)]; fila = lotes(falta, C, a.lote, a.np); trava = threading.Lock(); vezes = {}; R = {"blocos": len(B), "do_cache": len(B) - len(falta), "aberturas": 0, "refeitos": 0, "quadros": sum(b[1] - b[0] + 1 for b in falta), "erros": []}; t_prep = time.time() - T0
    amb = dict(os.environ, LP_NUM_THREADS="1")

    def roda(k, L):
        W = f"{O}/lote{k:03d}"; shutil.rmtree(W, ignore_errors=True); shutil.copytree(pj, W); q = []; onde = {}
        for b in L: q += [b[0]] * QUENTE; onde[b] = len(q); q += range(b[0], b[1] + 1)
        log = f"{O}/lote{k:03d}.log"
        with open(log, "w") as g: vigia(subprocess.Popen(["xvfb-run", "-a", os.environ["GODOT"], "--path", W, "--rendering-method", "gl_compatibility", "--rendering-driver", "opengl3", "--audio-driver", "Dummy", "--write-movie", W + "/v.avi", "--fixed-fps", "30", "--", "--lib", a.lib, "--cenas", a.cenas, "--med", W + "/m.json", "--ini", "0", "--fim", str(len(q) - 1), "--lista", ",".join(map(str, q))], stdout=g, stderr=subprocess.STDOUT, env=amb, start_new_session=True), log, W + "/v.avi", 60 + 12 * len(q))
        ruim = [l for l in open(log, errors="replace") if "SCRIPT ERROR" in l or "SHADER ERROR" in l]
        for b in L:
            n = b[1] - b[0] + 1; i = onde[b] + 2; tmp = f"{W}/{nome(b)}.mp4"                       # +2: o gravador do Godot comeca dois quadros antes
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", W + "/v.avi", "-vf", f"trim=start_frame={i}:end_frame={i + n},setpts=N/30/TB,{LUZ},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-r", "30", "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-threads", "1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmp])
            c = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", tmp], capture_output=True, text=True).stdout.strip()
            if c == str(n) and not ruim: os.replace(tmp, f"{K}/{chaves[b]}.mp4")
        with trava: R["erros"] += ruim[:2]
        shutil.rmtree(W, ignore_errors=True); return bool(ruim)

    def maquina():
        while True:
            with trava:
                if not fila: return
                L = fila.pop(0); k = R["aberturas"]; R["aberturas"] += 1
            ruim = roda(k, L)
            resto = [b for b in L if not pronto(b)]
            with trava:
                for b in resto: vezes[b] = vezes.get(b, 0) + 1
                de_novo = [] if ruim else [b for b in resto if vezes[b] < 3]                       # erro de programa nao se cura repetindo
                if de_novo: R["refeitos"] += len(de_novo); fila.append(de_novo)
    M = [threading.Thread(target=maquina) for _ in range(a.np)]; [m.start() for m in M]; [m.join() for m in M]; shutil.rmtree(pj, ignore_errors=True)
    for f in glob.glob(O + "/[0-9]*.mp4"): os.remove(f)                                                 # sao so atalhos: o desenho mora em cache/
    ok = [b for b in B if pronto(b)]; [os.link(f"{K}/{chaves[b]}.mp4", f"{O}/{nome(b)}.mp4") for b in ok]
    R.update(faltando=[b[0] for b in B if b not in ok], preparo_s=round(t_prep, 1), total_s=round(time.time() - T0, 1)); print(json.dumps(R)); json.dump(R, open(O + "/relatorio.json", "w")); sys.exit(1 if R["faltando"] else 0)


if __name__ == "__main__": main()
