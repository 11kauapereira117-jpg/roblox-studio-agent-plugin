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
