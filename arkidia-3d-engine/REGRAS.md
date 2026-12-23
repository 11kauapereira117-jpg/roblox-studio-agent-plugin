# ARKIDIA: regras e decisoes permanentes

Referencia de qualidade: `episodios/clones` ("O problema dos clones"), aprovado e publicado. Motor aprovado = commit `f702e81`
(voltar: `git checkout f702e81 -- arkidia-3d-engine .github/workflows/arkidia-producao.yml`).

## As 20 regras de producao

Reunidas dos pedidos do dono do canal. Quem garante: D = diretor automatico, E = exame da previa, A = audio/montagem, R = escrita da historia.

1. Gancho nos primeiros 2 segundos, sem introducao. (R)
2. A regra do mundo aparece logo; depois contraste e virada. (R)
3. Cortes sincronizados com as palavras; nenhum momento morto. (D)
4. Nunca repetir o mesmo enquadramento em seguida. (D)
5. Ninguem parado sem fazer nada: rosto, cabeca ou maos sempre reagem. (D)
6. Ninguem olhando reto para a lente. (D)
7. Alternar close, medio, inteiro, aberto, aereo e travelling. (D)
8. Zoom controlado so na reacao ou na piada. (D)
9. Rosto inteiro no quadro e fora da faixa da legenda. (D, E)
10. Pes no chao; nenhum membro atravessa objeto, parede ou pessoa. (E)
11. Camera nao atravessa parede nem pessoa. (D, E)
12. Corpo adulto proporcional: sem cabeca gigante, sem sorriso permanente, sem gesto repetitivo. (D)
13. Roupa, cabelo e objetos iguais do comeco ao fim. (biblioteca)
14. Cenario novo por episodio; nao repetir rua, casa e corredor antigos por costume. (R)
15. Narrador jovem oficial (Puck), 1,12x, pausas de ate 0,17 s; pausa longa so antes de piada ou revelacao. (A)
16. Boca sincronizada so em quem fala; o narrador nao le a fala do personagem. (D, A)
17. Musica muda com a historia, abaixa sob a voz e some em silencio estrategico. (A)
18. Efeitos no tempo certo; narracao, dialogos, musica e efeitos em faixas separadas. (A)
19. Legenda pequena, branca, discreta, dentro da area segura. (A)
20. Historia, personagens e materiais originais; nada copiado de outros criadores. Publicar so com aprovacao. (R)

Formato: 1080x1920, 30 quadros, 1:50 a 2:10, -14 LUFS (perfis/tiktok_facebook.json). YouTube tem perfil proprio.

## Referencias ja estudadas (nao pesquisar de novo)

A Vida do Diego, Biel Edicoes, Poderirvem: gancho falado, 40 a 60 cortes por minuto, narrador que conta para amigos, reacao em close logo depois da acao,
montagem acelerada, humor seco, legenda pequena. Usar so a linguagem; nunca personagens, piadas ou materiais.

## Decisoes tomadas (nao refazer)

- Godot desenha, Blender exporta e examina. O motor Blender completo fica como reserva.
- Nada pago, sem cartao. Lightning AI nao e usado comercialmente enquanto a permissao nao estiver confirmada.
- Voz gravada no Lovable so com credito gratuito, em UM pedido com script pronto (o robo deles gastou 1,82 dos 1,88 creditos do dia so planejando; ver comentario em audio.py). Voz que faltou entra em `narracao/provisorio/` ate o credito renovar (`producao/audio.py`). Arquivo de som do Lovable nao tem link: vem em base64 com sha256.
- Tempo sempre contado do pedido ate a entrega, incluindo filas.
- Previa antes do render final. O render so refaz planos cuja imagem mudou.

## Uso comercial da infraestrutura (verificado em 23/12/2026; as paginas oficiais nao abriram nesta sessao, so pela busca)

| Servico | O que se encontrou | Situacao |
|---|---|---|
| GitHub Actions | Gratis em repositorio publico, 20 maquinas ao mesmo tempo, 5 Mac. Uma copia dos termos diz que Actions nao deve servir a atividade sem relacao com o projeto de software do repositorio; abuso pode suspender o uso. | RISCO. Nao proibe ganhar dinheiro com o video, mas render diario pode ser barrado. Bom para testes e poucos episodios; ter alternativa antes de produzir todo dia. |
| Lightning AI | Os termos citam proibicao de "commercial activities" sem consentimento escrito; nao ficou claro se atinge videos feitos la. | NAO USAR sem resposta por escrito do suporte. |
| Lovable (voz) | Termos de produto: o cliente e dono do que a IA gera, respeitados os direitos dos modelos. A pagina comum nao foi lida inteira. | PROVAVELMENTE PERMITIDO; confirmar na pagina de termos. |
| Godot, Blender, FFmpeg, Kokoro, Parakeet | Programas livres; os videos feitos com eles sao do autor. Parakeet (CC BY 4.0) so mede o tempo das palavras. | PERMITIDO |

Fontes: docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features, docs.github.com/en/actions/reference/limits,
lightning.ai/pages/terms-of-service, lovable.dev/product-terms, lovable.dev/terms, github.com/pycaret/pycaret-git-actions (copia dos termos).

## Investigado e descartado (nao testar de novo sem motivo novo)
- Mac do GitHub (placa Metal/Vulkan), 23/12/2026: 4 maquinas pedidas, nenhuma comecou em 20 min e o GitHub cancelou. Fila imprevisivel: nao serve para producao.
- Artefatos do Actions nao abrem na sessao (endereco bloqueado): tudo que a sessao precisa ler vai para o rascunho de release `video-EP`.
- Plano reprovado na previa: `"evitar": {"id_do_plano": 1}` na historia troca so aquela camera; 2, 3... tentam outras.
