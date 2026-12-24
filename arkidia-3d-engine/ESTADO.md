> Historico detalhado. O contexto que vale hoje esta em `memoria/ARKIDIA_MASTER_CONTEXT.md`; em caso de diferenca, vale a pasta `memoria/`.

# Teste de 10 s (23/12/2026)

> **Perfil 3D pausado e preservado** a pedido do canal. Teste em andamento: perfil 2D articulado em `godot2d/` (ver README de lá).

`episodios/teste_10s`: 540x960, 24 q/s, 240 quadros, salao magico, personagens e efeitos existentes, 4 nucleos sem placa de video.
Producao completa, medida: 62 s (voz 1 com cache, exportacao 13, render 38 em 2 processos, montagem 10). Voz nova: cerca de 9 s a mais.
Do inicio ate a versao final, com 1 previa e 1 correcao: 4 min 37 s. Limite: 10 min. Meta ideal: 5 min.
Marcacao e cameras deste teste foram escritas a mao: o diretor automatico ainda nao gera magia 3D. Voz provisoria (Kokoro).
Nao medido: episodio longo, cena de feira ou castelo em video e 1080x1920 neste visual.

# Estado do projeto em 23/12/2026 (pausa pedida pelo usuario)

**PAUSADO.** Direcao artistica em redefinicao: havera dois perfis visuais distintos sobre a mesma infraestrutura.
Ate nova instrucao: nao criar personagens nem materiais visuais, nao renderizar, nao iniciar episodios, nao excluir nem reconstruir nada.

Motor aprovado (backup, episodio dos clones): commit `f702e81`.

## Medido
| O que | Tempo |
|---|---|
| Clones, do pedido a entrega | 2 h 34 min |
| Teste "A prova", roteiro ao MP4 final corrigido (14:26:44 a 15:23:54 UTC) | 57 min |
| Teste "A prova", ate o primeiro MP4 completo (15:08:49) | 42 min |
| Previa de 76 planos: antes / depois das correcoes | 9 min 02 s / 5 min 24 s |

Meta de 20 a 35 min: NAO atingida no teste. Causas: maquinas paradas na instalacao (ate 14 min), rodadas de correcao, reinicio da sessao (cerca de 8 min).

## Em aberto
- Execucao 51370186135 (segundo teste do render, do zero) foi iniciada antes da pausa; resultado ainda nao conferido. O MP4 dela vai para o rascunho `video-prova`.
- Execucao 51363294297: lote 4 travado desde 15:03; o plano dela ja foi feito por outra maquina.
- `pacotes_do_dia` (github.py): no GitHub o conjunto ainda nao fechou (109 pacotes); as maquinas seguem pela rede com limite de tempo. O laco que completa os que faltam foi escrito e NAO testado.
- Ultimos 10 s de "A prova" com voz provisoria (bloco narrador_1f0d876d), por falta de credito gratis no Lovable. Pedido em formato de script ainda nao testado.
- Olhos das criancas em cena com adultos, coque e crespo: corrigidos e vistos em ficha; sem conferencia em video final.
- Uso comercial diario do GitHub Actions: risco nao resolvido (ver REGRAS.md).

## Shorts: nova direcao artistica (AGUARDANDO APROVACAO)
- Teste 1 (A, B, C): REPROVADO. Motivo: massinha, brinquedo, pastel, tudo arredondado. Nao voltar a esse visual (shorts/estilo.py fica so pelas funcoes `molde` e `por`).
- Teste 2 (`shorts/aprovacao/teste2_rua_colosso.jpg`): direcao "muito mais proxima"; base do teste 3.
- Referencias analisadas (videos enviados): talesbyyoshi, goopie.yt, avidadodiego, poderirvem. Falta Biel Edicoes.
- Teste 3 (`shorts/cena_teste.py`, imagem `shorts/aprovacao/teste3_colosso_jardim.jpg`): AGUARDANDO APROVACAO. Colosso-jardim com crista de pedra e plantas.
- REGRA: pedra e plantas sao identidade EXCLUSIVA dessa criatura; cada monstro futuro tem marca propria. Terror nao e a identidade principal.
- Medicao teste 2 -> teste 3 (mesma maquina CPU, 1080x1920, quadros 10-14, 2 rodadas da antiga): triangulos 1.578.414 -> 569.254; pecas 1498 -> 1075; arquivo 73,0 -> 24,6 MB;
  chamadas 2371 -> 1800; memoria de video 634 -> 606 MB; pico de RAM 4684-4920 -> 4760 MB (sem ganho); exportar 57-64 -> 21 s; mediana por quadro 2,56-2,59 -> 2,35 s.
