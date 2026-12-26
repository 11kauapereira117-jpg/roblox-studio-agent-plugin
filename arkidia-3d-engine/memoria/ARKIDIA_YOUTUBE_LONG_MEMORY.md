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

## Motor V2 (`longo2/`, EXPERIMENTAL, aguarda aprovacao; a estavel continua a V1.0)
Nasceu da auditoria de 25/12/2026 (referencia x episodio 1). Nada da V1.0 foi alterado.
- `moveis.py` biblioteca de moveis e materiais + `quarto()`; `assar.py` e `luz.py` calculam a luz rebatida uma vez por ambiente (cerca de 3 min para dia e tarde juntos).
- `atuacao.py` corpo inteiro em numeros: alcance real, palma presa ao alvo, pe plantado, peso, piscar. `conferir` reprova defeito sem desenhar. `camera.py` planos + `conferir_foco` (camera dentro de movel, rosto fora, cortado, tampado ou de costas).
- `cenas/teste30.py` trecho 1:37 a 2:10 do ep. 1 refeito; `cenas/identidade.py` folha do elenco; `cenas/capas.py` estudos de capa. `som.py` mistura; `monta.sh` desenha em blocos e retoma; `fecha.py` legenda, som e conferencia.
- Medidas da referencia: 38,6 cortes/min, plano medio 1,55 s, 5 cortes nos 10 primeiros segundos, 1,2% de branco estourado. Ep. 1: 25/min, 2,39 s, 8,9% de branco.
- Aprovado pelo usuario: NADA ainda. Heroi mantem cabeca creme, topete azul, moletom verde; mae mantem cabelo castanho e roupa coral.
- Contorno: 7 px roxo escuro. Mais fino que isso o personagem perde presenca perto da referencia.
- Regra de roteiro: o desenho acontece na mao do personagem, dentro do ambiente; pagina inteira do caderno so como detalhe rapido.
- Custo medido do teste (782 quadros, 4 nucleos, sem placa de video): 512 s de desenho, 0,65 s por quadro; episodio de 10 min = cerca de 2 h 40 (ESTIMATIVA). Gargalo: abrir o programa a cada bloco de 24 quadros. Proposta: blocos de 96.
- Teste medido: 33,2 cortes/min, plano medio 1,71 s, 1,3% de branco estourado, -14,3 LUFS. Camera em movimento em 82% do tempo contra 42% da referencia: deixar mais planos parados.

## Motor V2.1 (`longo21/`, EXPERIMENTAL): primeira abertura completa (25/12/2026)
Aprovacao tecnica provisoria do teste de contato; a abertura de 17 s foi APROVADA pelo usuario em 25/12/2026, com autorizacao para produzir o resto. Uso das pecas: `longo21/LEIA.md`.
- Tempo medido, em minutos: preparo 4 · plano 3 · cenarios 8 · objetos e luz 3 · corpo e elenco 3 · direcao 9 (duas folhas) · som 2 · desenho e correcoes 13 · montagem menos de 1. Correcoes de cortes e redesenho final da avenida: 10. Total 55 min, cerca de um quinto em redesenho evitavel.
- Maquina: cozinha 132 s de luz e 53 a 58 s para 106 quadros; avenida 71 s de luz e 333 s para 302 quadros. A avenida custa o dobro por quadro.
- Reutilizavel: cozinha e avenida (dia e tarde), figurantes com corrida, carro, onibus, predio que racha e tomba, lanche em camadas, poeira, moldura de zoom, montaria, objeto na palma e no bolso.
- Funcionou: heroi ao LADO do objeto que cresce; rosto de frente para a camera no aperto; bicho gigante passando rente a lente; predio inteiro caindo por cima da camera ANTES da poeira.
- Nao funcionou: heroi atras ou de costas; bicho gigante comecando longe; poeira cobrindo a queda.
- Otimizar: (1) folha barata de todos os planos antes de calcular a luz definitiva; (2) `cortes.py` antes do desenho final, nao depois; (3) mudou a cena, redesenhar todos os blocos que vem depois no mesmo lugar, porque o sorteio da poeira muda; (4) semente de sorteio por plano, para poder refazer so um; (5) cenarios e elenco ja prontos no resto do episodio.

## Episodio 2: producao completa (25/12/2026, aguarda aprovacao final)
- Feito com `longo21/palco.py` (linguagem de cena). Elenco de apoio em `elenco.py`, lugares novos em `lugares2.py`, objetos em `projeto/coisas.gd`: tudo reutilizavel.
- Funcionou: escrever o bloco, conferir por numeros, ver uma folha pequena, corrigir, e desenhar uma vez so. Trilha troca com o clima, some antes do problema e volta no alivio.
- Reprovado na conferencia: camera colada atras da cabeca, mao do gesto na frente do rosto, mae ou alvo escondido pela poeira ou por arvore.
- Medido (7 min 23 s, 10.638 quadros; 10.230 novos): cenas e folhas 50 min; som 1 min; desenho 2 h 28 min de relogio (cerca de 0,87 s por quadro, 4 nucleos, com uma pausa e uma previa no meio); montagem e conferencia final 10 min. Do pedido ao arquivo final: 3 h 27 min. Custo: zero.
- Gargalo: o desenho. Propostas, ainda nao testadas: comecar a desenhar cada bloco assim que a folha dele estiver certa, em vez de esperar os 14; e medir por que a multidao custa mais (1,25 s por quadro contra 0,6 s dentro de casa).
- `revisa` (pulos entre quadros vizinhos fora dos cortes) achou uma mao que mudava de lugar em 1 quadro; vale rodar nos numeros, antes de desenhar.

## Shorts do episodio 2 (26/12/2026, entregues, nao publicados)
- `episodios/ep02_tamanho/shorts.py OBRA SAIDA 1|2|3 [--folha]`: cachorro gigante, sapatos do ladrao, predio caindo (corta no suspense). Trecho continuo usa o som ja mixado, sem refazer trilha; a folha ja sai com legenda. Guardar `bl/`, `j/`, `w/ep14.wav` e `palavras_bruto.json`.
- Trocar a camera pelo numero do quadro, nao pelo segundo (trocava 1 quadro antes do corte). Titulo de abertura sobre o corpo quando o rosto esta no alto. Tempo: cerca de 8 min.
