# Mudancas dos motores (mais nova primeiro)

## 27/12/2026: WORLDS 3D, uma sessao nova por episodio
- `CLAUDE.md` compacto (regras antigas inteiras em `ARKIDIA_WORLDS_3D_REGRAS.md`), `prod/instalar.sh` (maquina limpa em 2 min, 99 pecas conferidas por sha256), `prod/cenarios_fixos.tar.xz` (5 cenarios que o programa atual ja nao refaz igual), `prod.py pacote/abrir` (privados fora do GitHub), quatro medidas de tokens separadas.
- Reconhecedor de voz: a copia oficial do GitHub foi trocada em 25/12; fixado na revisao aprovada do Hugging Face.
- `.claude/settings.json`: conectores nunca usados no projeto ficam bloqueados aqui.

## 27/12/2026: WORLDS 3D, modo de producao economico
- `mundos3d/prod/`: MANUAL compacto, `prod.py` (um comando por etapa, resposta curta, auditoria de todos os quadros, folha unica so do que importa), catalogo automatico, `consumo.json`. Motor V3.4 nao mudou.
- Medido: 95% dos tokens do episodio do Teo foram releitura da conversa (42 passos de ~280 mil). Meta de -40% a -60% AINDA NAO validada: medir no proximo episodio com `prod.py consumo EP guardar`.

## 27/12/2026: WORLDS 3D, V3.4 APROVADA: base de producao do Mundo do Teo
- `mundos3d/v34/` + `testes/test_worlds34.py`: andar de joelhos com apoio preso, levantar com peso, vida nas poses e no olhar, reacao olho-rosto-corpo, 11 enquadramentos com nome, 8 acoes de figurante, linha de limite discreta, calcados e roupas novos, conferencia de gancho e regua de contato e imagem. Uso: `v34/LEIA.md`. `biblioteca.sh` refaz cenarios e elenco; letras em `fontes/`; cena modelo sem narracao.
- V3.3 intacta (ponto de volta: commit 20bf33c, pasta `v33/`). Nenhum episodio e nenhum motor do YouTube foi mexido.

## 26/12/2026: WORLDS 3D, V2.7 nasce candidata + TRAVA DE QUALIDADE
- `mundos3d/v27/` + `testes/test_worlds27.py`: gigantes arredondados, gente pequena estilo anime, multidao arredondada, sons de estadio. V2.6 intacta; a estavel continua a V2.0.
- `mundos3d/padrao/` + `testes/test_padrao.py`: Geladeira como minimo obrigatorio, com 6 quadros e numeros guardados. Vale para todo episodio novo do WORLDS 3D.

## 26/12/2026: WORLDS 3D, V2.6 nasce candidata (AGUARDA APROVACAO DO REFINAMENTO)
- Tudo novo em `mundos3d/v26/` + `testes/test_worlds26.py`: corpo vivo no ar, tropeco e pouso, luz macia, sombra grafite, fachadas variadas, legenda menta reutilizavel. V2.5 intacta; voltar = `v25/render25.py`.

## 26/12/2026: WORLDS 3D, V2.5 nasce candidata (AGUARDA APROVACAO DO EPISODIO 08)
- Tudo novo em `mundos3d/v25/` + `testes/test_worlds25.py`: sombra viva de qualquer morador, elo no chao que rompe e volta, perda e volta da gravidade, seis lugares e sons proprios. Nada de V1.2 a V2.4 mudou; a estavel continua a V2.0.

## 26/12/2026: WORLDS 3D, V2.4 nasce candidata (AGUARDA APROVACAO DO EPISODIO 07)
- Tudo novo em `mundos3d/v24/` + `testes/test_worlds24.py`: desenho de giz que ganha corpo, buraco animado no chao, onibus com suspensao, rua brasileira, olhar que segue objeto, sons proprios e estilo de legenda por episodio (a padrao nao muda). Nada de V1.2 a V2.3 mudou; a estavel continua a V2.0.
- Episodio 06 publicado: `kit23.py` e `gente23.py` entraram no repositorio.

