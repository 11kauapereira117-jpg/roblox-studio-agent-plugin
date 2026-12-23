# O monstro dancarino

1. `python3 escrever.py` gera `roteiro.json` (56 planos).
2. `producao/voz.py roteiro.json OBRA ...` grava a voz e mede os tempos (`OBRA/tempo.json`).
3. `python3 som.py OBRA roteiro.json` marca sons, silencios e tremores.
4. `godot/exportar_episodio.py` por grupo, render no Godot e `producao/montar.py`.

Pecas novas do motor, para qualquer episodio:
- **Criatura gigante** (`arkidia/gigante.py`): ator `GIGA` (ou `GIGA#2`...`#7`, outras cores), com `escala` 12 = vinte metros. `humor` (feliz, serio, bravo, curioso, ou chaves), `boca`, `olha`, `olha_z`.
- **Plateia** : objetos `BANDO.0` a `BANDO.3`, 170 criaturas leves que so ficam onde o chao da cidade esta livre.
- **Dancas** (`arkidia/coreografia.py`): `coreo` (com `passo`: groove, aponta, joelho, lado), `estranha`, `errar`, `rebolar`, `inventa`. Entram na batida da musica do episodio, para gente e para gigante.
- **Cidade** (`arkidia/vila.py`): cenarios `vila_dia` e `banheiro_dia`.
- **Musica** : climas `danca` e `danca_torta`, compostos pelo motor (sem licenca de terceiros).
- Narracao: voz oficial Puck em `narracao/originais/puck.mp3`. Para trocar a voz de um episodio ja renderizado sem refazer a imagem:
  `producao/encaixar.py gravacao.wav roteiro.json OBRA PASTA_OUVIDO`, depois `som.py` e `producao/montar.py`.
