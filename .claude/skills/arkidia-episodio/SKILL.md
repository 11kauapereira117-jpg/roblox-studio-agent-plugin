---
name: arkidia-episodio
description: Produz um episodio da ARKIDIA do roteiro ao MP4 (historia, narracao, previa, render no GitHub, conferencia). Usar quando o usuario mandar um roteiro ou pedir um episodio, correcao de plano ou nova voz.
---

Primeiro: `arkidia-3d-engine/memoria/ARKIDIA_MASTER_CONTEXT.md` e identificar o perfil. Os passos abaixo sao SO do ARKIDIA_SHORTS_3D (estilo adulto). WORLDS 3D: `arkidia-3d-engine/mundos3d/v12/ROTEIRO.md` (plano e fichas antes de desenhar). Episodio longo: seguir `memoria/ARKIDIA_YOUTUBE_LONG_MEMORY.md`. 2D: `memoria/ARKIDIA_SHORTS_2D_MEMORY.md`. No fim, cumprir a secao 4 do contexto.

Ler `arkidia-3d-engine/REGRAS.md` e `arkidia-3d-engine/producao/HISTORIA.md` (secao "Estilo adulto"). Nao ler o codigo do motor nem pesquisar referencias de novo.
Anotar a hora em que o roteiro chegou: o tempo informado e o total ate a entrega.

1. **Historia**: escrever `arkidia-3d-engine/episodios/EP/historia.json` (`"estilo": "adulto"`). So texto e deixas; cameras e poses sao automaticas.
   `python producao/diretor.py episodios/EP/historia.json` acusa erro de lugar, pessoa, gesto ou espaco em segundos.
2. **Voz**: `python producao/audio.py pedido EP` escreve a mensagem; enviar igual ao Lovable (projeto em `perfis/narracao.json`). O pedido ja leva um script pronto:
   planejar de novo gasta os creditos gratis do dia. Bloco que nao vier: por voz do Kokoro em `narracao/provisorio/NOME.flac` e seguir; `pedido` volta a pedir so esse bloco. Quando terminar, ler cada
   `media/EP/b64/NOME.txt` e `sha256.txt` com o leitor de arquivos (respostas grandes ficam salvas em tool-results) e rodar
   `ARKIDIA_OUVIDO=... python producao/audio.py receber EP PASTA_DAS_RESPOSTAS`.
3. **Previa**: `pedidos/producao.json` = `{"episodio":"EP","tamanho":"1080x1920","etapa":"previa","pedido":N}`, commit e push. Baixar do rascunho de release `video-EP` (artefatos ficam num endereco bloqueado na sessao):
   `problemas.txt` e folhas com 3 instantes por plano. Corrigir pela historia (`{plano medio}`, `{mostra X}`, trocar gesto); `"evitar": {"p12ab34": 1}` troca a camera so desse plano; `"semente"` troca todas.
   Reexaminar so os corrigidos: `"so": ["p12ab34"]`. A previa pode rodar enquanto a voz e gravada: usa voz provisoria.
4. **Final**: mesmo arquivo com `"etapa":"final","examinado":true`. Planos ja prontos sao reaproveitados.
5. Baixar o MP4 do rascunho de release `video-EP`, conferir duracao, som e folha de quadros, entregar o MP4, a capa vertical, a descricao e o tempo total. Nao publicar sem aprovacao.

Tempos medidos em 23/12/2026 (76 planos, 94 s): ver a tabela em `REGRAS.md`. Maquina parada mais de 5 min sem dizer "Pacotes": mandar o pedido de novo com outro numero; os planos prontos sao reaproveitados e so os que faltam vao para outra maquina.
