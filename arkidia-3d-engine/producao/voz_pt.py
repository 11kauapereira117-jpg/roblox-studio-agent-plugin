"""Narracao em portugues com a Supertonic 3 (local, gratuita): grava as falas do roteiro em episodios/NOME/narracao, que o voz.py ja usa.

python voz_pt.py episodios/NOME /abs/pasta_do_modelo [voz=5] [velocidade=1.0]
Modelo: github.com/k2-fsa/sherpa-onnx, versao "tts-models", arquivo sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 (pip install sherpa-onnx)."""
import json
import os
import sys

import numpy as np
import sherpa_onnx as s
import soundfile as sf

ep, d = sys.argv[1], os.path.abspath(sys.argv[2]) + "/"
m = s.OfflineTtsSupertonicModelConfig(tts_json=d + "tts.json", unicode_indexer=d + "unicode_indexer.bin", voice_style=d + "voice.bin", **{n: f"{d}{n}.int8.onnx" for n in ("duration_predictor", "text_encoder", "vector_estimator", "vocoder")})
t = s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=m, num_threads=4)))
os.makedirs(ep + "/narracao", exist_ok=True)
for p in json.load(open(ep + "/roteiro.json"))["planos"]:
    for i, f in enumerate(p.get("falas", [])):
        g = s.GenerationConfig()
        g.sid, g.num_steps, g.speed, g.extra = int(sys.argv[3]) if len(sys.argv) > 3 else 5, 16, float(sys.argv[4]) if len(sys.argv) > 4 else 1.0, {"lang": "pt"}
        a = t.generate(f["texto"], g)
        sf.write(f"{ep}/narracao/{p['id']}_{i}.flac", np.array(a.samples), a.sample_rate)
