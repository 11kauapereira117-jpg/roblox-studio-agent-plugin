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

## Producao autonoma no GitHub Actions

`.github/workflows/arkidia-producao.yml` faz tudo sem navegador nem Colab. Para disparar, altere e envie `pedidos/producao.json`:

    {"episodio": "segunda_voz", "tamanho": "720x1280", "sonda": ""}

1. `preparar`: narracao e exportacao dos cenarios. 2. `plano`: um plano por maquina, ate 18 ao mesmo tempo. 3. `montar`: confere, monta e guarda o MP4
no rascunho de release `video-<episodio>` (e como artefato por 30 dias).

- Cada plano fica no cache pela sua chave: repetir o pedido, ou reexecutar so os jobs que falharam, renderiza apenas o que falta.
- Medido em 22/12/2026, "O poste" (1429 quadros, 720x1280, CPU): 28 min 44 s no total; media de 5,7 s por quadro por maquina (de 2,5 a 10,3).
- ARM (`ubuntu-26.04-arm`): 5,3 s por quadro, sem vantagem. Mac com Metal: a maquina gratuita nao foi atribuida em 15 min; velocidade desconhecida.
- Regras: maquinas padrao sao gratuitas em repositorio publico, mas os termos do GitHub pedem que o uso tenha relacao com o projeto de software do
  repositorio e avisam que uso excessivo pode ser restringido. Renderizar videos todo dia pode ser barrado; nao dependa so disto.

## Narracao gravada

`python producao/narracao.py audio.mp3 episodios/X/roteiro.json [narrador]` corta um audio unico nas falas do roteiro e guarda em `episodios/X/narracao/`.
A `voz.py` usa esses arquivos no lugar da voz sintetica; as falas sem arquivo continuam sinteticas. Confira os cortes no meio de frase.
