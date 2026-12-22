"""Render e acabamento: passes em EXR, reducao de ruido (Intel OIDN, opcional), brilho das luzes, vinheta e cor."""
import os
import struct
import subprocess
import time

import bpy
import numpy as np


def configurar(largura, altura, amostras, exposicao=0.0, look="AgX - Medium High Contrast"):
    c = bpy.context.scene
    r = c.render
    r.engine, c.cycles.device, c.cycles.samples = 'CYCLES', 'CPU', amostras
    c.cycles.use_adaptive_sampling, c.cycles.adaptive_threshold = True, .02
    c.cycles.use_denoising = False
    c.cycles.max_bounces, c.cycles.diffuse_bounces, c.cycles.glossy_bounces = 8, 3, 3
    c.cycles.transmission_bounces, c.cycles.volume_bounces, c.cycles.transparent_max_bounces = 4, 0, 8
    c.cycles.sample_clamp_indirect, c.cycles.blur_glossy = 4, 1
    r.resolution_x, r.resolution_y, r.resolution_percentage = largura, altura, 100
    r.use_persistent_data = True
    c.view_settings.view_transform, c.view_settings.look = 'AgX', look
    c.view_settings.exposure = exposicao
    bpy.context.view_layer.cycles.denoising_store_passes = True


def ler_exr(arq):
    """EXR sem compressao gravado pelo Blender -> {canal: matriz float32}."""
    d = open(arq, "rb").read()
    if d[:4] != b"\x76\x2f\x31\x01":
        raise RuntimeError(f"{arq} nao e EXR")
    p, at = 8, {}

    def texto(p):
        f = d.index(b"\0", p)
        return d[p:f].decode(), f + 1
    while d[p]:
        nome, p = texto(p)
        _, p = texto(p)
        n, = struct.unpack_from("<i", d, p)
        at[nome] = d[p + 4:p + 4 + n]
        p += 4 + n
    p += 1
    if at["compression"][0] != 0:
        raise RuntimeError("EXR comprimido")
    x0, y0, x1, y1 = struct.unpack("<4i", at["dataWindow"])
    w, h = x1 - x0 + 1, y1 - y0 + 1
    canais, b, q = [], at["channels"], 0
    while b[q]:
        f = b.index(b"\0", q)
        tipo, = struct.unpack_from("<i", b, f + 1)
        canais.append((b[q:f].decode(), {1: ("<f2", 2), 2: ("<f4", 4), 0: ("<u4", 4)}[tipo]))
        q = f + 17
    linha = sum(t[1] for _, t in canais) * w
    out = {n: np.empty((h, w), np.float32) for n, _ in canais}
    for off in struct.unpack_from(f"<{h}Q", d, p):
        y, n = struct.unpack_from("<2i", d, off)
        if n != linha:
            raise RuntimeError("Linha de EXR inesperada")
        off += 8
        for nome, (t, k) in canais:
            out[nome][y - y0] = np.frombuffer(d, t, w, off)
            off += k * w
    return out


def _rgb(ch, passe, comps):
    achar = [next(k for k in ch if k.endswith(f"{passe}.{c}")) for c in comps]
    return np.stack([ch[k] for k in achar], -1)


def _pfm(arq, m):
    with open(arq, "wb") as f:
        f.write(f"PF\n{m.shape[1]} {m.shape[0]}\n-1.0\n".encode())
        f.write(m[::-1].astype("<f4").tobytes())


def sem_ruido(cor, alb, nor, base):
    exe = os.environ.get("ARKIDIA_OIDN", "")
    if not os.path.isfile(exe):
        print("[ARKIDIA] aviso: OIDN ausente, imagem sem reducao de ruido")
        return cor
    for n, m in (("hdr", cor), ("alb", alb), ("nrm", nor)):
        _pfm(f"{base}_{n}.pfm", m)
    env = dict(os.environ, LD_LIBRARY_PATH=os.path.join(os.path.dirname(os.path.dirname(exe)), "lib"))
    subprocess.run([exe, "--hdr", base + "_hdr.pfm", "--alb", base + "_alb.pfm", "--nrm", base + "_nrm.pfm",
                    "-o", base + "_out.pfm"], check=True, env=env, stdout=subprocess.DEVNULL)
    with open(base + "_out.pfm", "rb") as f:
        f.readline(), f.readline(), f.readline()
        out = np.frombuffer(f.read(), "<f4").reshape(cor.shape)[::-1].copy()
    for n in ("hdr", "alb", "nrm", "out"):
        os.remove(f"{base}_{n}.pfm")
    return out


def _borrar(m, s):
    """Gaussiana por FFT com borda espelhada."""
    k = int(s * 3)
    q = np.pad(m, ((k, k), (k, k), (0, 0)), mode="reflect")
    fy, fx = np.fft.fftfreq(q.shape[0])[:, None], np.fft.rfftfreq(q.shape[1])[None]
    g = np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2))[..., None]
    return np.fft.irfft2(np.fft.rfft2(q, axes=(0, 1)) * g, q.shape[:2], axes=(0, 1))[k:-k, k:-k]


_guardado = {}