## 25/12/2026: WORLDS 3D, V2.3 nasce candidata (AGUARDA APROVACAO DO EPISODIO 06)
- Tudo novo em `mundos3d/v23/` + `testes/test_worlds23.py`: corpo gigante feito de milhares de pessoas (anda, corre, muda de forma), multidao pelo chao, monstro, corredor de visao, sons de gigante. Nada de V1.2 a V2.2 mudou; a estavel continua a V2.0.

## 25/12/2026: YOUTUBE LONG, V2.1 consolida contato, tamanho e montaria (EXPERIMENTAL)
- So em `longo21/` + `testes/test_longo21.py`: ombro que ajuda a mao, gestos prontos, corrida, montaria, objetos que participam do contato, cozinha, avenida, som estereo e emenda que preserva a cor. V1.0, V2 e os motores do TikTok nao mudaram.

## 25/12/2026: WORLDS 3D, V2.2 nasce candidata (AGUARDA APROVACAO DO EPISODIO 05)
- Tudo novo em `mundos3d/v22/` + `testes/test_worlds22.py`: 10 racas de cachorro articuladas, guia com tensao, coleira, colo, mochila, sentar no chao, objeto na boca, seis lugares novos e som de cachorro (latidos CC0). Nada de V1.2 a V2.1 mudou; estavel continua a V2.0. Ponto de volta local: `ARKIDIA_WORLDS_3D_V2.1_ANTES_EP05`.

## 25/12/2026: WORLDS 3D, V2.0 vira estavel
- Episodio aprovado visualmente; falta o usuario conferir audio e fluidez. Estavel: V2.0 (`9bc9d9a`); anterior: V1.5 (`ec5bea6`). V1.1 e V1.0 continuam guardadas.

## 25/12/2026: WORLDS 3D (TikTok), V2.0 nasce candidata (AGUARDA APROVACAO DO EPISODIO)
- Tudo novo em `mundos3d/v20/` + `testes/test_worlds20.py`: 6 cenarios novos, elenco, objetos que andam e levam gente, contato de mao em ponto exato, boca pelo volume da voz, direcao sonora automatica (`som20.py`), fechamento com nivel por pista. 3 musicas CC-BY na trilha. A V1.8 so ganhou uma trava em `kit_cidade18.py`; o que ela gera nao muda. Estavel continua a V1.5; longo e 2D intocados.

## 25/12/2026: WORLDS 3D (TikTok), V1.8 nasce experimental (AGUARDA APROVACAO)
- Tudo novo em `mundos3d/v18/` + `testes/test_worlds18.py`: cidade de comida, porta que abre com a luz do dia, gigante com mao articulada, 8 moradores-comida, desfoque liso. A V1.7 so ganhou uma trava em `kit_geladeira.py` para as funcoes dele serem reaproveitadas; o que ela gera nao muda.

## 25/12/2026: WORLDS 3D (TikTok), V1.7 nasce experimental (AGUARDA APROVACAO)
- Tudo novo em `mundos3d/v17/` + `testes/test_worlds17.py`: cameras com nome, diretor de um arquivo de cenas, kit geladeira, elenco com Beto, render em blocos, fechamento com legenda e -15 LUFS. A estavel continua a V1.5; nenhum arquivo das versoes antigas nem de outro motor mudou. Regras permanentes do perfil no `CLAUDE.md` da raiz.

## 25/12/2026: YOUTUBE LONG V2 nasce experimental (AGUARDA APROVACAO)
- Tudo novo em `longo2/` + `testes/test_longo2.py`. A V1.0 (`68134d2`) segue estavel e abriu normalmente em pasta separada. Nenhum arquivo dela nem de outro motor mudou.

## 25/12/2026: WORLDS 3D, V1.5 vira estavel e V1.6 nasce experimental
- Estavel em `perfis/motores.json`: V1.5 (`ec5bea6`), com o episodio da pia aprovado. V1.1 e V1.0 continuam guardadas.
- `episodios/pia/ferramentas/restaura.sh` refaz os modelos do episodio em qualquer pasta; as outras ferramentas dele deixaram de depender de caminho fixo.
- Novo `mundos3d/v16/` (luz, materiais, impacto, diretor de som) e `testes/test_direcao16.py`. Nenhum arquivo da V1.5 nem de outro motor mudou.

