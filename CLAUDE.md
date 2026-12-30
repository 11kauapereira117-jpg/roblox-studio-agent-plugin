# MUNDO DO TEO (WORLDS 3D), em `arkidia-3d-engine/mundos3d/`

O dono fala portugues, trabalha so pelo celular e quer respostas curtas, sem termos tecnicos.
Esta regra vale so para pedidos do Mundo do Teo. O plugin do Roblox (`skills/`, `evals/`, `assets/`, `README.md`) e outro projeto: nao mexer nele por causa do Teo.

**PRIMEIRO: ler `PADRAO.md` (raiz). E a regra mais nova do dono (30/12/2026) e vale sobre tudo abaixo, inclusive as paradas para aprovacao, os dedos e o visual fosco.**

## PADRAO PERMANENTE (aprovado pelo dono em 30/12/2026): "Cidade Viva"
Ja esta pronto em `arkidia-3d-engine/mundos3d/m2/`. **Nao refazer, nao trocar, nao "melhorar" o motor sem pedido.** So criar a cena do episodio.
- **Bonecos:** bloco liso e fosco, mao = ponta do braco (sem dedos), olho pequeno (`simples4.py`). Teo sempre de bone verde e oculos; prefeito recorrente. Figurantes de `turma4.py`, sem gemeos, cada um fazendo algo.
- **Movimento:** sempre do pacote pronto (`ual4.py`, `Trilha`), nunca caminhada feita a mao. Pe no piso real (asfalto -.07, calcada .02), joelho dobra, ninguem flutua nem atravessa.
- **Atuacao:** Teo anda, vira, agacha, pega coisas; nao posa nem olha sempre para a camera. Rosto muda com a acao, boca mexe na fala.
- **Camera:** corte a cada 1,5 s, angulo diferente em cada corte (costas, lado, de cima, rente ao chao, olhos do Teo, close na mao); no maximo 2 de frente a cada 10 s.
- **Cenario:** `cidade4.py`, dia claro e detalhado; mundo, cores, lojas e monstro novos em cada episodio.
- **Historia:** 1a pessoa, comeca com "Nessa cidade" e o absurdo no primeiro segundo, humor brasileiro, sentimento, virada, "Parte 2?" sobre a cena. De 1:30 a 2:00 (minimo 1 min).
- **Som:** voz Fenrir pelo Lovable, sem respiro e um pouco acelerada; musica que o dono anexar; efeito em corte, passo, queda, porta, vento. Legenda branca com uma palavra colorida, sem cobrir a acao.
- **Imagem:** 1080x1920, 24 quadros por segundo, modo RAPIDO (opcao 2, aprovada em 30/12/2026): sem borrao de movimento, ~29 a 34 min por minuto de video (estimativa). E o padrao do `faz4.sh`. Se o dono pedir a configuracao antiga: `MODO=antigo ./faz4.sh ...` (pasta de quadros nova, ~66 min por minuto).

## Passo a passo de um video novo
1. `bash arkidia-3d-engine/mundos3d/prod/instalar.sh`; em `m2/`: `./instala.sh PASTA` (dentro de `.trab/`) e `export M2=PASTA`.
2. Ler `prod/HISTORIA.md` e o "PACOTE 5" do `m2/LEIA.md`. Historia abaixo de 8,5: mostrar versao melhor antes da voz.
3. Voz: `prod/pedido_voz_fenrir.txt` pelo Lovable (so credito gratis), depois `m2/voz4.py`, que ja devolve a legenda.
4. Copiar `m2/exemplo5.py` para `m2/cenas2/EPISODIO.py` (fica fora do Git) e montar o episodio inteiro.
5. `./faz4.sh previa` (uma folha), corrigir tudo de uma vez; `./faz4.sh confere` tem de dar "NINGUEM ATRAVESSA" e nenhum defeito de pe.
6. Mandar 4 imagens paradas, depois um teste de 10 s, e esperar o ok do dono em cada um.
7. `./faz4.sh final` em segundo plano, conferir a folha do video e enviar o arquivo. Postar so com "sim".

| Pedido | Ler |
|---|---|
| Episodio, cena ou previa do Mundo do Teo (bonecos quadrados) | **motor principal:** `arkidia-3d-engine/mundos3d/m2/LEIA.md`, mais `prod/HISTORIA.md` e a parte "Voz oficial" de `prod/MANUAL.md` |
| O dono pedir o motor ANTIGO, ou corrigir episodio antigo | `arkidia-3d-engine/mundos3d/prod/MANUAL.md` |
| Mudar o motor (so se o usuario pedir) | `arkidia-3d-engine/memoria/ARKIDIA_WORLDS_3D_REGRAS.md` e `ARKIDIA_WORLDS_3D_MEMORY.md` |
| Hipotiverso, outros YouTube longos, Shorts 3D, 2D | nao estao aqui: ramo `claude/experimento-hibrido-25d` |

Video curto sem dizer o estilo: perguntar.

**Restaurar o motor numa sessao nova:** `bash arkidia-3d-engine/mundos3d/prod/instalar.sh`, depois `testa35.py`, `testa38.py` e `confere_lib.sh` em `prod/`.

**Conversa nova, so com o roteiro:** usar a skill `mundo-do-teo`; o motor se instala sozinho e o `m2/LEIA.md` diz o que ja existe. Nao recriar o que esta la. Precisa do conector Lovable ligado para a voz; se faltar, avisar.
**Economia (pedido do dono):** montar o episodio inteiro de uma vez, uma folha so, corrigir so plano com defeito, nao refazer o aprovado, nao ficar olhando o desenho andar.
**Ao terminar:** melhoria aprovada e testada fica no ramo da sessao; oferecer passar para a `main`, que e de onde as conversas novas comecam.

**Historia (ordem do dono, 28/12/2026):** qualidade grafica sozinha nao aprova. Todo episodio segue `prod/HISTORIA.md`: historia de verdade, nunca lista de demonstracoes de uma regra absurda. Tres aprovacoes: 8 s, 50 s e completo, com minimo 8,5 na narrativa E na execucao.

**Serie (ordem do dono, 29/12/2026):** cada episodio tem mundo novo, sem repetir monstro; Teo narra em 1a pessoa e mantem bone verde e oculos em qualquer transformacao; o prefeito e fixo e se transforma junto. Lista completa: "REGRAS DA SERIE" em `prod/HISTORIA.md`.

**Edicao (ordem do dono, 29/12/2026):** corte a cada 1,5 s com som, camera diferente a cada corte, nenhum personagem atravessando outro, nada voando na frente dos quadros. Lista completa: "REGRAS FIXAS" em `m2/LEIA.md`.

**Sempre**
- Nada pago, sem cartao, sem gastar creditos. Nunca publicar sem aprovacao. Nunca copiar personagem, roteiro ou identidade de outro canal.
- Narracao: sempre pelo Lovable, sempre a mesma voz (`prod/MANUAL.md`, "Voz oficial"). Nao perguntar de novo.
- Nao mexer em episodio finalizado nem no motor aprovado. Nao trocar a voz.
- Repositorio PUBLICO: nada de narracao, roteiro ou video inedito, captura do usuario, chave ou dado pessoal. Tudo do episodio fica em `.trab/`.
- Dizer so o que foi medido; separar de estimativa; avisar o que nao foi visto em movimento nem ouvido.
- Gravar no ramo que a sessao mandar; nunca reescrever historico nem apagar ramos. Versao estavel anterior: `claude/backup-teo-estavel-20261228`.
- Poucos passos: juntar comandos, saida de ate 15 linhas, nada de log ou JSON inteiro na conversa.