def _acabar_rapido(cor, brilho, limiar, vinheta, sat, nevoa, z):
    """Mesma conta de acabar, em 32 bits e com a mascara da vinheta guardada entre quadros."""
    h, w = cor.shape[:2]
    L = np.array([.2126, .7152, .0722], np.float32)
    cor = cor.astype(np.float32)
    if nevoa and z is not None:
        t = np.exp(np.minimum(z, 14).astype(np.float32) * np.float32(-1.6 * nevoa[0]))[..., None]
        cor = cor * t + np.array(nevoa[1], np.float32) * (1 - t)
    H, W = h // 4, w // 4
    ganho = np.clip((cor @ L - limiar) / limiar, 0, 1)[..., None]
    p = np.minimum(cor * ganho, 12)[:H * 4, :W * 4].reshape(H, 4, W, 4, 3).mean((1, 3))
    q = sum(k * _borrar(p, s * h / 4) for s, k in ((.008, .5), (.025, .3), (.07, .2))).astype(np.float32)
    k = (h, w, vinheta)
    if k not in _guardado:
        y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
        _guardado[k] = (1 - vinheta * np.clip((x * x * .55 + y * y * .75), 0, 1.3) ** 1.4).astype(np.float32)[..., None]
    cor = (cor + _ampliar(q, h, w) * np.float32(brilho * 4)) * _guardado[k]
    lum = (cor @ L)[..., None]
    return np.maximum(lum + (cor - lum) * np.float32(sat), 0)


def _ampliar(q, h, w):
    H, W = q.shape[:2]
    y = np.clip((np.arange(h, dtype=np.float32) - 1.5) / 4, 0, H - 1.001)
    x = np.clip((np.arange(w, dtype=np.float32) - 1.5) / 4, 0, W - 1.001)
    i, j = y.astype(int), x.astype(int)
    fy, fx = (y - i).astype(np.float32)[:, None, None], (x - j).astype(np.float32)[None, :, None]
    q = q[:, j] * (1 - fx) + q[:, j + 1] * fx
    return q[i] * (1 - fy) + q[i + 1] * fy


def acabar(cor, brilho=.10, limiar=1.4, vinheta=.28, sat=1.10, rapido=False, nevoa=None, z=None):
    if rapido:
        return _acabar_rapido(cor, brilho, limiar, vinheta, sat, nevoa, z)
    h, w = cor.shape[:2]
    lum = cor @ np.array([.2126, .7152, .0722])
    forte = np.minimum(cor * np.clip((lum - limiar) / limiar, 0, 1)[..., None], 12)
    sigmas = [(s * h, k) for s, k in ((.008, .5), (.025, .3), (.07, .2))]
    for s, k in sigmas:
        cor = cor + brilho * k * 4 * _borrar(forte, s)
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    cor = cor * (1 - vinheta * np.clip((x * x * .55 + y * y * .75), 0, 1.3) ** 1.4)[..., None]
    lum = (cor @ np.array([.2126, .7152, .0722]))[..., None]
    return np.maximum(lum + (cor - lum) * sat, 0)


def renderizar(destino, **k):
    """Renderiza o frame atual e grava o PNG final em destino (caminho absoluto)."""
    c = bpy.context.scene
    r = c.render
    base = os.path.splitext(destino)[0]
    f = r.image_settings
    if hasattr(f, "media_type"):
        f.media_type = 'MULTI_LAYER_IMAGE'
    f.file_format, f.color_depth, f.exr_codec = 'OPEN_EXR_MULTILAYER', '32', 'NONE'
    if hasattr(f, "use_exr_interleave"):
        f.use_exr_interleave = True              # um arquivo de parte unica, que ler_exr entende
    r.filepath = base + "_passes.exr"
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    t1 = time.time()
    ch = ler_exr(base + "_passes.exr")
    os.remove(base + "_passes.exr")
    if any("Denoising Albedo" in n for n in ch):
        img = sem_ruido(_rgb(ch, "Noisy Image" if any("Noisy Image" in n for n in ch) else "Combined", "RGB"),
                        _rgb(ch, "Denoising Albedo", "RGB"), _rgb(ch, "Denoising Normal", "XYZ"), base)
    else:
        img = _rgb(ch, "Combined", "RGB")
    t2 = time.time()
    z = next((v for n, v in ch.items() if n.endswith("Depth.Z") or n.endswith("Depth.V")), None)
    img = acabar(img, z=z, **k)
    h, w = img.shape[:2]
    im = bpy.data.images.new("Final", w, h, float_buffer=True)
    im.pixels.foreach_set(np.dstack([img, np.ones((h, w))])[::-1].astype(np.float32).ravel())
    if hasattr(f, "media_type"):
        f.media_type = 'IMAGE'
    f.file_format, f.color_mode, f.color_depth = 'PNG', 'RGB', '8'
    f.compression = 0 if k.get("rapido") else 15
    im.save_render(destino, scene=c)
    bpy.data.images.remove(im)
    t3 = time.time()
    print("[ARKIDIA] quadro salvo", destino)
    return dict(render=t1 - t0, ruido=t2 - t1, final=t3 - t2)
