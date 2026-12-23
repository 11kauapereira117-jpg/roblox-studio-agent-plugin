# Produção de episódios

Um arquivo de roteiro vira um MP4 com narração, legendas, efeitos e música, em um comando:

```
python3 producao/episodio.py episodios/poste/roteiro.json --pasta /abs/trabalho --blender /abs/blender --godot /abs/Godot --voz /abs/modelos [--drive /abs/ARKIDIA] [--tamanho 720x1280,1080x1920] [--exigir-gpu]
```

Pelo celular: `colab/ARKIDIA_PRODUCTION.ipynb`, um botão. O MP4 e o relatório de tempo ficam em `ARKIDIA`; planos prontos e narração em `ARKIDIA/producao`.

- Cada plano tem uma chave. No GitHub ela é a própria imagem (`digitais.json`: poses, malhas, materiais, luzes e câmera que aparecem naqueles quadros), então mexer no motor ou noutro personagem não invalida o que já está pronto; no Colab ela usa roteiro, duração, motor, texturas e resolução. Só entra na fila o plano cuja imagem mudou ou não terminou. Música, efeitos e legenda só refazem a montagem.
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

    {"episodio": "segunda_voz", "tamanho": "720x1280"}

1. `preparar`: narração e divisão do trabalho em até 18 lotes de tempo parecido (`episodio.dividir`). 2. `lote`: cada máquina exporta só os seus planos, abre o Godot uma vez e guarda cada plano pronto num rascunho de release (`quadros-<episodio>-720`). 3. `montar`: confere, monta e guarda o MP4
no rascunho de release `video-<episodio>` (e como artefato por 30 dias).

- Cada plano fica guardado pela sua chave: repetir o pedido, ou reexecutar so os jobs que falharam, renderiza apenas o que falta.
- TURBO, medido por etapa do Godot na CPU: suavização 4x (MSAA) custava 37% de cada quadro; trocada por SMAA, com imagem equivalente (SSIM 0,99). Quadro da rua à noite: 3,9 s -> 2,5 s; sala: 3,8 s -> 3,1 s.
- Medido em 22/12/2026, "O poste" (1429 quadros, 720x1280, CPU): 28 min 44 s no total; media de 5,7 s por quadro por maquina (de 2,5 a 10,3).
- ARM (`ubuntu-26.04-arm`): 5,3 s por quadro, sem vantagem. Mac com Metal: a maquina gratuita nao foi atribuida em 15 min; velocidade desconhecida.
- Regras: maquinas padrao sao gratuitas em repositorio publico, mas os termos do GitHub pedem que o uso tenha relacao com o projeto de software do
  repositorio e avisam que uso excessivo pode ser restringido. Renderizar videos todo dia pode ser barrado; nao dependa so disto.

## Narracao gravada

`python producao/narracao.py audio.mp3 episodios/X/roteiro.json [narrador]` corta um audio unico nas falas do roteiro e guarda em `episodios/X/narracao/`.
A `voz.py` usa esses arquivos no lugar da voz sintetica; as falas sem arquivo continuam sinteticas. Confira os cortes no meio de frase.

Com `--ouvido PASTA` (o reconhecedor que `colab.instalar_voz` baixa em `voz/ouvido`) o corte e feito pelas palavras ouvidas, e nao pelas pausas; no fim cada
pedaco e ouvido de novo e o que nao bate com o roteiro e avisado.

## Palavras reais e cortes na palavra

`voz.py` mede no audio quando cada palavra e dita (`alinhar.py`); legendas e cortes usam esse tempo. Um plano com `"junto": "palavra"` nao tem fala propria:
entra no instante em que essa palavra e dita na fala do plano anterior. Serve para 2 ou 3 imagens dentro da mesma frase.

## Criaturas, objetos e cidade (experimental, em aprovacao)

- `arkidia/criaturas.py`: especies MONTANHA, VISITA e JURADO. Entram em `atores` com o proprio nome; cada uma tem `pose` (movimentos so dela) e `baques`.
- `arkidia/aderecos.py`: PANELA, GARFO, CHAPEU, SACOLA, CADEIRA. Em `objetos`: `{"mao": ["NINO", "LR"], "ate": .5, "em": [x, y, z], "rot": [...]}`; `"C"` prende na cabeca.
- `arkidia/cidade.py`: cenarios `cidade_dia`, `cidade_festa` e `jantar_noite`. Figurantes em `figurino.py`: TUTA, ROSA, IARA, CHICO, PAI.
- Acoes novas: `ponta_pes`, `dancar` (animado, duro, robo, mola), `freio`, `mesa`; `salto`, `encolhe` e `some` tiram alguem de cena.

## Perfis de producao

`"perfil"` no roteiro (ou na historia) escolhe o padrao de edicao, som, legenda e narracao em `perfis/`:
- `tiktok_facebook`: jovem e adulto, 1080x1920, 30 FPS, legenda branca pequena, elenco adulto (`arkidia/adulto.py`), narracao acelerada.
- `youtube`: horizontal, ritmo mais cinematografico, mesma identidade vocal.

Voz oficial, modelo, velocidade e estilo: `perfis/narracao.json`. `producao/ritmo.py episodios/X` recalcula o ritmo a partir dos originais guardados, sem gastar creditos.
Com perfil, a montagem entrega tambem as faixas separadas (`_faixa_narracao`, `_dialogos`, `_musica`, `_efeitos`). `"fala": "NOME"` num plano move os labios pelo audio real.
Exemplo completo: `episodios/clones/escrever.py`.
