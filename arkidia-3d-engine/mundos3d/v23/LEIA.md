# WORLDS 3D V2.3 (candidata): gigante coletivo

Camada nova por cima da V2.2; nada das versoes anteriores foi alterado. Mesmo arquivo de cenas, com chaves novas.

| Arquivo | Para que serve |
|---|---|
| `projeto/multidao23.gd` | o corpo feito de milhares de pessoas (5,8 mil). Cada uma tem rosto, roupa e lugar proprio; humano e cachorro usam as MESMAS pessoas |
| `projeto/cena23.gd` | chaves `colosso`, `plateia`, `monstro`, `presas`, corredor de visao |
| `projeto/palco23.gd`, `materiais23.gd`, `kit23.py` | lugares `vale floresta muralha` em escala de gigante, monstro e pecas soltas (rede, trilho, marmita, banheiro, placa...) |
| `gente23.py` | elenco novo: IRMAO e PREFEITO |
| `som23.py`, `fecha23.py` | passo gigante no quadro em que o pe toca o chao; espirro, rugido, mordida, enxame, gritaria (tudo sintetizado aqui) |
| `render23.py`, `folha.sh` | iguais aos da V2.2, com o projeto da V2.3 |

## Chaves do plano (metros; gigante em pe = 56 m; pessoa = 1,9 m)
- `colosso: {em: [[t,x,z,giro]], H: {pose humana}, D: {pose de cachorro}, forma 0..1, tomba [[t,graus,altura,rola]], olho, sobr, mira, boca [abre,largura], agita, ato, ato_de {grupo: ato}, voa {t, zonas, frac, dir, forca}, some, perto, cabelo_claro}`
  - `forma` de 0 a 1 = transformacao: cada pessoa sai do seu lugar, viaja e encaixa no lugar novo (bracos primeiro, cabeca por ultimo).
  - `H`: anda, corre, passo, fase0, agacha, torso, cabeca, bracoE/D [frente, abre, cotovelo, mao], peE/D [x,y,z], pontaE/D. `D`: corre, abano, cabeca, cauda [forca,x,y,z] (a ponta vai ate o ponto), pataXX.
  - atos: 0 segura, 1 se debate, 2 corre, 3 comemora, 4 senta/come, 5 parado.
- `plateia: [{n, area, y, ato, olha, corre, livre [[x,z,raio]], voo [vx,vy,vz,quando,espalha,rumo]}]`
- `monstro: {em, esc, ritmo, boca, olho, mira, inclina, bracoE/D}`
- pessoa em cima do corpo: `preso: {em: "G_<osso>", de: [x,y,z do gigante em pe], rot}`; objeto: `presas: [[peca, osso, [x,y,z], [giro,incl,rola], tamanho]]`; camera: alvo `{"move": "G_<osso>", "de": [...]}`
- `abre: [[ponto, raio, fundo]]` abre a multidao num ponto. Para quem esta `preso` isso ja e automatico.

## Cuidados aprendidos
- Quem tem nome some no meio da multidao: o corredor de visao tira so quem fica entre ele e a camera (`abre` por pessoa muda o raio).
- Duas pessoas em quadro vertical: no maximo 0,5 m cada uma para o lado.
- Topo da cabeca: subir 1,5 m acima da linha do corpo e por um `trilho`; de perto usar `cabelo_claro`.
- Floresta: arvore baixa dentro da clareira; arvore alta na frente da camera escurece tudo.
- Joelho e cotovelo tem gente extra (`joelho*`) para nao abrir buraco quando dobram.
- `:=` com valor vindo do arquivo de cenas da erro; `if x: a; b` numa linha so prende o resto da linha.