## 25/12/2026: WORLDS 3D, episodio A CIDADE DENTRO DA PIA
- So conteudo novo: `episodios/pia/` (cenario, palco com agua, 66 planos, ferramentas) e elenco novo em `mundos3d/v15/gente15.py`. Protagonista e outros motores nao mudaram. Unica correcao no som da V1.2 (`som12.py`): a voz nao passa mais pelo filtro de velocidade quando o ritmo e 1,0.

## 24/12/2026: WORLDS 3D V1.5 integrada ao diretor de roteiro
- Personagem aprovado. Novos: `cena15.gd` (diretor), `cenario15.py` + `mapas/`, `blocos15.sh`, universos em `palco15.gd`. `roteiro12.py` (so WORLDS 3D) ganhou distancia minima, chao livre, camera sem gente na frente, toque, objeto na mao e aviso de ritmo.
- Os demais motores nao foram alterados.

## 24/12/2026: WORLDS 3D V1.5, habitante de blocos medido na referencia (EXPERIMENTAL)
- Tudo em `mundos3d/v15/`, por cima da V1.4 (cujos 3 modelos foram reprovados). Corpo novo, acabamento fosco, rosto discreto, repouso mais quieto. 12.214 vertices. Nenhum outro motor mudou.

## 24/12/2026: WORLDS 3D V1.4, personagens simples de brinquedo (EXPERIMENTAL)
- Tudo em `mundos3d/v14/`, por cima da V1.3. Tres modelos parados para escolha. Nenhum outro motor mudou.

## 24/12/2026: WORLDS 3D V1.3, acabamento limpo e novo andar/correr (EXPERIMENTAL)
- Tudo em `mundos3d/v13/`, por cima da V1.2. Nenhum arquivo da V1.1, da V1.2 ou de outro motor mudou.

## 24/12/2026: WORLDS 3D V1.2, diretor de roteiro (EXPERIMENTAL)
- Novos: `mundos3d/v12/roteiro12.py` (confere, fichas, gera cena e som), `projeto/cena12.gd` (encena o plano), `ROTEIRO.md`, `exemplo/`, `testes/test_roteiro12.py`. Nenhum arquivo ja existente de motor mudou.

## 24/12/2026: ARKIDIA_WORLDS_3D V1.2 (EXPERIMENTAL, aguarda aprovacao; a estavel continua a V1.1)
- Tudo novo e so em `mundos3d/v12/`. Nenhum arquivo da V1.1 nem dos episodios mudou. Cena antiga roda na V1.2 trocando so a primeira linha (`extends "res://palco12.gd"`).
- Corpo em pele unica, rosto pintado com expressoes, movimento com peso e contato, luz clara, fundo desfocado, cameras prontas, vigia automatico, som que nasce do movimento.
- Custo medido: 1,9 vez o tempo de desenho da V1.1.

## 24/12/2026: WORLDS 3D, episodio 02 (arquivos novos; motor V1.1 intacto)
- Novos: `mundos3d/energia.py`, `episodios/baterias/` (`palco.gd` e `atos2.gd` servem a qualquer episodio). Nenhum arquivo aprovado mudou.

## 24/12/2026: ARKIDIA_WORLDS_3D V1.1, trilha automatica aprovada
Arquivos novos em `mundos3d/`: `trilha.py`, `trilha_guardar.py`, `trilha/`. Nada existente mudou. Segunda rodada: uma musica por virada, acervo do Incompetech.

## 24/12/2026: WORLDS 3D, episodio 01 (arquivos novos; motor V1.0 intacto)
- Novos: `mundos3d/doces.py`, `blocos.sh`, `juntar.sh`, `episodios/panetone/`. Nenhum arquivo aprovado mudou.

## 24/12/2026: ARKIDIA_WORLDS_3D V1.0 aprovado
- Visual aprovado para o primeiro teste comercial; perfil proprio em `perfis/motores.json`. `exportar.py` gera a mesma cidade em qualquer ordem. Regras de direcao em `ARKIDIA_WORLDS_3D_MEMORY.md`.

## 24/12/2026: WORLDS 3D, refinamento artistico (EXPERIMENTAL)
- So `mundos3d/`: proporcao de avatar de jogo, rostos discretos, bairro de tijolo e pedra, luz e cor medidas contra a referencia. Animacao, planos e desenho em paralelo mantidos.

