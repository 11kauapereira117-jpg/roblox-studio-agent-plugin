"""Tempo real de cada palavra, ouvido no proprio audio (Parakeet TDT 0.6B v3, CC BY 4.0, roda local pelo sherpa-onnx).

O reconhecedor diz quando cada som comeca; o texto do roteiro diz como a palavra se escreve. Palavras que ele ouviu diferente ficam entre
as vizinhas certas, na proporcao do tamanho."""
import difflib
import re
import unicodedata

import numpy as np


def limpa(p):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", p.lower()).encode("ascii", "ignore").decode())


class Ouvido:
    def __init__(self, pasta):
        import sherpa_onnx as s
        self.r = s.OfflineRecognizer.from_transducer(f"{pasta}/encoder.int8.onnx", f"{pasta}/decoder.int8.onnx", f"{pasta}/joiner.int8.onnx",
                                                     f"{pasta}/tokens.txt", num_threads=2, model_type="nemo_transducer")

    def ouvir(self, a, sr):
        """[(palavra, inicio)] em segundos."""
        st = self.r.create_stream()
        st.accept_waveform(sr, np.concatenate([np.zeros(int(.3 * sr)), a, np.zeros(int(.5 * sr))]).astype(np.float32))
        self.r.decode_stream(st)
        W = []
        for tk, t in zip(st.result.tokens, st.result.timestamps):
            if tk[:1] in (" ", "\u2581") or not W:
                W.append([tk.strip(" \u2581"), t - .3])
            else:
                W[-1][0] += tk
        return [(w, max(0, t)) for w, t in W if limpa(w)]

    def alinhar(self, texto, a, sr):
        """[[palavra, inicio, fim]] do texto e a fracao de letras que o reconhecedor confirmou."""
        P, o = texto.split(), self.ouvir(a, sr)
        dono, letras = [], ""
        for i, p in enumerate(P):
            letras += limpa(p)
            dono += [i] * len(limpa(p))
        ot, ol = [], ""
        for j, (w, t) in enumerate(o):
            q, f = limpa(w), o[j + 1][1] if j + 1 < len(o) else len(a) / sr
            ot += [t + (min(f, t + .09 * len(q)) - t) * k / len(q) for k in range(len(q))]
            ol += q
        sm = difflib.SequenceMatcher(None, letras, ol, autojunk=False)
        x, y = [], []
        for m in sm.get_matching_blocks():
            for k in range(m.size):
                x.append(m.a + k)
                y.append(ot[m.b + k])
        e = np.convolve(np.abs(a), np.ones(480) / 480, "same") > .02
        ini, fim = np.flatnonzero(e)[[0, -1]] / sr
        x, y = [-.5, *x, len(letras)], [ini, *y, fim]
        ts = [float(np.interp(dono.index(i), x, y)) for i in range(len(P))] + [fim]
        ts[0] = min(ts[0], ini)
        return [[p, round(ts[i], 3), round(max(ts[i] + .06, ts[i + 1]), 3)] for i, p in enumerate(P)], (len(x) - 2) / max(1, len(letras))
