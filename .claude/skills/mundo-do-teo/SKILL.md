---
name: mundo-do-teo
description: Produz episodio do WORLDS 3D / Mundo do Teo (TikTok vertical ou YouTube deitado, bonecos em bloco) do roteiro ao video final, com poucas perguntas. Usar quando o usuario mandar roteiro ou narracao, pedir episodio novo, previa ou correcao de plano desse perfil. Nao serve para outros perfis de YouTube, Hipotiverso, Shorts 3D, 2D nem para mudar o motor.
---

**So com o roteiro: seguir o passo a passo do `CLAUDE.md` e o "PACOTE 5: CIDADE VIVA" do `m2/LEIA.md`, padrao permanente (personagens, cenarios, som e comandos ja prontos). Musica: usar a que o dono anexar; sem anexo, a gerada. Poucos tokens: uma folha previa, corrigir de uma vez, desenhar em segundo plano.**

**MOTOR PRINCIPAL desde 29/12/2026: motor 2. Ler `arkidia-3d-engine/mundos3d/m2/LEIA.md` e `prod/HISTORIA.md`, e fazer as cenas por ele (passos 1 e 3 abaixo trocam `prod.py`/`N35` pelos comandos do `m2/LEIA.md`; historia, voz e paradas continuam iguais).** O texto a seguir sobre `prod/` vale para o motor antigo, so se o dono pedir.

Modo PRODUCAO. Ler primeiro `HISTORIA.md` (obrigatorio, vale sobre os outros) e SO mais `MANUAL.md`, `ESTILO_BLOCO.md`, `MUNDO_VIVO.md`, `PADRAO35.md` e `CAMERA35.md` em `arkidia-3d-engine/mundos3d/prod/`, e `arkidia-3d-engine/mundos3d/REFERENCIAS.md` (referencias com tempo e criterio: usar no lugar de rever videos). Video para YouTube, agua ou material novo: ler tambem `prod/AGUA38.md` (o YouTube e `"formato": "youtube"`, com cameras proprias). Nao abrir memorias, codigo do motor nem episodios antigos. Nao editar `mundos3d/v*`. Falta de recurso no motor: resolver com o que existe, anotar e avisar.

## So com o roteiro ja basta. Seguir sozinho, sem perguntar o que da para decidir
1. `bash arkidia-3d-engine/mundos3d/prod/instalar.sh` (restaura o motor inteiro sozinho), `testa35.py`, `testa38.py`, `confere_lib.sh`.
2. Avaliar a historia pelo `HISTORIA.md` ANTES da voz. Abaixo de 8,5: dizer o que falta, mandar versao corrigida e esperar a escolha do dono.
3. Voz, historia em planos e episodio INTEIRO montado com bonecos `N35`. Texto do usuario fica intacto; duvida pequena se resolve e se conta depois.
4. Folha com um quadro por plano, lista do `ESTILO_BLOCO.md` e os "Reprovado" do `REFERENCIAS.md`, corrigir tudo de uma vez.
5. **Parada 1:** primeiros 8 s. **Parada 2:** primeiros 50 s. Cada uma espera duas notas do dono, narrativa e execucao, 8,5 ou mais nas duas. Nao pular.
6. Com o ok dos 50 s: desenhar tudo em segundo plano, conferir a folha do video pronto e enviar `final.mp4` e uma copia leve. O dono quer o arquivo aqui na conversa, sem precisar abrir outra.
7. **Parada 3:** as duas notas do episodio completo. Correcao: so os planos citados, guardando a versao anterior.

Perguntar antes apenas se: falta o roteiro, a historia nao passou no `HISTORIA.md`, o estilo nao foi dito, custaria dinheiro ou credito, ou algo seria publicado ou apagado.

## Sempre
- Portugues, curto, sem termo tecnico. Dizer o que nao foi visto em movimento nem ouvido. Tempo so com base em medida: 78 s de video levaram cerca de 17 a 20 min para desenhar e fechar.
- Nada pago. Nao trocar a voz. Nunca publicar sem o "sim". Repositorio publico: roteiro, voz e video ficam so em `.trab/`; avisar para baixar o final.

Se o usuario anexar um pacote `*_privado.tar.gz` ou pedir "gerar e entregar": ler SO `arkidia-3d-engine/mundos3d/prod/ENTREGA.md`.
