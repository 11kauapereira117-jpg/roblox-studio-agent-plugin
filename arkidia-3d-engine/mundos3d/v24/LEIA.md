# WORLDS 3D V2.4 (candidata): giz que vira coisa de verdade

Camada nova por cima da V2.3; nada das versoes anteriores foi alterado. Mesmo arquivo de cenas, com chaves novas.

| Arquivo | Para que serve |
|---|---|
| `projeto/cena24.gd` | chaves `magia`, `furo`, `onibus`, `filhos`, `agacha`; `olha` aceita `{move, de}` |
| `projeto/palco24.gd`, `materiais24.gd` | lugar `rua`; risco de giz (`risco`), casca de giz (`veste_giz`), asfalto que abre |
| `kit24.py`, `gente24.py`, `desenhos24.json` | rua, 33 objetos, 9 pessoas e os desenhos prontos (entram no repositorio depois do episodio publicado) |
| `som24.py`, `fecha24.py` | giz riscando, nascendo e sumindo, freio, lataria, helice, latas; `estilo_legenda` por episodio |
| `troca_gancho24.py` | troca so o comeco de um video pronto; o resto e copiado sem recodificar |
| `render24.py`, `folha.sh`, `monta.sh` | iguais aos anteriores, com o projeto da V2.4 |

## Chaves do plano (metros)
- `desenhos` (no arquivo, fora dos planos): `{nome: [[cor, grossura, [[x,y],...]], ...]}`; x direita, y para cima.
- `magia: {nome: {giz, peca, em [x,y,z], giro, vira, esc, risca [t0,t1], nasce [t,dur], levanta [t,dur], deitado, anda [[t,x,y,z,giro,incl,rola]], apaga [t,dur], esfrega [t0,t1], giz_sai t, raio}}`. Quatro fases: risca, brilha, ganha corpo com casca de giz, fica de pe. `{"move": "ponta_nome"}` e a ponta do giz (para a mao).
- `furo: [{em [x,z], r numero|[[t,r]]}]` ate 3 por plano.
- `onibus: {chaves [[t,x,y,z,giro,incl,rola]], mola [[t,sobe,incl,rola]], cai, freio [[t,graus]], roda}`; gente dentro: `preso {em: "bus", de, rot}`.
- `filhos: [[peca, em, [x,y,z], [giro,incl,rola], [eixo, voltas/s]]]` (helice etc.). Pessoa: `agacha [t0, t1, quanto, tronco]`.
- `estilo_legenda: {fonte, tam, realce, contorno, margem}` no arquivo do episodio: vale so nele; `|` quebra em duas linhas.

## Cuidados aprendidos
- Giz branco some na calcada branca e preta: usar cor. No asfalto, branco funciona.
- Buraco precisa de parede dos dois lados e fundo escuro; sem isso aparece a cor do ceu.
- Objeto de 8 m no quadro vertical: `vista` 10 ou mais e camera de 3/4.
- Motorista dentro do veiculo inclinado: camera 10 graus acima e corpo compensado para tras.
- Funcao numa linha dentro de outra (`func(z): return x; return y`) engole o resto da linha.
