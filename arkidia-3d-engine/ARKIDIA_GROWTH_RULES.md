# ARKIDIA: 20 regras permanentes de crescimento

O diretor do perfil `ARKIDIA_YOUTUBE_LONG` (`producao/longo.py`) consulta `producao/regras_crescimento.py` antes de cada episódio e grava uma checklist ao lado do vídeo pronto.
**Trava**: sem isso o episódio não começa. **Mede**: sai na checklist. **Pessoa**: depende de decisão ou dos números do canal; ainda não é automático.

| # | Regra | Como é cumprida |
|---|---|---|
| 1 | Nicho e proposta claros por canal | Pessoa. Canal brasileiro "E Se Fosse Você?" (nome provisório): "E se você pudesse..." e "Nesta cidade..." |
| 2 | Públicos brasileiro e internacional separados | Trava: idioma do roteiro igual ao do perfil |
| 3 | Vídeos longos primeiro neste canal | Perfil: 8 a 20 min, 16:9 |
| 4 | Formatos narrativos repetíveis | Pessoa: os dois formatos da regra 1 |
| 5 | Thumbnails reconhecíveis: um rosto grande, uma emoção, até 4 palavras | Pessoa aprova; trava se faltar `thumbnail` |
| 6 | Título e thumbnail validados antes de produzir | Trava: `titulos` e `thumbnail` |
| 7 | Gancho desde o primeiro segundo | Trava: o primeiro plano precisa falar. Mede: voz antes de 0,5 s |
| 8 | Calendário constante | Pessoa |
| 9 | Pesquisar e validar a ideia antes do roteiro | Pessoa |
| 10 | Uma voz oficial por canal | `vozes` do roteiro. A voz oficial em português deste canal ainda precisa ser escolhida |
| 11 | Banco permanente com 50 ideias ou mais | Pendente |
| 12 | Playlists estratégicas | Trava: `playlist` |
| 13 | Todo episódio termina chamando outro, com a mesma voz | Trava: `proximo` |
| 14 | Ler comentários em busca de ideias | Pessoa |
| 15 | Medir tempo, custo e recursos | Mede em todo vídeo |
| 16 | Documentar e automatizar o que se repete | Elenco, gestos, rostos e cenários em `godot_longo/` |
| 17 | Preparar versões em outros idiomas | Texto separado da cena; voz, música e efeitos em faixas separadas (a fazer na próxima prévia) |
| 18 | Shorts que levam aos vídeos longos | Pessoa |
| 19 | Análise semanal: CTR, retenção, views, inscritos, receita | Pessoa, com os números do canal |
| 20 | Constância por 6 meses, ajustando pelo resultado real | Pessoa |

Checklist automática: narrativa (voz no início, duração dos planos), visual (quadro preto, imagem parada, cortes por minuto), sonora (volume, pico), comercial (título, thumbnail, playlist, próximo) e custo. Roteiro com `"teste": true` pula apenas as travas comerciais.
