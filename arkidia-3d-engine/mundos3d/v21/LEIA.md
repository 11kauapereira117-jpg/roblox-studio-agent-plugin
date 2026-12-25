# WORLDS 3D V2.1 (CANDIDATA: so vira estavel com aprovacao do usuario)
Camada por cima da V2.0, que segue intocada. Mesmo formato de cenas (`../v20/LEIA.md`); tudo abaixo e a mais.

| Quero | Uso |
|---|---|
| Desenhar | `render21.py LIB CENAS.json SAIDA 1080x1920` (dentro da caixa; no maximo 4 ao mesmo tempo). Refaz so o plano que mudou; se cair, rodar o mesmo comando continua |
| Rascunho so com cenas mudando | igual, `270x480 --so-cenas`; blocos escolhidos: `--so 0,87` |
| Fechar | `fecha21.py CENAS.json PASTA FONTE SAIDA.mp4 NARRACAO` |
| Escrever cenas | `diretor21.py`: `camera`, `camera_da_acao`, `atua`, `anda`, `corre`, `salta`, `cai`, `abraco`, `carrega`, `golpe`, `de_maos_dadas`, `gigante`, `ambiente`, `distribui`, `moradores`, `gancho`, `Filme`, `confere` |
| Amostras sem historia | `ganchos21.py SAIDA.json` (5 aberturas), `prova21.py SAIDA.json` (contato e gigantes) |
| Medir contato em cm | abrir com `--cena projeto/contato21.gd`; linhas `K {json}` no log |

## Chaves novas nas cenas
- `contato: [{tipo: "abraco", a, b, t, ate, forca}]`: aproxima, um braco por cima e outro por baixo, mao espalmada contornando o corpo.
- `gente.X.continua: true`: mesma pessoa do plano anterior, mesma acao e tempo (continuidade ao trocar a camera).
- `carrega: {peca, t, de, ate, para, peso, esc}`: agacha, pega dos dois lados, inclina pelo peso, leva e solta.
- `reage: [[s, dx, dz, forca]]`: prepara, leva o golpe, volta. `peso: [[s, -1..1]]`: troca a perna de apoio. `toca` aceita `{quem, osso, de}`.
- Gigante = morador ampliado (`gigante("MAE")`): mesmo corpo, pele e rosto. Luz propria (`luz_gigante`) e fora da neblina. `firme: false` nele.

## Aberturas (`gancho`)
`gigante_aparece`, `regra_no_corpo`, `queda_no_mundo`, `contagem`, `mundo_errado`. Em todas: quadro 0 ja com problema, mundo legivel, regra PROVADA na tela pelo `regra.antes` (obrigatorio preencher), reacao do heroi. Sao ponto de partida: trocar alvo, gestos, objeto da frente e luz; nunca a mesma abertura em dois videos seguidos.

## Niveis de plano
A decisivo (gancho, virada, emocao, piada final): quadro ajustado a mao, camada da frente, 2 ou mais acoes, conferir em 540x960. B desenvolvimento: biblioteca com variacao. C ligacao: automatico. Nenhum nivel abaixo do padrao da validade.

## Conselho Criativo (toda producao; aprovar so com os 5)
Cada um responde com o SEGUNDO do video que prova a resposta; sem prova, vale "nao verificado". Comparar lado a lado com o episodio da validade e com as notas dos videos do Gelo.
1. **Gancho e retencao**: quadro 0 segura sem som? a regra foi mostrada, nao so dita? algo novo a cada 2 s?
2. **Roteiro**: um problema so, que piora? o objeto do comeco resolve? piada depois da solucao?
3. **Concorrencia**: o que o Gelo faria melhor neste trecho? o que e so nosso?
4. **Animacao e edicao**: maos encostam, pes nao escorregam, golpe tem preparo e reacao, nada atravessa, corte nao esconde defeito?
5. **Arte**: 3 camadas, sombra de contato, gigante do mesmo material, paleta do ato, fundo vivo?
Passo a passo: `confere(C)` -> rascunho 270x480 -> folha de quadros -> corrigir por nivel (A primeiro) -> final -> fecha21. Preto, congelado e volume certos NAO aprovam nada sozinhos. Fala, volume e fluidez: conferencia humana.

## Cuidados
- Narracao, cenas de episodio, imagens e videos ficam FORA do repositorio (e publico).
- Erro de programa no Godot nao fecha sozinho: gravava ate encher o disco. O `render21.py` encerra e avisa.
- `INTERIOR` limita o recuo da camera onde o piso acaba.
