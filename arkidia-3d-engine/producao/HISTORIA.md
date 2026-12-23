# historia.json: um video sem escrever codigo nem coordenada

`episodios/NOME/historia.json` -> `python3 producao/direcao.py` escolhe palco, marcacao, cameras, cortes, luz e sons -> o resto do motor produz o MP4.
No GitHub: `pedidos/producao.json` = `{"episodio": "NOME", "tamanho": "1920x1080", "pedido": 1}` (opcional `"perfil": "fsr"`: 29% mais rapido em Full HD).

```json
{"titulo": "...", "idioma": "en", "formato": "horizontal",
 "vozes": {"nino": {"ator": "NINO", "mistura": {"bm_george": 1}, "tom": -1, "vel": 1.0}},
 "cenas": [{"lugar": "rua_noite", "musica": "tensao", "entra": "LEO correr pavor fuga",
            "texto": ["{som rugido} If you laugh here, {MONSTRO encarar; mostra MONSTRO} it wakes up.", "nino: {NINO pavor cochichar olha:LEO} Not after sunset, kid."]}]}
```

- Cada linha e uma fala (narrador, ou `quem: ...`). `{deixa; deixa}` acontece na palavra seguinte e corta a camera ali. `|` so corta. Frases longas ganham cortes sozinhas.
- Quem entra fica em cena, com o ultimo gesto e rosto, ate `sai` ou ate a cena acabar.

| Deixa | Valores |
|---|---|
| `PERSONAGEM acao rosto gesto` | LEO HELENA NINO BIA TUTA ROSA IARA CHICO PAI; tambem `treme`, `olha:NOME`, `sai` |
| acao | parado andar correr ponta_pes freio dancar (+ animado duro robo mole) |
| rosto | alegre atento pavor triste (com lagrimas) consolo alivio duvida vazio (sorriso macabro de olhos vermelhos) |
| gesto | acenar bater medo abracar abertos apontar segurar psiu telefone cabeca fuga boca comemorar pensar ombros guarda cochichar empurrar cobrir puxar |
| `MONSTRO acao` | rondar apontar tocar encarar vigiar |
| `MONTANHA` (so na cidade) | dorme acorda ergue |
| `som` | batida grave susto rosnado coracao grilos passaros ronco panela pedra rugido relogio impacto freada toque tv disco queda |
| `musica` | misterio alegre tensao travesso jantar ternura disco perseguicao nenhuma |
| `plano` | detalhe perto medio inteiro aberto aereo (sem ele, a direcao escolhe) |
| `mostra` | nomes, ou `todos` |
| `povo N acao rosto` | N figurantes ao fundo (`povo 0` tira) |
| `pisca s s`, `apaga s`, `pausa s` | luz falhando, luz apagando, silencio no fim da fala |

Lugares: cidade_dia cidade_festa rua_dia rua_noite corredor_noite sala_noite quarto_noite cozinha_noite jantar_noite.

Regras que a direcao garante: camera nunca atravessa parede nem pessoa, nunca pelas costas em plano fechado, nada de cenario aberto dentro de casa, sem repetir angulo, altura e movimento dos ultimos planos, palco novo a cada volta ao mesmo lugar, gestos largos com espaco. O contato fisico e medido em cada maquina durante a producao (linha "Contato fisico" no resumo).
Mudou um cenario? Refaca o mapa: `blender -b -P godot/mapear.py -- rua_noite biblioteca/mapas/rua_noite.json`.

## Estilo adulto (TikTok e Facebook): `"estilo": "adulto"`

Compilado por `diretor.py`. Modelo completo em `episodios/ensaio/historia.json`.

