# WORLDS 3D V2.2 (candidata): cachorros e coleiras

Camada nova por cima da V2.1; nada da V2.0 ou V2.1 foi alterado. Mesmo arquivo de cenas, com chaves novas.

| Arquivo | Para que serve |
|---|---|
| `caes22.py` | constroi as 10 racas (corpo, 30 e poucos ossos, pelo, rosto): CHIHUAHUA SALSICHA PUG BULLDOG POODLE HUSKY GOLDEN DALMATA ROTTWEILER PASTOR |
| `projeto/cao22.gd` | anima: marcha com pata presa no chao (anda, trote, galope), poses, humor, latido, lambida, orelha e rabo |
| `projeto/palco22.gd`, `cena22.gd` | coleiras, guia com tensao, cachorro no colo e na mochila, sentar no chao, objeto na boca |
| `kit22.py` | seis lugares (`adocao lar bairro parque canil arena`) e cerca de 45 pecas soltas. Entra no repositorio publico so depois do episodio publicado (as placas contam a historia); ate la vai na copia privada |
| `som22.py`, `fecha22.py` | latido no tom da raca, patas, lambida, tranco da coleira; ambientes dos lugares. Latidos CC0 em `som/` |
| `ganchos22.py` | gancho pronto `pequeno_manda`: rosto bravo colado na lente, arrasto pela guia, os dois rostos |
| `troca_gancho22.py` | troca so o comeco de um video pronto; imagem e som do resto sao copiados e conferidos |
| `render22.py`, `folha.sh` | desenha o video em blocos com cache; folha de conferencia |

## Chaves do plano
- `caes: {nome: {r, em, y, giro, faz, sente, olha, late [[t,forca]], pula [[t,dur,alt]], lambe [[a,b]], esc, veste [...], boca [[peca,esc,[giro,incl,rola],de,ate,[x,y,z]]], apoio [[t0,t1,"maoE",ponto]], colo {quem, modo bracos|abraco|mochila|alto, t, ate, dur, de, vem}, preso {em, de, rot}, mudo}}`
- `faz`: em_pe valente sentado deitado esparramado brinca encolhe puxa_frente puxa_tras apoiado empina carregado cheira agacha volante
- `sente`: calmo mandao bravo feliz medo susto triste confuso orgulho carinho sono desconfia riso
- `veste`: `coleira:HEX tachas borboleta:HEX gravata:HEX bone:HEX chef chapeu:HEX oculos:HEX alforje:HEX`
- `guias: [{de: {cao, osso: "boca"|"argola"}, para: "pessoa"|ponto, comp, cor, t, ate, grossa}]` (a grossura acompanha a distancia da camera)
- por pessoa: `coleira: HEX`, `puxado {cao, forca, t, ate, trancos [s]}`, `senta [de, ate]` (senta no chao)
- alvo `nome.rosto`: a pessoa olha o cachorro sem dobrar o pescoco inteiro

## Cuidados aprendidos
- Cachorro de 30 cm ao lado de gente de 1,9 m: o quadro precisa caber os dois; medir a largura do elenco (0,5625 x vista) antes de desenhar.
- Pata em `apoio` tem de ficar ao alcance do cachorro (chihuahua: ate 28 cm do chao).
- Objeto que o cachorro carrega vai em `boca`, nunca solto no ar em `move`.
- Gancho: rosto do bicho ocupa o quadro ja no quadro 0 (vista 0,74 a 0,64). No latido a cabeca sobe e mostra o focinho por baixo: mandar ele olhar para baixo, perto da lente (`olha` com y negativo), nunca `lente`. Conferir os quadros de PICO do latido, nao so os do meio.
- Trocar o gancho: gravar um arquivo de cenas so com os planos novos (`dur` = segundo do corte), desenhar em pasta nova e colar com `troca_gancho22.py`. O corte cai no inicio de um plano, que ja e quadro-chave.
