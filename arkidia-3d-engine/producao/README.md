# Produção de episódios

Um arquivo de roteiro vira um MP4 com narração, legendas, efeitos e música, em um comando:

```
python3 producao/episodio.py episodios/poste/roteiro.json --pasta /abs/trabalho --blender /abs/blender --godot /abs/Godot --voz /abs/modelos [--drive /abs/ARKIDIA] [--tamanho 720x1280,1080x1920] [--exigir-gpu]
```

Pelo celular: `colab/ARKIDIA_PRODUCTION.ipynb`, um botão. O MP4 e o relatório de tempo ficam em `ARKIDIA`; planos prontos e narração em `ARKIDIA/producao`.

- Cada plano tem uma chave (roteiro do plano, duração, motor, texturas, resolução). Só entra na fila o plano cuja imagem mudou ou não terminou. Música, efeitos e legenda só refazem a montagem.
- Mudar qualquer código em `arkidia/` ou `godot/` refaz todos os planos, para não misturar dois visuais no mesmo vídeo.
- Com `--exigir-gpu` (sempre ligado no notebook) a produção para se o Godot abrir na CPU.
- Não há teste de velocidade: o tempo do relatório é o da própria produção, somando sessões interrompidas.

## Roteiro
`planos`: lista na ordem do vídeo. Cada plano dura o tempo da fala. Campos:

| Campo | O que é |
|---|---|
| `cena` | `rua_dia`, `rua_noite`, `corredor_noite`, `sala_noite` |
| `falas` | `quem`, `texto`, `vel` (velocidade), `antes` (pausa em s) |
| `atores` | por nome (`LEO`, `HELENA`, `NINO`, `BIA`, `MONSTRO`): `em` [x, y], `giro`, `acao`, `gesto`, `rosto`, `vira`, `cabeca`, `escala` |
| `cam` | `de`, `ate`, `alvo`, `alvo2`, `lente` [início, fim] = zoom, `foco`, `segue`, `giro`, `tremor` |
| `pisca`, `apaga` | instantes em que a lâmpada do cenário falha ou apaga |
| `sons` | [nome, instante]: batida, grave, susto, rosnado, coracao, grilos, passaros |
| `luz` | `chave`, `contra`, `watts`, `lado`, `base`, `abajur` |

Valores que mudam no plano: `[[0, a], [0.5, b]]` (0 = início, 1 = fim do plano).

**Ações**: parado, andar, correr, sentado. Monstro: rondar, apontar, tocar, encarar, vigiar.
**Gestos**: acenar, bater, medo, abracar, abertos, apontar, boca.
**Rostos**: alegre, atento, pavor, triste, consolo, alivio, duvida, vazio.

Antes de renderizar, rode `godot/validar_episodio.py` (contato físico).