## 24/12/2026: WORLDS 3D (EXPERIMENTAL, ramo `claude/experimento-hibrido-25d`)
- Pasta nova `mundos3d/`: personagens arredondados, cidade da padaria, moradores automaticos, desenho em paralelo. Nenhum motor anterior mudou.

## 24/12/2026: SHORTS_3D hibrido (EXPERIMENTAL, ramo `claude/experimento-hibrido-25d`)
- Novos: `hibrido/originais/episodio.py`, direcao e pistas do Sombra, coleira, armario e moldura, som `toc`. `horror.py`: modo `limpo`. Episodio completo entregue; versao estavel nao mudou.

## 24/12/2026: SHORTS_3D, perfil HORROR (EXPERIMENTAL, aguarda aprovacao; a versao estavel nao mudou)
- Novos, so do 3D: `arkidia/gente.py`, `guardiao.py`, `encenar.py` (contato de maos e pes), `palco_horror.py`; `producao/horror.py` (som e legenda), `desenhar.py`, `amostra.py`, `preparar_gente.py`.
- `episodio.py`, `movimento.py`, `exportar.py`: ganchos. Prova: 10 planos do Monstro Dancarino com impressao digital identica antes e depois.

## 24/12/2026: ponto de restauracao do SHORTS_3D
- Backups antigos conferidos e restauracao provada do zero. Nenhum codigo de motor mudou.

## 24/12/2026: consolidacao
- Versoes estaveis dos tres perfis (commit completo no registro; tags pendentes no GitHub). `producao/motor.py`, `perfis/motores.json` e `testes/test_motores.py` guardam a separacao.
- `producao/direcao.py` devolvido ao 3D; o do longo agora e `producao/direcao_longa.py`. Roteiro do ep. 1 saiu identico.
- `producao/requisitos.txt`; pasta `memoria/`; `CLAUDE.md` carrega o contexto em toda sessao.

## Antes
| Data | Perfil | Mudanca | Commit |
|---|---|---|---|
| 25/12 | Longo V2.1 (experimental) | `palco.py`, `lugares2.py`, `elenco.py`, 40 objetos, `cortes.assenta_tudo`; so `longo21/` | ramo experimental |
| 24/12 | Longo | Ep. 1 oficial, desenho em 20 maquinas, elenco e cenarios novos | `38a6e39` a `caa5346` |
| 24/12 | Longo | Direcao automatica 3.0 | `59d5654` |
| 23/12 | Longo | Identidade oficial | `8396ab4` |
| 23/12 | 3D | Monstro dancarino, criatura gigante, dancas | `9ec545b`, `2878690` |
| 23/12 | 2D | Motor 2D articulado | `613956b`, `b3ff69e` |
| 23/12 | 3D | Clones aprovado | `f702e81` |

- 26/12/2026 WORLDS 3D V2.8 candidata: camada `mundos3d/v28/` sobre a V2.7 intocada (junta macia, 5 emocoes, quem ouve reage, camera firme, contato macio, efeitos conhecidos, conferidor de direcao). Estavel continua V2.0.

- 26/12/2026 WORLDS 3D: V2.8 aprovada vira estavel (V2.0 vira anterior). V2.9 candidata em `mundos3d/v29/`: cabelo continuo, ombro, pescoco, numeros, rosto simplificado, peso no corpo parado.

- 26/12/2026 WORLDS 3D V3.0 candidata em `mundos3d/v30/` sobre a V2.9 intocada: elenco jovem, escola, festa, jardim, carro de 4 lugares, numeros sobre a cabeca, danca com defeito.

- 26/12/2026 WORLDS V3.1 (experimental): `mundos3d/v31/`, personagem simples e fosco, andar com mais peso. V3.0 preservada em 4909f66. Motor do YouTube intocado.
- 26/12/2026 WORLDS V3.2 (experimental): `mundos3d/v32/`, gancho com numeros gigantes fisicos, olho simples, casal e figurantes no corpo novo. V3.0 e V3.1 intactas.
- 26/12/2026 WORLDS V3.3: `mundos3d/v33/`, volta aos bonecos blocados (malha antiga intacta, ombro -10%, olho simples) e PADRAO.md permanente. V1 a V3.2 intactas.