```json
{"estilo": "adulto", "titulo": "...", "variacao": 0, "semente": 0,
 "personagens": {"NOME": {"base": "LUCAS", "roupa": "terno"}},
 "vozes": {"bruna": {"ator": "BRUNA", "voz": "garota"}},
 "cenas": [{"lugar": "escola_dia", "entra": "BRUNA senta tedio; PROFESSOR bravo olha:BRUNA", "povo": 4, "musica": "malandro",
   "texto": ["Narrador comum. {BRUNA chocado} Corte e reacao nesta palavra.", "bruna: Fala dela, com boca sincronizada."]}]}
```

- `"evitar": {"p12ab34": 1}`: plano reprovado na previa ganha a proxima melhor camera, sem mexer nos outros.
- Cada item de "texto" e uma frase falada. `{...}` corta e muda algo; `|` so corta. Sem marca, corta sozinho a cada 5 palavras.
- Pessoa: `NOME [acao] [rosto ou rosto>rosto] [gesto] [olha:OUTRO] [segura:OBJETO]`; tambem `sai`, `duplica`, `aparece`, `some`, `treme`, `solta`, `fundo`.
- Outras: `plano TIPO`, `mostra NOME...`, `som NOME`, `musica CLIMA`, `povo N [acao]`, `pausa S`, `objeto NOME lado fundo [altura giro]`, `firme`.
- Lugares (_dia, _tarde, _noite): avenida, ap, loja, restaurante, quadra, escritorio, concessionaria, mansao, escola, magia, hospital, floresta, praca.
- Acoes: parado, andar, correr, dancar, senta[:mesa|jogar|largado|digitar|sol]. Sentam ate: ap 3, restaurante 2, escritorio 7, mansao 5, escola 4, magia 3, hospital 4, floresta 2, praca 2.
- Rostos: neutro, tedio, sarcasmo, sorriso, risada, genial, surpreso, chocado, bravo, indignado, desconfiado, cansado, vergonha, falando, dormindo.
- Gestos: abertos, abracar, acenar, apontar, bandeja, bater, boca, bolso, cabeca, caixa, celular, cintura, cobrir, cochichar, comemorar, cruzar, dar, dar_esq, empurrar, explicar, freio, fuga, guarda, mao, medo, ombros, pensar, psiu, puxar, sacola, segurar, sorrateiro, telefone, testa, tocar.
- Planos: detalhe, perto, medio, inteiro, aberto, aereo. Musicas: malandro, corre, tensao_comica, festa, nenhuma.
- Objetos: BANDEJA, BOLA, CAIXA, CARRAO, CARRO, CEL, CHAVE, CONTA, CONTROLE, DINHEIRO, LIVRO, MOTO, ONDA, PIZZA, PROVA, SACOLA, UNIFORME, VARINHA.
- Sons: apito, brilho, buzina, caixa_reg, campainha, celular, chute, cidade, clonar, coracao_bip, desbloqueio, escritorio, feitico, folha, game, grilos, impacto_leve, janela, magico, martelo, moedas, monitor, moto, motor, multidao, murmurio, palmas, pano, passaros, passos_piso, piscina, plim, porta, risca, scratch, sino, suspiro, susto_leve, tecla, vento_curto.
- Elenco pronto: LUCAS, LOJA, PIZZA, MOTO, FUT, FUT2, SOCIAL, SOCIAL2, EMPRESA, CHEF, OBRA, MEDICO, DJ, PRAIA, PRAIA2, MOLETOM, MOLETOM2, CHEFE, VENDEDORA, GARCOM; BRUNA, CAIO, ALUNO, ALUNA, ALUNO2, MAGO, MAGA, MESTRE, CARLA, RENATA, MARCOS, PROFESSOR, MEDICA, ENFERMEIRO, SEGURANCA, CAIXA_M, VO, VOVO, ZE, DUDA, THEO, LIA, PEDRINHO; figurantes FIG1 a FIG6.
- Pessoa nova por receita: `idade`, `pele`, `cabelo`, `cor_cabelo`, `roupa`, `cores`, `acessorios`; ver exemplos em `biblioteca/personagens.json`.
