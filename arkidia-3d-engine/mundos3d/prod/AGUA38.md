# AGUA, MATERIAIS MOLHADOS E DOIS FORMATOS (aprovado pelo dono com 8,5 em 28/12/2026)
Ler so se o episodio tiver agua, material novo ou for para o YouTube. Exemplo completo: `v35/exemplo38.py`. Prova: `python3 prod/testa38.py`. Copiar a forma, nunca a historia (balsa, caixote e laranja ja foram usados).

## Formatos: `"formato"` no ep.json
| | `shorts` (padrao) | `youtube` |
|---|---|---|
| Video | 1080x1920, 30 fps | 1920x1080, 30 fps |
| Largura que cabe | `vista` x 0,56 | `vista` x 1,78 |
| Enquadrar | pessoa no meio, historia em pe | pessoa no terco, amigo ou lugar no outro lado; `vista` uns 25% menor |
| Legenda | 92, margem 330 | ajustada sozinha (66 pontos, a 73 da borda); mudar so com `legenda_youtube` |
Mesma acao, `dirige(...)` proprio para cada um. **Nunca esticar nem recortar um formato para fazer o outro.** `confere`, `mede`, `ver`, `render`, `fecha` e `audita` leem o formato sozinhos.
**Medido:** cena com agua, 0,8 s de maquina por quadro em pe e 0,9 s deitado; sem agua, cerca de 0,4 s. Sete minutos = 12.600 quadros: de 1 h 25 min a 3 h 10 min so de desenho (conta, nao medida). Desenhar por partes: `render EP planos 0,1,2`; bloco pronto nao se refaz.

## Agua: `fx=[dict(nome="agua38", ...)]` no plano
`nivel` altura (rua: chao .062); `golpes [[t do FILME, x, z, forca .2 a 1]]` = pancada que abre onda; `respingos [[t, x, z, forca]]`; `boias [[chave do move, meia largura, meio fundo, espuma]]`; `chuva` 0 ou 1; `n` riscos de chuva; `cor` (azul: turquesa e so do Teo); `pinga [[quem, osso, [x,y,z], n]]`; `espelho: false` economiza. `n: 0, chuva: 0` = agua sem chuva. Repetir os MESMOS golpes em todos os planos.
`v35/boia38.py` usa a mesma conta da agua desenhada: `balsa(...)` coisa larga que sobe, inclina e balanca com peso; `preso(...)` objeto em cima dela; `em_cima(...)` pessoa em pe nela; `boia(...)` objeto jogado que cai, afunda e volta a boiar, e nao atravessa a balsa (`balsa_=`).

## Molhado
Acontece sozinho em qualquer material perto da agua e onde o golpe espirra. Pessoa: `"molha": [[t do plano, 0 a 1]]`; peca que se mexe: `molha=dict(CHAVE=[[t do FILME, 0 a 1]])` no `fx`. Escurece e brilha pouco: roupa mais, pele quase nada.

## Materiais com relevo (nome no kit: `"nome"`)
`m22_madeira38`, `m22_corda38`, `m22_tijolo38`, `m22_metal38` (com ferrugem), `m22_folha38`, `m22_casca38` (fruta), `m22_vela38` (pano ao vento: malha de x 0 a 1, y 0 a -1, preso em cima). Ja existiam: `m16_vidro`, `m16_vidrop`, `m18_pano2`, `m22_couro`, `m22_grama`, `m22_asfalto`, `m24_terra`, `m16_comida`.
Pecas prontas (kit `pecas38`): `jangada38`, `pano38`, `caixote38`, `caco38_0` a `4`, `laranja38`, `jardineira38`, `balde38`, `lampiao38`.
Efeitos que ja existiam: `poeirao`, `estouro` (destruicao), `neve`, `polen`, `bafo`.

## Lugares do MUNDO VIVO
`"cenarios": ["feira"]` no ep.json troca a rua do mundo `tardinha` pela feira com ladeira; tambem `"padaria"` e `"moveis"` (por o nome do kit em `kits`). Montado sozinho.

## Reprovado se
Espuma cobre tudo; gota grande como bola; respingo branco chapado; onda passa e nada se mexe; objeto atravessa a balsa; roupa molhada com cara de plastico.
**Limites:** nivel da agua e um so por episodio com reflexo; ate 6 golpes, 4 boias e 16 contatos de pessoa por plano; asfalto molhado nao foi feito. Movimento e som nao sao vistos nem ouvidos pela maquina.
