# Perfil 2D articulado (Godot 2D)

Mesma narração, direção de som, legenda e montagem do 3D; só o desenho é outro. Tudo é desenhado por código, sem imagem de terceiros.

- `traco.gd`: base. Toda peça vai de junta a junta, com contorno, sombra e luz de recorte; membro não se solta.
- `leo.gd`, `monstro.gd`: personagens. Recebem a pose pronta do quadro.
- `rua.gd`: cenário em camadas com parallax.
- `palco.gd`: direção da cena (poses, câmera, luz, efeitos). Nesta prévia ela ainda é escrita para esta cena, não sai do roteiro sozinha.
- `conferir.gd`: mede deslize do pé, esticamento da perna e presença dos olhos em todos os quadros.

Produzir: `python3 producao/dois_d.py episodios/previa2d --obra ... --python ... --voz ... --godot ... --caixa ...`
