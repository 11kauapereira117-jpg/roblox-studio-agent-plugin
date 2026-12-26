# WORLDS 3D V2.5 (candidata): sombra viva e perda de gravidade

Camada nova por cima da V2.4; nada das versoes anteriores foi alterado. Mesmo arquivo de cenas, com chaves novas.

| Arquivo | Para que serve |
|---|---|
| `gente25.py` | sombra de qualquer morador: `sombra("NOME", ...)` cria `S_NOME` com a mesma silhueta em grafite (entra no repositorio depois do episodio publicado) |
| `projeto/materiais25.gd`, `palco25.gd` | beirada clara que deixa a sombra legivel em qualquer fundo; lugares `rua25 praca sala escritorio apto academia` |
| `projeto/cena25.gd` | efeito `elo`: fita escura no chao entre os pes |
| `voo25.py` | `voo` (sai do chao), `boia` (fica no ar), `desce` (volta controlada): chaves prontas para `livre` |
| `som25.py`, `fecha25.py` | elo que rompe, gravidade indo e voltando, papel, carimbo, sofa, agua, buzina, latido |
| `kit25.py` | os lugares e 20 objetos (entra depois de publicado) |

## Chaves
- `fx: [{nome: "elo", de, para, rompe: t, nasce: t, larg}]`; `de`/`para` = nome da pessoa, `[x,y,z]` ou `{move}`. Afina antes de romper, recolhe e solta pedacinhos. Sobe sozinho na calcada.
- pessoa com `q` comecando por `S_` ganha a beirada clara sozinha.

## Cuidados aprendidos
- Agarrado no poste: corpo de lado com o rosto para a camera (`giro 0, rola 88` com a cabeca no poste). De brucos o rosto some.
- Camera que mira a cabeca de quem esta em `livre` erra: usar a posicao calculada das chaves.
- `BAIXO_PRA_CIMA` sobe 3 m por padrao e `RASTEIRA` anda 2,2 m: dizer `sobe_alvo` e `anda`.
- Pessoa presa em peca com `esc` pequeno encolhe a distancia junto: ancora com `esc` 1, escondida abaixo do chao.
- Sentado no sofa: +0,40 m; atras da mesa: +0,62 a 0,66 m.
- Sombra preta demais vira borrao: grafite medio + beirada clara. Lentes validas: 24, 35, 50, 70.
