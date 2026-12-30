"""Fechamento de cor. fecha = cinema (sombra funda e quente, luz que vaza, recorte nitido); antigo = o de antes. python cor2.py ENTRADA.png SAIDA.png"""
import numpy as np
from scipy.ndimage import gaussian_filter as gf, zoom
def antigo(I): H, W = I.shape[:2]; I = np.clip((I - .5) * 1.16 + .5, 0, 1); g = I.mean(2, keepdims=True); I = np.clip(g + (I - g) * 1.16, 0, 1); yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; return I * (1 - .16 * np.clip(xx ** 2 + yy ** 2 - .7, 0, 1.3))[..., None]
def fecha(I):
    H, W = I.shape[:2]; I = np.clip(I, 0, 1); p = I[::6, ::6]; b = np.clip(p - .74, 0, 1) * 1.6; b = sum(gf(b, (s, s, 0)) * k for s, k in ((W / 6 * .012, .55), (W / 6 * .05, .5))); b = np.stack([zoom(b[..., c], (H / b.shape[0], W / b.shape[1]), order=1)[:H, :W] for c in range(3)], -1); I = 1 - (1 - I) * (1 - np.clip(b * [1.1, .92, .75], 0, 1))
    L = I @ np.array([.2126, .7152, .0722]); L2 = np.clip(L - .035, 0, 1) / .965; L2 = L2 ** .92 * .6 + (L2 * L2 * (3 - 2 * L2)) * .4; I = I * (L2 / (L + 1e-4))[..., None]; g = (I @ np.array([.3, .59, .11]))[..., None]; I = g + (I - g) * 1.08; so = np.clip(1 - g * 3.2, 0, 1); I = I + so * np.array([.030, .008, .014]); I = I + (I - gf(I, (W * .0016, W * .0016, 0))) * .30
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; return np.clip(I * (1 - .18 * np.clip(xx ** 2 * .8 + yy ** 2 - .45, 0, 1.4))[..., None], 0, 1).astype(np.float32)
def suave(I):                                                                  # luz contida: sem brilho vazando, claro comprimido; amarelo e branco nao estouram (ordem do dono, 30/12/2026)
    H, W = I.shape[:2]; I = np.clip(I, 0, 1); m = I.max(2, keepdims=True); j = .70; k = np.where(m > j, j + (.93 - j) * (1 - np.exp(-(m - j) / (.93 - j))), m); I = I * k / np.maximum(m, 1e-4); I = I * np.array([1.02, 1., .955]); g = (I @ np.array([.3, .59, .11]))[..., None]; I = g + (I - g) * 1.06; I = I + (I - gf(I, (W * .0014, W * .0014, 0))) * .18
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; return np.clip(I * (1 - .14 * np.clip(xx ** 2 * .8 + yy ** 2 - .45, 0, 1.4))[..., None], 0, .955).astype(np.float32)
if __name__ == "__main__":
    import sys; from PIL import Image; Image.fromarray((fecha(np.asarray(Image.open(sys.argv[1]).convert("RGB")) / 255.) * 255).astype("uint8")).save(sys.argv[2])
