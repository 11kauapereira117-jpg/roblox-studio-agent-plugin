# Memoria: ARKIDIA_SHORTS_2D

Motor original de animacao 2D articulada, vertical. PRESERVADO: manter personagens, cenarios, movimentos e edicao.

- Codigo: `godot2d/` (`traco.gd` traco, `leo.gd`, `monstro.gd`, `rua.gd`, `palco.gd`, `conferir.gd` confere pes, pernas e olhos). Instrucoes em `godot2d/README.md`. Perfil `perfis/curto2d.json`.
- Fazer: `python3 producao/dois_d.py episodios/previa2d --obra /abs --python ... --voz ... --godot ... --caixa IMAGEM`.
- Situacao real: provado em uma previa de 10 s (`episodios/previa2d`); nenhum episodio completo foi feito nele.
- `traco.gd` tambem e usado pelo motor longo: mudou aqui, testar la.
- 24/12/2026: versao estavel contra a atual, 240 de 240 quadros e som identicos.
- Comparar duas versoes sempre com o mesmo `--partes`: dividir diferente muda a pose nas emendas. MP4 nunca sai igual byte a byte; comparar os quadros e a `trilha.wav`.
