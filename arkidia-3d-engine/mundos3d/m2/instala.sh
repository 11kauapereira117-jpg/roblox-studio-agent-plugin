#!/bin/bash
# instala.sh PASTA : prepara a pasta de trabalho com os bonecos e movimentos salvos. Depois: export M2=PASTA
set -e; A="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$1/mov"; cp "$A"/base/*.npz "$1/"; cp "$A"/base/mov/* "$1/mov/"; echo "pronto: $(ls "$1"/*.npz | wc -l) bonecos, $(ls "$1"/mov/*.npz | wc -l) movimentos"