- Nao testado: criatura em movimento (palpebras `palp`, boca, cabeca e bracos articulados); tempo de video completo neste estilo.
- ARKIDIA SHORTS: direcao do teste 3 aprovada provisoriamente (23/12/2026). Abertura animada de 10 s (`episodios/short_montanha`, gerar.py + finalizar.py): AGUARDANDO APROVACAO. Voz PROVISORIA (Kokoro): Lovable sem credito gratis; falta o bloco narrador_d7dc76e8 (Puck). So pedir quando o usuario autorizar.
- Tempo medido: 45 min (interrupcao da sessao 11; criacao, 3 exportacoes e 5 previas 16; exportacao final 1,6; desenho 13,9 = 300 quadros a 2,6 s, 1 maquina, 4 nucleos, sem placa; o resto conferencia e montagem).
- REGRA: aprovacao em 540x960 a 24 quadros; 1080x1920 so para episodio aprovado. Nao implementar otimizacao nova sem autorizacao.

## Perfil ARKIDIA_YOUTUBE_LONG (português, 16:9)

- Arquitetura e velocidade aprovadas. Personagem Milo e cores da primeira prévia reprovados (infantis). A prévia em inglês fica só como histórico.
- Téo, Caju e Duda (`propostas.jpg`) reprovados: eram variações do mesmo boneco, com degradê e cara de avatar.
- Aguardando a escolha do ESTILO: `godot_longo/estudos/quadros/` (A minimalista, B editorial, C híbrido), feitos por `estudos/cena.gd` + `estudos/figuras.gd`. Sem vídeo até a aprovação. Desenho novo em `godot_longo/pessoa.gd`, rostos em `biblioteca/rostos2.json`.
- Depois da escolha: prévia de 10 s com o gancho do milhão de reais e da carteira.

- Motor: `godot_longo/` (boneco 2D articulado em cenário 3D) + `producao/longo.py`. Perfil: `perfis/ARKIDIA_YOUTUBE_LONG.json`. Regras: `ARKIDIA_GROWTH_RULES.md`.
- Bibliotecas: `godot_longo/biblioteca/` (elenco, gestos, rostos) e `godot_longo/cenario.gd` (ambientes e mobília).
- Referência medida (TOI, 9 min 26 s): corte a cada 1,6 s em média, 33 a 44 por minuto; começa em ação com a pergunta; piada a cada 5 a 8 s; cenários e figurantes reaproveitados. Só os princípios foram usados.
- Medido em 4 CPUs sem GPU: 245 quadros em 37,6 s de desenho (era 93,4 s com MSAA ligado, redundante porque já desenha no dobro). Total com montagem: 44,6 s, com a voz em cache.
- Estimativa, não comprovada: 10 min de vídeo = cerca de 37 min só de desenho.
- Voz da prévia: Kokoro em inglês, provisória. Não produzir episódio completo antes da aprovação.

