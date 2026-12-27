# ARKIDIA: contexto principal (ler no inicio de TODA sessao)

Dono do canal: fala portugues, trabalha so pelo celular, quer respostas curtas e sem termos tecnicos. Manda roteiro ou narracao e recebe o video pronto.

## 1. Descobrir o perfil ANTES de mexer em qualquer coisa

| O pedido fala de | Perfil | Ler tambem |
|---|---|---|
| "E Se Fosse Voce?", episodio longo, YouTube horizontal, narracao de varios minutos, estilo hibrido inspirado no TOI | `ARKIDIA_YOUTUBE_LONG` | `ARKIDIA_YOUTUBE_LONG_MEMORY.md` |
| WORLDS 3D, mundo absurdo, cidade em miniatura, gigantes, Tel, referencia Gelo Roblox | `ARKIDIA_WORLDS_3D` | episodio: SO `../mundos3d/prod/MANUAL.md`; mexer no motor: `ARKIDIA_WORLDS_3D_MEMORY.md` |
| TikTok, Facebook, YouTube Shorts, vertical, criatura, clones, personagens 3D | `ARKIDIA_SHORTS_3D` | `ARKIDIA_SHORTS_3D_MEMORY.md` |
| Vertical em desenho 2D articulado | `ARKIDIA_SHORTS_2D` | `ARKIDIA_SHORTS_2D_MEMORY.md` |

- Video curto sem dizer 2D ou 3D, ou pedido que sirva a dois perfis: PERGUNTAR antes de alterar qualquer motor.
- Dizer ao usuario, em uma linha, qual perfil foi identificado.

### Dois modos do WORLDS 3D, nunca misturados
- **Producao** (roteiro, narracao, previa, correcao de plano): ler so o MANUAL, usar `mundos3d/prod/prod.py`, nao editar `mundos3d/v*`.
- **Desenvolvimento** (so quando o usuario pedir melhoria do motor): ler a memoria, criar camada nova, testar, aprovar, registrar. `prod.py preparar` recusa produzir com motor em mudanca.

## 2. Regras de separacao
1. Antes de editar: `python3 producao/motor.py quem ARQUIVO`. Se aparecer mais de um perfil, o arquivo e compartilhado.
2. Arquivo compartilhado: testar em todos os perfis listados e so entao `motor.py aceitar PERFIL ARQUIVO "teste feito"`. Se der, criar arquivo novo do perfil em vez de mudar o comum.
3. Antes de cada commit: `python3 producao/motor.py conferir` e `python3 -m unittest discover -s testes`.
4. Experimento nunca substitui versao estavel. Versao nova (V1.1...) entra em `perfis/motores.json` so com aprovacao do usuario. Nunca apagar o ramo `claude/clever-curie-sh23fc` nem reescrever o historico: as versoes estaveis moram nele.
5. Producao na versao aprovada: `motor.py abrir PERFIL PASTA` (ver ARKIDIA_RESTORE_GUIDE.md).

## 3. Regras permanentes do usuario
- Nada pago, sem cartao, sem gastar creditos. Nao usar Lightning AI comercialmente sem permissao escrita.
- Nunca publicar sem aprovacao. Nunca copiar personagens, roteiros ou identidade de outros criadores; so principios.
- Nao redesenhar personagem ou estilo aprovado. Nao trocar a voz aprovada ou enviada pelo usuario.
- Chaves so em GitHub Secrets; nunca no codigo, no log ou na conversa. O repositorio e PUBLICO: nada de quadros de terceiros, capturas do usuario ou video inedito nele.
- Nunca declarar pronto sem medir. Separar o que foi medido do que e estimativa. Tempo conta do pedido a entrega.
- Canal nao e infantil: nao marcar "conteudo para criancas".

## 4. Fim de cada episodio (obrigatorio)
1. Aprendizados, tecnicas aprovadas e reprovadas -> memoria do perfil.
2. Personagens, cenarios, objetos e movimentos novos -> arquivos da biblioteca do perfil e a lista na memoria dele.
3. Defeitos, causa e solucao -> `ARKIDIA_KNOWN_BUGS.md`.
4. Tempo por etapa, maquinas, tamanho e custo; o gargalo e uma otimizacao proposta -> memoria do perfil.
5. Mudanca de motor -> `ARKIDIA_CHANGELOG.md`; conferir + testes; commit e push.

## 5. Mapa
`ARKIDIA_ENGINE_REGISTRY.md` motores, versoes, backups · `ARKIDIA_RESTORE_GUIDE.md` recuperar · `ARKIDIA_KNOWN_BUGS.md` · `ARKIDIA_CHANGELOG.md` ·
`../ARKIDIA_GROWTH_RULES.md` 20 regras do longo · `../REGRAS.md` 20 regras dos curtos, licencas e testes ja descartados · `../ESTADO.md` historico detalhado
