# Godot: renderizador principal

Lê os personagens e cenários aprovados do motor Blender, que continua funcionando como backup.

| Arquivo | Função |
|---|---|
| `exportar.py` | Blender → `cena.glb` (cenário, esqueletos, animação), `rosto.glb` (um rosto por expressão, reaproveitado), câmera, luzes e névoa |
| `materiais.py`, `ruido.py` | traduzem os nós de material em poucos shaders; o ruído é idêntico ao do Blender |
| `projeto/` | cena Godot 4.8: 8 luzes + painel aceso, sombras suaves, névoa volumétrica, SDFGI, SSR, brilho, foco, AgX |
| `calibrar_cor.py` | ajusta `projeto/cor_<cenario>.json` a partir de pares de quadros Godot/Blender |
| `rodar.py` | tudo em um comando: exporta, grava com o Movie Maker Mode, mede, monta o MP4 e o comparativo |
| `colab.py` + `../colab/ARKIDIA_GODOT.ipynb` | teste de velocidade em GPU real (já feito) |
| `exportar_episodio.py` | exporta um grupo (cenário + hora) de um episódio |
| `validar_episodio.py` | mede membros atravessando cenário, chão ou outro corpo, plano a plano |

Medido em CPU (4 núcleos, Vulkan por software), corredor, 120 quadros em 720x1280: 3,47 s por quadro.
Corredor, rua e sala convertidos, cada um com a própria correção de cor. Episódios: veja `../producao/README.md`.
