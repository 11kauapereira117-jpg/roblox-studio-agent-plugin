#!/bin/bash
# Prepara o Studio uma vez so (na maquina gratuita, sem placa). Tudo fica na pasta permanente; repetir nao baixa nada de novo.
set -e
export ARKIDIA_PASTA="$HOME/arkidia" DEBIAN_FRONTEND=noninteractive NEEDRESTART_SUSPEND=1
M="$HOME/arkidia_projeto/arkidia-3d-engine"
mkdir -p "$ARKIDIA_PASTA"
sudo apt-get update -qq
sudo apt-get install -y -qq vulkan-tools mesa-vulkan-drivers >/dev/null
sudo -E python3 -u "$M/godot/colab.py" --so-instalar
sudo chown -R "$(id -u):$(id -g)" "$ARKIDIA_PASTA"
cd "$M/producao" && python3 -u -c "import colab, os; colab.instalar_voz(os.environ['ARKIDIA_PASTA'])"
. /etc/os-release; echo "Sistema: $PRETTY_NAME"; ffmpeg -version | head -1; "$ARKIDIA_PASTA/blender/blender" --version | head -1
du -sh "$ARKIDIA_PASTA"; echo INSTALADO
