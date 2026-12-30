# Motor g1: boneco com esqueleto (Blender)
- `boneco.py`: esqueleto (ombro, cotovelo, punho, polegar e 3 dedos com 2 dobras), blusa e bracos numa malha so, rosto com troca seca. `pega` leva a palma a um ponto, `dedos` dobra, `osso` gira, `rosto_em` muda a cara.
- `pegada.py`: calcula quanto cada junta dobra para encostar num objeto redondo.
- `sala.py`: quarto, relogio, quadro de meme e luz.
- `susto5.py`: cena de exemplo (4 planos em 5 s). Copiar para fazer outra; cena de episodio fica fora do Git.
- `confere.sh CENA.py q0 q1 passo`: em cada quadro mede dedo solto (mais de 6 mm), peca que entra em outra (mais de 1 cm) e punho fora do lugar. **Tem de dar 0 ruins antes de desenhar.** Os 150 quadros levam 20 s.
- `desenha.sh CENA.py PASTA q0 q1`: desenho final em 4 frentes.
- Punho dobrado acima de uns 60 graus faz a palma entrar na manga: trazer o objeto para perto do corpo e alinhar a mao com o antebraco.
