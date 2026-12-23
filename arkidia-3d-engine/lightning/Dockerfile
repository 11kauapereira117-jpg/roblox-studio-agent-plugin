# Ambiente pronto do ARKIDIA: Blender, Godot, FFmpeg, Vulkan, Python da voz e modelos. So programas livres; nada do projeto e nenhuma chave.
# Construido pelo GitHub (.github/workflows/arkidia-imagem.yml) a partir da pasta arkidia-3d-engine.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive ARKIDIA_PASTA=/opt/arkidia PIP_BREAK_SYSTEM_PACKAGES=1 NVIDIA_DRIVER_CAPABILITIES=all
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends git ca-certificates curl python3 python3-pip procps vulkan-tools mesa-vulkan-drivers xz-utils xvfb weston ffmpeg gh </dev/null >/dev/null
RUN --mount=type=bind,source=.,target=/m cp -r /m /tmp/motor && cd /tmp/motor/producao \
 && python3 -u ../godot/colab.py --so-instalar </dev/null \
 && python3 -u -c "import colab; colab.instalar_voz('/opt/arkidia')" \
 && rm -rf /tmp/motor /root/.cache /opt/arkidia/godot/g.zip /var/lib/apt/lists/*
RUN /opt/arkidia/blender/blender -b --version | head -1 && /opt/arkidia/godot/Godot_v4.8-stable_linux.x86_64 --version && ffmpeg -version | head -1 && /opt/arkidia/python/bin/python -c "import kokoro_onnx, sherpa_onnx, scipy, soundfile"
