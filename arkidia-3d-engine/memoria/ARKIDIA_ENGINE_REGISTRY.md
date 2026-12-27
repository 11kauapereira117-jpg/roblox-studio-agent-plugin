# Registro dos motores

Fonte automatica: `perfis/motores.json` (lista de arquivos por perfil). Conferir: `python3 producao/motor.py conferir`.

| Perfil | Onde fica | Versao estavel | Commit | Prova |
|---|---|---|---|---|
| ARKIDIA_YOUTUBE_LONG | `godot_longo/`, `producao/longo*.py`, `producao/direcao_longa.py`, `perfis/ARKIDIA_YOUTUBE_LONG.json` | `ARKIDIA_YOUTUBE_LONG_V1.0_STABLE` | `68134d2` | episodio 1 (10 min 6 s), aprovado |
| ARKIDIA_YOUTUBE_LONG (experimental) | `longo2/` (ramo `claude/experimento-hibrido-25d`, nunca apagar) | V2, AGUARDA APROVACAO | ultimo commit do ramo | teste de 32,6 s; personagens e ambiente 3D |
| ARKIDIA_SHORTS_3D | `arkidia/`, `godot/`, `producao/diretor.py`, `producao/direcao.py`, `producao/episodio.py`, `perfis/tiktok_facebook.json` e `perfis/curto.json` | `ARKIDIA_SHORTS_3D_V1.0_STABLE` | `2878690` | "O monstro dancarino" e "O problema dos clones", publicados |
| ARKIDIA_SHORTS_2D | `godot2d/`, `producao/dois_d.py`, `perfis/curto2d.json` | `ARKIDIA_SHORTS_2D_V1.0_STABLE` | `2878690` | previa de 10 s; nunca fez episodio completo |
| ARKIDIA_WORLDS_3D (anterior) | `mundos3d/` ate `v15/` + `episodios/pia/` (ramo `claude/experimento-hibrido-25d`, nunca apagar) | `ARKIDIA_WORLDS_3D_V1.5_STABLE` | `ec5bea6bd91baee3ba65a898ff2b39e8cd65a33b` | episodio da pia aprovado; restaurado em pasta limpa em 25/12/2026: 7 modelos identicos byte a byte, 24 quadros iguais aos aprovados |
| ARKIDIA_WORLDS_3D | `mundos3d/v34/` (ramo `claude/experimento-hibrido-25d`, nunca apagar; precisa das camadas anteriores) | `ARKIDIA_WORLDS_3D_V3.4_STABLE` | `3c0d291a72989ad07f2ead2b52e849245cd0f221` | base do Mundo do Teo; biblioteca refeita a partir de clone limpo do GitHub |
| ARKIDIA_WORLDS_3D (anterior) | `mundos3d/v20/` (mesmo ramo; precisa de v12 a v18) | `ARKIDIA_WORLDS_3D_V2.0_STABLE` | `9bc9d9acea592b9777d7361d693da513ca4b38da` | primeiro episodio inteiro no padrao de arte aprovado; restauracao parcial em pasta limpa: 9 arquivos identicos |
| ARKIDIA_WORLDS_3D (experimental) | `mundos3d/v16/` (mesmo ramo; precisa da V1.5) | V1.6, AGUARDA APROVACAO | ultimo commit do ramo | luz, materiais, impacto e som; estreia no proximo episodio |
| ARKIDIA_WORLDS_3D (anterior) | `mundos3d/` (ramo `claude/experimento-hibrido-25d`, nunca apagar) | `ARKIDIA_WORLDS_3D_V1.1_STABLE` | `2cdd2fa4455066118eba16bf68a84a5f38dc778c` | trilha automatica aprovada; primeiro episodio completo (panetone) |
| ARKIDIA_WORLDS_3D (experimental) | `mundos3d/v12/` (ramo `claude/experimento-hibrido-25d`, nunca apagar) | V1.2, incorporada na V1.5 | ultimo commit do ramo | camada da V1.5; restauracao da V1.1 conferida em 24/12/2026: arquivos identicos |
| ARKIDIA_WORLDS_3D (experimental) | `mundos3d/v13/` (mesmo ramo; precisa de `mundos3d/v12/`) | V1.3, incorporada na V1.5 | ultimo commit do ramo | acabamento limpo; camada da V1.5 |
| ARKIDIA_WORLDS_3D (anterior) | `mundos3d/` (ramo `claude/experimento-hibrido-25d`, nunca apagar) | `ARKIDIA_WORLDS_3D_V1.0_STABLE` | `54ebea1eefc37a3359b4e306d566f45b8a77858e` | restaurado em pasta limpa, imagem igual a da previa aprovada; ainda sem episodio completo |

