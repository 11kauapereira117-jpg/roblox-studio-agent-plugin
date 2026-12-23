# Auditoria da loja (feita pelos prints de celular)

A Payhip bloqueia acesso automatizado (Cloudflare), então **links, checkout e amostra grátis não foram testados**.

## Corrigir primeiro
1. **5 ou 40 atividades?** O título diz 40, mas a 2ª imagem diz "Five forest puzzles" e, na capa, "5 printable activities". Quem está prestes a pagar € 5,99 pode achar que recebe 5. Essa imagem é da amostra grátis: tire-a do produto pago e use `pin-40-activities.png` ou páginas reais do livro de 40.
2. **Asteriscos aparecendo na descrição** (`**What's included:**`, `**Please note:**`). O editor da Payhip não lê Markdown: apague os `**` e use o botão **B**. Troque os hífens pela lista com marcadores.
3. **Arquivos sem nome claro.** O comprador vê "PDF (25MB)", "PDF (6MB)"... Renomeie, se forem mesmo estes quatro: `Fox-Adventure-A4-Color.pdf`, `Fox-Adventure-A4-InkSaver.pdf`, `Fox-Adventure-USLetter-Color.pdf`, `Fox-Adventure-USLetter-InkSaver.pdf`.

## Melhorar em seguida
4. **Mostre o miolo.** Para PDF, a dúvida é "o que vem dentro?". Use 5 a 7 imagens (a Payhip aceita 9): labirinto, colorir, letras, mapa, certificado, versão econômica.
5. **Amostra grátis.** Não aparece nenhuma menção a ela nos prints do produto pago. Coloque o link https://payhip.com/b/kFgSI no começo da descrição (já incluído no texto abaixo). Na página da amostra, faça o caminho inverso: um link para o livro completo, https://payhip.com/b/kyYx6.
6. **Moeda.** O preço está em euro e o público principal é dos EUA. Avalie dólar (decisão sua; não alterei nada).

## Descrição pronta para colar (use **B** nos subtítulos)

> 🦊 Help Fox follow the clues through the forest, one page at a time!
>
> Want to try it first? Print 5 activities for free: https://payhip.com/b/kFgSI
>
> My First Fox Adventure is a printable activity book for ages 4–6, with 40 screen-free activities for home, homeschool or preschool.
>
> What's inside
> • 40 printable activities: mazes, counting, early literacy, coloring and logic puzzles
> • Adventure map
> • Forest Explorer Certificate
> • Answer keys
>
> What you'll download
> • PDF files in A4 and US Letter
> • Full-color and ink-saving versions
>
> How it works
> 1. Buy and download the PDFs
> 2. Print the pages you want, at home or at a print shop
> 3. Grab a pencil and start exploring!
>
> Please note: this is a digital product. Nothing will be shipped.

*Tradução:* Ajude a Raposa a seguir as pistas pela floresta, uma página por vez! Quer experimentar antes? Imprima 5 atividades grátis. Livro de atividades para imprimir, 4 a 6 anos, 40 atividades sem telas para casa, homeschool ou pré-escola. O que tem dentro: 40 atividades (labirintos, contagem, alfabetização inicial, colorir e lógica), mapa, certificado e gabarito. O que você baixa: PDFs em A4 e US Letter, versões colorida e econômica. Como funciona: compre e baixe; imprima as páginas que quiser; pegue um lápis e explore! Produto digital, nada será enviado pelo correio.

## Teste você mesmo (3 minutos)
- [ ] Abrir o link do produto em aba anônima no celular
- [ ] Abrir https://payhip.com/b/kFgSI em aba anônima e baixar o PDF
- [ ] Tocar em "Buy Now" e ver se cartão/PayPal aparecem (sem pagar)
