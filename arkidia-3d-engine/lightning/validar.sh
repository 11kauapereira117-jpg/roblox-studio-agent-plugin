#!/bin/bash
# Prova se a placa renderiza de verdade: Blender exporta, Godot grava 120 quadros, FFmpeg monta. Sai com 3 se cair na CPU.
export ARKIDIA_PASTA="$HOME/arkidia"
M="$HOME/arkidia_projeto/arkidia-3d-engine"; T="$ARKIDIA_PASTA/validar"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || { echo "SEM PLACA"; exit 3; }
echo "CPU: $(nproc) | $(free -g | awk '/Mem/{print $2}') GB de memoria"; df -h "$HOME" | tail -1
ls /usr/share/vulkan/icd.d /etc/vulkan/icd.d 2>/dev/null | tr '\n' ' '; echo; ldconfig -p | grep -E "GLX_nvidia|EGL_nvidia" || echo "sem bibliotecas graficas da NVIDIA"
vulkaninfo --summary 2>&1 | grep -E "deviceName|driverInfo|ERROR" | head
nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits -l 1 > "$T.gpu" 2>/dev/null & N=$!
python3 -u "$M/godot/rodar.py" --blender "$ARKIDIA_PASTA/blender/blender" --godot "$ARKIDIA_PASTA/godot/Godot_v4.8-stable_linux.x86_64" --pasta "$T" --limite 900 --referencia "$M/godot/referencia/corredor_blender.mp4" | tee "$T.txt"
R=${PIPESTATUS[0]}; kill $N
awk -F, '{s+=$1; if($1>m)m=$1; if($2>v)v=$2} END{if(NR) printf "GPU: media %.0f%%, pico %d%%, memoria de video %d MB\n", s/NR, m, v}' "$T.gpu"
[ "$R" = 0 ] || exit 1
if grep "^Placa:" "$T.txt" | grep -qiE "nvidia|tesla"; then echo "APROVADO: renderizou na placa"; else echo "REPROVADO: caiu na CPU"; exit 3; fi