Clones foi feito no commit `f702e81`, tambem guardado no historico.

Referencia permanente (commit completo):
- LONG `68134d22926effc04a435e58a281b5547636b492`
- 3D e 2D `2878690fa93b520568aa562d46ae7411daa7f452`

As tags com esses nomes ainda NAO estao no GitHub: a sessao de 24/12/2026 nao tinha permissao para enviar tags (erro 403). O commit completo cumpre o mesmo papel enquanto o ramo `claude/clever-curie-sh23fc` existir: nunca apagar esse ramo nem reescrever o historico dele. Pendente: criar as tags pelo site do GitHub.

## Compartilhado (mudar aqui afeta mais de um)
- `producao/montar.py`, `pos.py`, `som_jovem.py`, `voz.py`, `alinhar.py`, `ritmo.py`, `lexico.py`, `Dockerfile`, `fontes/`: os tres.
- `producao/dois_d.py` e `godot2d/traco.gd`: 2D e longo. `producao/acervo.py` e `biblioteca/som/`: 3D e longo. `perfis/narracao.json`: 2D e 3D.

## Backups
| O que | Onde | Conferido em 24/12/2026 |
|---|---|---|
| Codigo, personagens, cenarios, movimentos, sons, fontes, narracao e direcao do ep. 1 | repositorio, ramo `claude/clever-curie-sh23fc` | sim |
| 193 cenas desenhadas do ep. 1 em 1080p (33 pacotes, 1,44 GB) | rascunho de release `longo-ep01_desenhos-v1` (id 495457622); somas em `ep01_pacotes.sha256` | 33 de 33 somas iguais; 193 de 193 planos; 14.556 de 14.556 quadros |
| Quadros e videos dos curtos | rascunhos `video-clones`, `quadros-clones-1080`, `video-segunda_voz`, `quadros-segunda_voz-720`, `video-prova`, `quadros-prova-1080`, `video-abertura_*`, `video-quiet_town*` | 470 de 470 arquivos com soma igual (`shorts_backups.sha256`) |

Rascunho de release so aparece para quem administra o repositorio. NAO apagar nem publicar.
O MP4 final do ep. 1 (332 MB, SHA-256 em `ep01_pacotes.sha256`) NAO esta no GitHub: a sessao nao pode criar releases e o video e inedito num repositorio publico. O usuario deve guardar o arquivo entregue; sem ele, o guia remonta o video a partir dos pacotes.

## Dependencias (enderecos testados em 24/12/2026)
| Peca | Versao | Origem | SHA-256 |
|---|---|---|---|
| Godot | 4.8-stable, Linux x86_64 | github.com/godotengine/godot, versao 4.8-stable | `282e94c68452b889e85f8ce42bc08ddc3bab8fce0633c567ddd4856c02e1942a` (programa) |
| Blender (3D) | 5.0.1 | download.blender.org | ver `scripts/colab.py` |
| Kokoro voz e vozes | model-files-v1.0 | github.com/thewh1teagle/kokoro-onnx | em `producao/colab.py` |
| Parakeet TDT 0.6B v3 (marca palavras, CC BY 4.0) | int8 | github.com/k2-fsa/sherpa-onnx, `asr-models` | em `producao/colab.py` |
| Supertonic 3 (voz reserva) | int8 2026-05-11 | github.com/k2-fsa/sherpa-onnx, `tts-models` | `82fa96f91c4ef8abaae3a14a3f4153facf88bed821d1f7331cec2700f432c427` |
| Bibliotecas Python | `producao/requisitos.txt` | pypi.org | - |
| Sistema (FFmpeg 8.0.1, Mesa 26.2.4, xvfb) | Ubuntu 26.04 | `producao/Dockerfile` | - |
