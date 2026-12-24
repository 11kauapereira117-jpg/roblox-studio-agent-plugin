# Memoria: ARKIDIA_SHORTS_3D (TikTok, Facebook, YouTube Shorts)

Vertical 1080x1920, personagens 3D estilizados, edicao rapida, humor, acontecimento absurdo. Direcao 3D APROVADA; motor preservado, evolucao aguarda o proximo pedido do usuario.

- Dois visuais: adulto dos clones (`perfis/tiktok_facebook.json`, 30 quadros, `arkidia/adulto.py`) e "rico" do monstro dancarino (`perfis/curto.json`, 24 quadros).
- Fluxo do estilo adulto: skill `arkidia-episodio`, `producao/HISTORIA.md`. Fluxo do monstro: `episodios/monstro_dancarino/README.md`.
- `producao/diretor.py` depende de `producao/direcao.py`. NAO confundir com `direcao_longa.py`, que e do longo.
- Voz oficial: Puck (`perfis/narracao.json`). Kokoro em portugues foi rejeitada ("horrivel"). Trocar a voz sem refazer a imagem: `producao/encaixar.py`.
- Regras de edicao e as referencias ja estudadas: `../REGRAS.md`. Gancho nos 2 primeiros segundos, 40 a 60 cortes por minuto, reacao em close, legenda pequena.
- Biblioteca: `biblioteca/avatares.json`, `kits/` (Quaternius, CC0), `criaturas.json`, `gigantes/bailao.blend` (credito obrigatorio na descricao: `biblioteca/CREDITOS.md`), `dancas.npz`, `mapas/`.
- Publicados: "O problema dos clones" e "O monstro dancarino". Existe um rascunho de Facebook que NAO deve ser publicado.
- Todo video do canal deve chamar para outro video e manter a mesma voz.

## Ponto de restauracao (provado em 24/12/2026, antes da evolucao do motor)
Versao: commit `2878690fa93b520568aa562d46ae7411daa7f452`. A partir de `arkidia-3d-engine/`:

    python3 producao/motor.py abrir ARKIDIA_SHORTS_3D /abs/estavel
    cd /abs/estavel/arkidia-3d-engine/producao
    ARKIDIA_FERRAMENTAS=/abs/fer ARKIDIA_CAIXA=arkidia:godot python3 -c "import colab, local; local.preparar()"
    python3 -m uv pip install --python /abs/fer/python/bin/python opencv-python-headless==5.1.0.95
    ARKIDIA_FERRAMENTAS=/abs/fer ARKIDIA_CAIXA=arkidia:godot ARKIDIA_OBRA=/abs/obra python3 -c "import sys, colab, local; sys.argv = ['local.py', '/abs/estavel/arkidia-3d-engine/episodios/teste_10s', '--partes', '2']; local.main()"

A linha com `preparar` instala Blender, Godot e vozes, mas ESQUECE o opencv, que os efeitos de pos-producao (`pos.py`) exigem: sem a linha seguinte a montagem falha. Nessa versao usar sempre `import colab, local` nessa ordem: `local.py --preparar` direto falha (ver KNOWN_BUGS).
Prova: ferramentas baixadas do zero; `teste_10s` completo ate o MP4 (240 quadros, com som; a primeira montagem falhou por falta do opencv e passou depois de instalado; legenda e duracao dos planos diferem do MP4 antigo porque o padrao mudou depois dele, antes da versao estavel); planos a3, m2 e b2 do monstro dancarino (53 quadros) iguais aos do video publicado (PSNR 34 a 44 dB, so compressao).
Backups antigos: 470 de 470 arquivos (3,5 GB) baixados com soma igual; lista em `shorts_backups.sha256`.
Monstro dancarino: tempos e sons finais em `episodios/monstro_dancarino/pronto/`. O MP4 dele NAO esta no GitHub; os quadros podem ser refeitos por esta versao.
Clones: MP4, trilhas e quadros estao nos rascunhos; o motor daquele dia e `f702e81` (nao redesenhado neste teste).

## Medido
Clones: 2 h 34 min do pedido a entrega. "A prova": 57 min (meta de 20 a 35 NAO atingida; maquinas paradas na instalacao e rodadas de correcao). Teste de 10 s: 62 s de producao.
Aprovar em 540x960; 1080x1920 so depois de aprovado.

## Reprovado, nao voltar
Massinha, brinquedo, pastel, tudo arredondado; stickman; humano arredondado feito do zero; cabeca gigante, sorriso permanente, gesto infantil.

## Perfil HORROR (experimental, episodio "Todo mundo tem um monstro de estimacao")
- Fluxo: `episodios/sombra_tres_batidas/direcao.py A|B PASTA` -> `producao/desenhar.py PASTA 720x1280` -> `producao/horror.py PASTA/quadros narracao.wav pistas.json saida.mp4`. Olhar antes: `producao/amostra.py` (cerca de 1 min por cena).
- Poses por chaves em segundos: acao `cena` (`arkidia/encenar.py`), curva "seco" para golpe, maos em `"SOMBRA:RightLowerArm:.55"`.
- Guardioes: SOMBRA, MUSGO, BRUMA, FERRUGEM. Expressao so com palpebras: feroz, atento, terno, triste, medo, sereno. Pessoas: LUCAS_R, PAI_R, MENINO_R, MENINA_R.
- Cenario `quarto18` (manha, atual, noite); objeto BOLO. Som `tres_batidas` e fixo: nunca mudar dentro do episodio.
- Legenda: Anton amarela com contorno preto, destaque branco, centro em 66% da altura.
- Medido em 24/12/2026 (4 processadores, sem placa de video): 240 quadros 720x1280 em 10 min por versao; do pedido as duas aberturas, 64 min (inclui criar personagens, criaturas e quarto).
- Em aberto: a rua (`avenida`) ainda tem cara de desenho perto do quarto; cena "ao nascer" merece um berco.

## HIBRIDO (humanos 2D originais + criaturas e cenarios 3D), identidade aprovada para teste em 24/12/2026
- Fluxo: `hibrido/originais/episodio.py DIRECAO OBRA roteiro|atores|montar CENA|conferir`; cenario por `hibrido/fazer.py exportar`; desenho por `hibrido/fazer.py desenhar`; som e legenda por `producao/horror.py`. Direcao modelo: `episodios/sombra_tres_batidas/hibrido.py` + `pistas.py`.
- Refazer plano: exportar numa obra nova, `SO="a1 b2"` na montagem, desenhar so aqueles quadros. Nunca misturar versoes dentro de um plano.
- Som: pistas com `limpo`, `nivel` (curva da trilha) e poucos efeitos. Trilha muda nas tres batidas (`toc`) e antes da revelacao.
- Close: legenda sobe (quarto item) para nao cobrir a boca. Sempre dois olhos inteiros.
- Medido: 2.694 quadros 720x1280; desenho ~1,4 a 2 s por quadro sem placa de video (77 min a primeira passada, 25 min as cenas finais e refeitas); humanos do episodio em 78 s; montagem ~2 min; MP4 ~1 min.
- Gargalo: desenho do Godot. Proposta: nao rodar amostras junto (dobrou o tempo do primeiro bloco) e desenhar as cenas calmas so depois da direcao fechada.
