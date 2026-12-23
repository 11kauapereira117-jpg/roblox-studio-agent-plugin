# Caixa da producao local: so bibliotecas do sistema (Vulkan por software, tela virtual, ffmpeg). Blender e Godot vem de ARKIDIA_FERRAMENTAS.
FROM ubuntu:26.04
RUN apt-get update -qq && apt-get install -y -qq python3-numpy ffmpeg xvfb xauth mesa-vulkan-drivers libxi6 libxkbcommon0 libsm6 libice6 libxrender1 libxxf86vm1 libxfixes3 libgl1 libegl1 libvulkan1 \
    libxcursor1 libxinerama1 libxrandr2 libasound2t64 libfontconfig1 libdbus-1-3 >/dev/null && rm -rf /var/lib/apt/lists/*
