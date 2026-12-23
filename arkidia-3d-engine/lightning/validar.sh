#!/bin/bash
# Prova se a placa renderiza de verdade: Blender exporta, Godot grava 120 quadros, FFmpeg monta. Sai com 3 se nao houver placa para desenhar.
P="${ARKIDIA_PASTA:-/opt/arkidia}"; M="$(cd "$(dirname "$0")/.." && pwd)"; T=/tmp/validar; mkdir -p "$T"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || { echo "SEM PLACA"; exit 3; }
echo "CPU: $(nproc) | $(free -g | awk '/Mem/{print $2}') GB de memoria | capacidades: $NVIDIA_DRIVER_CAPABILITIES"; df -h /tmp | tail -1
ls /usr/share/vulkan/icd.d /etc/vulkan/icd.d 2>/dev/null | tr '\n' ' '; echo; ldconfig -p | grep -E "libGLX_nvidia|libEGL_nvidia|libnvidia-glvkspirv" || echo "sem bibliotecas graficas da NVIDIA"
if ldconfig -p | grep -q libGLX_nvidia && ! ls /etc/vulkan/icd.d/nvidia* /usr/share/vulkan/icd.d/nvidia* >/dev/null 2>&1; then
  mkdir -p /etc/vulkan/icd.d; echo '{"file_format_version":"1.0.0","ICD":{"library_path":"libGLX_nvidia.so.0","api_version":"1.3.0"}}' > /etc/vulkan/icd.d/nvidia_icd.json; echo "placa registrada no Vulkan"
fi
timeout 60 vulkaninfo --summary 2>&1 | grep -E "deviceName|driverInfo|ERROR" | tee "$T/vk"
grep -qiE "tesla|nvidia" "$T/vk" || { echo "REPROVADO: o Vulkan nao enxerga a placa"; exit 3; }
nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits -l 1 > "$T/gpu" 2>/dev/null & N=$!
timeout 500 python3 -u "$M/godot/rodar.py" --blender "$P/blender/blender" --godot "$P/godot/Godot_v4.8-stable_linux.x86_64" --pasta "$T/t" --limite 400 --referencia "$M/godot/referencia/corredor_blender.mp4" </dev/null | tee "$T/txt"
R=${PIPESTATUS[0]}; kill $N
awk -F, '{s+=$1; if($1>m)m=$1; if($2>v)v=$2} END{if(NR) printf "GPU: media %.0f%%, pico %d%%, memoria de video %d MB\n", s/NR, m, v}' "$T/gpu"
[ "$R" = 0 ] || exit 1
if grep "^Placa:" "$T/txt" | grep -qiE "nvidia|tesla"; then echo "APROVADO: renderizou na placa"; else echo "REPROVADO: caiu na CPU"; exit 3; fi
