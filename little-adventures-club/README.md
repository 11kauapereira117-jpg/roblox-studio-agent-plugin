# Little Adventures Club: motor de produção

| Pasta | Conteúdo |
|---|---|
| `entregas/` | Arquivos finais e textos por lote |
| `HISTORICO.md` | O que foi produzido e publicado |
| `LINKS.md` | Links oficiais do livro e da amostra |
| `AUDITORIA-LOJA.md` | Diagnóstico da loja |
| `engine/content/*.json` | Roteiro, voz, tempos e efeitos de cada vídeo |
| `engine/public/brand/` | Capa, banner e mascote oficiais |
| `engine/src/lib.tsx` | Cores, fonte, lápis, traço, confete |
| `engine/src/pages.tsx` | Páginas do livro em vetor (paradas 1, 2, 4 e 5 da amostra) |
| `engine/src/fox.tsx` | Mascote articulado: anda, pisca, acena, aponta, comemora |
| `engine/src/world.tsx` | Floresta, mesa, legendas, capa 3D, encerramento |
| `engine/src/Stills.tsx` | Modelos de imagem (feed, Pinterest, Stories) |

## Criar um vídeo novo
1. Copie um `content/*.json` e mude falas (`at` = segundo de início) e efeitos.
2. `KOKORO_DIR=<pasta do modelo> python scripts/audio.py content/<id>.json` gera narração, música, efeitos e o tempo das legendas.
3. Monte as cenas com os componentes prontos e registre em `src/Root.tsx`.
4. `npx remotion bundle --out-dir out/bundle && scripts/frames.sh <id> 1 5 10` mostra uma prévia barata em quadros.
5. `npx remotion render out/bundle <id> saida.mp4 --crf=18`

## Instalação
`cd engine && npm i`; `pip install kokoro-onnx soundfile scipy pillow`; baixe `kokoro-v1.0.onnx` e `voices-v1.0.bin` de github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0).

## Custos e licenças
Voz Kokoro (Apache 2.0, voz `af_heart`), fonte Nunito (OFL), música e efeitos sintetizados por `audio.py` (sem amostras de terceiros). Remotion é gratuito para indivíduos e equipes de até 3 pessoas.

**Este repositório é público. Nunca coloque aqui os PDFs do produto pago.**
