# Memoria: ARKIDIA_YOUTUBE_LONG (canal "E Se Fosse Voce?")

1920x1080, 24 quadros, portugues, boneco 2D articulado em cenario 3D. Identidade APROVADA, nao redesenhar.

## Receita (como o ep. 1 foi feito)
1. Usuario manda a narracao pronta (Lovable, voz Puck). Converter para FLAC 24 kHz mono (sem perda) em `episodios/EP/narracao.flac`. Nunca mudar ritmo, pausa ou timbre.
2. `palavras.json` = `[[palavra, inicio, fim], ...]` do arquivo inteiro: `producao/alinhar.py` (classe Ouvido) em pedacos de cerca de 25 s cortados nos silencios; depois alinhar ao texto do roteiro.
3. `episodios/EP/direcao.py`, com `from direcao_longa import *`: P plano, A ator, O objeto, K curva no tempo, tudo em segundos da narracao. Modelo: `episodios/ep01_desenhos/direcao.py`. Gera `roteiro.json`.
4. Conferir quadros soltos, um por plano: `longo.py ... --so 12,80` -> `conf_NNNNN.jpg`. Corrigir aqui, e barato.
5. `longo.py ... --so_tempo`, `longo_nuvem.py pronto`, mudar `pedidos/longo.json` e enviar: 20 maquinas gratuitas desenham 10 min em cerca de 5 min. `"so": ["abl"]` refaz planos avulsos. Mudar esse arquivo sem querer dispara o desenho.
6. `longo_nuvem.py montar`: som, legenda, MP4 e checklist automatica.
Texto sem narracao: `encenador.py` cria a direcao usando `biblioteca/cenas_prontas.json`, e `voz_pt.py` da voz provisoria.

## Direcao que funciona
- Referencia medida: corte a cada 1,6 s em media (33 a 44 por minuto). Ep. 1 ficou em 25 por minuto e foi aprovado.
- Comecar em acao, com a pergunta; piada a cada 5 a 8 s; figurante e cenario reaproveitados.
- Rosto padrao: deboche. Reacao de perto logo depois da acao. Mostrar o objeto exatamente na palavra.
- Desenhar no caderno -> o desenho vira objeto (`papel`, `nasce`) e a marca do canal.
- Efeito 9 dB abaixo da voz enquanto ha fala; -14 LUFS; pico final -1,7 dB.
- As 20 regras de crescimento: `../ARKIDIA_GROWTH_RULES.md` (`regras_crescimento.py` cobra as automaticas).

## Tecnicas de desempenho
- Cenario fotografado uma vez por camera, com cache (`obra/fotos_cache`); so os bonecos sao desenhados por quadro.
- Desenha em 1920x1080 sem MSAA. MP4 longo gravado em 4 pedacos ao mesmo tempo e colado sem perda.

## Biblioteca permanente
- Personagens: `gente.gd` (protagonista, vizinho, cachorro caramelo) e `elenco.gd` (Rabisco, tres ajudantes, criaturas, mae, professora, dois colegas, dinossauro, animais, dezenas de objetos). `oficial.gd` = desenho do rosto e das expressoes.
- Movimentos: `movimentos.json` (35). Respiracao, piscada e olhar sao automaticos em `gente.gd`.
- Cenarios em `mundo.gd`: sala, rua, praca, escola, quarto, mansao, terreno, parque, cidade flutuante, folha do caderno.
- Cameras: `cinegrafista.py`. Sons: `producao/acervo.py` e `biblioteca/som`. Direcao: `producao/direcao_longa.py`.

## Thumbnail, perfil e banner
- `canal/gerar.sh` refaz as tres artes. Boneco sobre raios de sol foi REPROVADO; o que funciona e CENA: cenario real, luz, situacao de perigo ou surpresa, texto curto, canto inferior direito livre para a duracao.
- Textos de postagem do ep. 1: `episodios/ep01_desenhos/entrega/`. O usuario publica.

## Medicoes do ep. 1
Direcao e elenco 34 min · desenho 5 · montagem 9 · correcoes 6 · montagem definitiva 8 · regravacao menor 8 = cerca de 71 min (meta 60, limite 90). Custo zero. MP4 de 332 MB; o envio aceita ate 400 MB.
Otimizar no proximo: elenco ja pronto deve cortar a direcao; gravar o MP4 uma vez so, ja no tamanho certo (CRF 22 ja esta no codigo).

## Reprovado, nao voltar
Milo e cores da primeira previa; Teo/Caju/Duda; estilos A/B/C; voz Kokoro em portugues; degrade e cara de avatar.

## Shorts tirados do episodio longo (24/12/2026)
- `episodios/ep01_desenhos/shorts.py OBRA SAIDA 1|2|3 [--folha]`: recorta o episodio pronto para 1080x1920 a 30 quadros, sem redesenhar nem tocar no motor. Usa os planos SEM legenda (`fim/planos/*/plano.mkv`) e as faixas separadas de voz e efeitos: guardar essas pastas no fim de cada episodio longo, sem elas a legenda antiga vem queimada.
- `--folha` mostra um quadro a cada meio segundo antes de gravar (~20 s). Camera por plano: enche a tela, quadro largo sobre fundo desfocado, ou tela dividida.
- Legenda de 150 (104 ficou pequena no celular); em tela dividida, legenda na emenda para nao cobrir rosto.
- Fim: capa oficial do episodio e chamada escrita. Chamada falada so com audio da mesma voz enviado pelo usuario.
- Textos: `episodios/ep01_desenhos/entrega/SHORTS_titulos_descricoes.txt`.
- Tempo medido: 13 min 17 s para os tres (primeira gravacao em 9 min; legenda pequena e um rosto coberto obrigaram a gravar de novo). Proximo: por a legenda ja na folha de amostra.
