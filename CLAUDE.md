# MUNDO DO TEO (WORLDS 3D), em `arkidia-3d-engine/mundos3d/`

O dono fala portugues, trabalha so pelo celular e quer respostas curtas, sem termos tecnicos.
Esta regra vale so para pedidos do Mundo do Teo. O plugin do Roblox (`skills/`, `evals/`, `assets/`, `README.md`) e outro projeto: nao mexer nele por causa do Teo.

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