## YouTube Long: identidade visual OFICIAL (aprovada)
- Padrao permanente no perfil `perfis/ARKIDIA_YOUTUBE_LONG.json` (chave `identidade`), referencia `godot_longo/estudos/quadros/D_protagonista_sofa.jpg`. Milo, Teo/Caju/Duda e A/B/C: REPROVADOS, nao voltar.
- Personagens articulados: `godot_longo/oficial.gd`. Direcao: `godot_longo/sala.gd` (roteiro com `"palco": "sala"`): a sala e fotografada uma vez por camera; dupla e sombra sao desenhadas em todo quadro.
- Previa `episodios/previa_oficial` (14,75 s, 960x540, 24 qps): cerca de 75 s de roteiro pronto a MP4, em 4 CPUs. Aguarda aprovacao da animacao e da voz (`producao/voz_pt.py`, Supertonic 3 voz 5). Kokoro em portugues: REPROVADA.
- HISTORIAS COMPLETAS (roteiro com `"palco": "historia"`): `godot_longo/historia.gd` (diretor), `gente.gd` (elenco de corpo inteiro: protagonista, vizinho, caramelo de quatro patas; `ang` 0 frente, 90 lado, 180 costas), `mundo.gd` (sala com porta que abre, rua, praca), `movimentos.json` (biblioteca permanente; em `acoes`: `[nome, segundo ou "@palavra", velocidade]`).
- Fotos dos cenarios ficam em cache (`obra/fotos_cache`); so refaz a camera que mudou. `pan` nunca pode passar da borda: largura da foto = ultimo numero da `camera`.
- Exemplo: `episodios/teste_60s` (`encenacao.py` gera o `roteiro.json`). 59,5 s em cerca de 197 s de render, 4 CPUs.
- Voz Supertonic 3: codigo MIT; pesos BigScience Open RAIL-M (18/08/2022), texto oficial LIDO. Sem proibicao de uso comercial; o licenciante nao reivindica o audio gerado (cl. 6). OBRIGATORIO: avisar de forma clara que a voz e gerada por maquina (Anexo A, item e); proibido imitar pessoas reais, difamar, conselho medico. Adocao depende da escolha do usuario.
- Falta: aprovacao do teste de 60 s e da voz; trilhas separadas para dublagem; mais cenarios e figurantes; episodio longo nunca foi testado.

## DIRECAO AUTOMATICA 3.0 (YouTube Long)
- `producao/encenador.py EP`: roteiro.txt -> roteiro.json (menos de 1 s). Usa `biblioteca/cenas_prontas.json` (19 encenacoes aprovadas, com gatilho e marcas) e, sem modelo, combina gestos pelo sentido (GESTOS). Linhas `# lugar:` e `# hora: dia|tarde|noite`.
- `producao/cinegrafista.py` (chamado por longo.py): divide cada plano em enquadramentos (RITMO 36 por minuto). `"cobertura": false` no plano desliga; `"camera_automatica": false` no roteiro desliga tudo.
- `movimentos.json`: 35 movimentos. Respiracao, olhar, peso e piscadas sao automaticos em gente.gd (`vida`). `porta_mao` prende a mao na macaneta.
- Faixas separadas: OBRA/EP_faixa_{narracao,musica,efeitos,dialogos}.flac.
- Sequencia: roteiro.txt -> encenador.py -> voz_pt.py -> longo.py. Exemplo: `episodios/direcao_30`.
- Limite conhecido: cena montada sem modelo e mais simples (parados, gesticulando); acao nova precisa virar cena pronta uma vez.

## PRIMEIRO EPISODIO OFICIAL: `episodios/ep01_desenhos` (canal "E Se Fosse Voce?")
- Narracao pronta de fora (um unico arquivo): `narracao.flac` + `palavras.json` (tempo de cada palavra). `direcao.py` e a direcao inteira em tempo absoluto da narracao (P = plano, A = ator, O = objeto, K = curva no tempo) e gera `roteiro.json`.
- `producao/direcao_longa.py`: comandos de direcao (nasce, some, desenhando, foto...). `_cabecas()` sobe a camera sozinha para nao cortar cabecas. `producao/narracao_inteira.py`: corta a narracao nos planos.
- Elenco e objetos novos, permanentes: `godot_longo/elenco.gd` (Rabisco, tres ajudantes, mae, professora, colegas, animais, dinossauro, geladeira voadora, carros, dinheiro, cadernos, lapis, folha de papel com desenho sendo riscado) e cenarios em `mundo.gd` (escola, quarto, mansao, terreno, parque, cidade flutuante, folha do caderno).
- DESENHO EM PARALELO, gratuito e comprovado: `producao/longo_nuvem.py` + `.github/workflows/arkidia-longo.yml`. Mudar `pedidos/longo.json` e enviar: 20 maquinas do GitHub desenham o episodio de 10 min em 1080p em cerca de 5 min; `"so": ["abl"]` refaz so planos avulsos. Pedacos ficam no rascunho de release `longo-<episodio>-<versao>`. Montagem: `longo_nuvem.py montar`.
- Video longo e gravado em 4 pedacos ao mesmo tempo (montar.py) e a conferencia tambem roda em pedacos.
- Com narracao inteira, os efeitos ficam 9 dB abaixo da voz enquanto ha fala.
- APROVADO para publicacao em 24/12/2026; o proprio usuario publica.
