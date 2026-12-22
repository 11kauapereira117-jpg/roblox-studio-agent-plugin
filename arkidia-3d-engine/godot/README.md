# Protótipo Godot (segundo motor)

Independente: lê os personagens e cenários aprovados do motor Blender e não altera nada nele.

| Arquivo | Função |
|---|---|
| `exportar.py` | Blender → `cena.glb` (cenário, esqueletos, animação), `rosto.glb` (um rosto por quadro), câmera, luzes e névoa |
| `materiais.py`, `ruido.py` | traduzem os nós de material em poucos shaders; o ruído é idêntico ao do Blender |
| `projeto/` | cena Godot 4.8: 8 luzes + painel aceso, sombras suaves, névoa volumétrica, SDFGI, SSR, brilho, foco, AgX |
| `calibrar_cor.py` | ajusta `projeto/cor.json` a partir de pares de quadros Godot/Blender |
| `rodar.py` | tudo em um comando: exporta, grava com o Movie Maker Mode, mede, monta o MP4 e o comparativo |
| `colab.py` + `../colab/ARKIDIA_GODOT.ipynb` | teste em GPU real |

Medido em CPU (4 núcleos, Vulkan por software), corredor, 120 quadros em 720x1280: 3,47 s por quadro.
Validado só no corredor. Rua e sala ainda não foram convertidas.
