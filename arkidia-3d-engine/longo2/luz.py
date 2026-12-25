"""limpa o granulado da luz calculada e grava no formato do desenho: python3 luz.py PASTA NOME HORA..."""
import sys, numpy as np, cv2
p, n = sys.argv[1:3]
for h in sys.argv[3:]:
    x = np.load(f"{p}/{n}_{h}.npy").astype(np.float32); m = (x.sum(2) > 1e-5).astype(np.float32); y = np.minimum(x, 6)
    for s in (1.0, 1.6): w = cv2.GaussianBlur(m, (0, 0), s); b = cv2.GaussianBlur(y * m[..., None], (0, 0), s) / np.maximum(w, 1e-3)[..., None]; y = np.where(m[..., None] > 0, b, b); m = np.maximum(m, (w > .02).astype(np.float32))
    np.dstack([y, np.ones(y.shape[:2], np.float32)]).astype(np.float16).tofile(f"{p}/{n}_{h}.luz"); print(h, y.shape, float(y.mean()))
