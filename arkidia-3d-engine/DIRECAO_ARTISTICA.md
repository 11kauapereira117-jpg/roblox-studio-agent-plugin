# Padrao visual 3D APROVADO em 23/12/2026 (congelado)

Referencia: imagens de `biblioteca/direcao_artistica/padrao_3d/`. Codigo: `"visual": "rico"` no roteiro
(`arkidia/avatar.py`, `pintura.py`, `kits.py`, `reinos.py`, `magias.py`, `bichos.py`, `biblioteca/avatares.json`, `biblioteca/kits/`).
Nao alterar personagens, cenarios, materiais nem efeitos sem pedido do usuario. O que vem abaixo e o padrao anterior, mantido como historico.

# Direcao artistica (aprovada)

Extraida de quatro videos de referencia (576x1024, 30 fps, 652 s, 361 cortes detectados). Servem de padrao de
qualidade; personagens, roupas e cenarios do ARKIDIA sao originais.

| Tema | Regra |
|---|---|
| Proporcao | Cabeca com cerca de 28% da altura, tronco e pernas iguais, bracos em bloco ate o quadril |
| Geometria | Blocos de cantos macios; membro dobra sem emenda aparente |
| Cabelo e acessorio | Volumes esculpidos com mechas e brilho suave |
| Roupa | Pecas 3D separadas: gola, punho, barra, bolso, ziper; tecido com trama |
| Rosto | Desenho plano com traco grosso; olho oval no neutro, olho branco grande no susto; gota e lagrima em volume |
| Luz | Uma cor quente contra uma fria, contorno no personagem, brilho nas lampadas |
| Cenario | Fundo sempre mobiliado, em 3 camadas de profundidade |
| Monstro | Anatomia organica e textura realista, em contraste com os blocos |
| Camera | Vertical, lente de 24 a 30 mm, altura do peito ou mais baixa, fundo levemente desfocado |
| Edicao | Plano mediano de 1,5 a 1,7 s |

Codigo: `arkidia/pecas.py` (materiais e cenario), `figurino.py` (personagens), `quadros.py` (cenas), `acabamento.py`
(ruido, brilho, cor). Render: `scripts/render_quadros.py` ou o workflow **ARKIDIA - Quadros-chave**.

## Animacao

`arkidia/cena_aprovacao.py` (atuacao e cameras), `arkidia/contato.py` (medidas), `scripts/gerar_aprovacao.py`. O workflow
**ARKIDIA - Teste de 15 segundos** reprova o video antes do render se, em qualquer frame, um pe de apoio deslizar mais de
1,2 cm, um corpo descer 3 cm do chao, entrar 3,5 cm em objeto ou 6 cm em outro corpo (a folga cobre tecido, cabelo e
almofada). Rosto: `Ator.rosto(expressao, piscar=, boca=, sobr=)` redesenha os tracos a cada frame.
