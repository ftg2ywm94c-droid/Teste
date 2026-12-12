# V24 "The Milkman's Watch" (canal You decide 3D, inglês; "fictional story · real events"): registro e limitações

## Entrega
- `v2/ep24/out/24_relogio_1080x1920.mp4` (não vai para o git): 69,0 s, 2070 quadros, render nativo 1080x1920 (Remotion + three.js, composição `RelogioShort`), 30 fps.
- Narração: `narracao/24_vozes/N1.mp3` = `narracao/24_narracao.mp3` (ElevenLabs eleven_v3, en, voz do canal, sem mudar a velocidade). 68,36 s.
- Fatos e fontes: `roteiros/24_relogio_do_leiteiro.md` (Valley Falls 12/08/1853, 14 mortos, relógio emprestado do leiteiro, primeiro acidente de trem fotografado; 18/11/1883, hora padrão das ferrovias, "dia dos dois meios-dias"). Ficção: gestos, cenas, rostos e o que o condutor pensa.
- Efeitos: 14 SFX ElevenLabs (`assets/sfx_ia/gerar_24.py`, créditos em CREDITOS.md).

## Pente fino §13 antes do render (prévia meia resolução, 1 quadro a cada 10, 2026-12-01)
- 0–4 s: a câmera estava dentro do corpo do condutor (pernas enchendo a tela). Recuada para 2,4 m: os dois inteiros e o relógio.
- 9–20 s: a mira da spline (por ângulo) perdia o assunto quando a câmera andava perto dele: o relógio A saía do quadro (11,7–13,0 s), céu vazio (13,7–14,3 s), paisagem sem assunto (15–17 s). Novo `AIM24` em `f24.ts` (aplicado em `story.ts`): a mira trava no assunto de cada trecho e passa de um ao outro com o assunto andando (§11). Conferido em simulação numérica (o assunto fica no centro) e em quadros.
- 15,3 s: a câmera passava rente ao farol da locomotiva; agora passa por cima dela.
- 24,7 s: a câmera atravessava a lenha do tênder; agora sobe pelo lado da cabine.
- 25–40 s: contorno preto desenhado por cima da fumaça ("fantasmas" brancos de árvores e do outro trem). Fumaça e faíscas numa camada própria (`SMOKE`) desenhada depois do contorno, com teste de profundidade (`ink.ts`).
- 37–39 s (sépia): a câmera ia de encontro à câmera de fole do fotógrafo (retângulo preto). Agora ele fica à esquerda, a foto do desastre à direita, e a câmera passa por cima dele.
- 52–55 s: a câmera atravessava o chefe, a escada e a parede da estação C. Agora desce e sobe por fora; o relógio C fica centrado no segundo meio-dia.
- Versões anteriores dos arquivos: `git log` (commits "V24 pente fino").

## QC e pente fino final (2026-12-01)
- `qc_report_24.json`: aprovado em todas as checagens. 69,0 s, 2070 quadros, h264 1080x1920 30 fps, AAC 48 kHz, −14,4 LUFS, pico −1,8 dBTP, narração alinhada (atraso 0 ms, correlação 0,936), sem preto, sem congelamento.
- Pente fino §13 no MP4 final (207 quadros, 1 a cada 10, 9 folhas): as correções do pente fino da prévia conferem; nenhum defeito novo. Um poste passa rente à câmera em 65,3 s (meio segundo, primeiro plano).
- Capa: quadro 690 (23,0 s, condutor com o relógio emprestado). O título "A BORROWED WATCH" encostava nas bordas e foi reduzido de 100 para 88 px.

## Limitações conhecidas
- 13,3–13,9 s e 16,9–17,7 s: viradas rápidas de câmera (relógio → chaminé; ultrapassa o trem e vira para a estação B). São movimentos contínuos, sem corte.
- 39,0 s: a parte de cima da câmera do fotógrafo aparece no canto de baixo por alguns quadros.
- 47,0 s: meio segundo de plataforma sem personagem, na subida para a estação C.
- Atravessamentos que o pente fino final não pegou (miniaturas pequenas demais, e não havia checagem de contato), apontados pelo usuário: 49–50 s, os paus da escada atravessam o chefe em pé no telhado da estação C; 64–66 s, a alça do carrinho de leite atravessa o leiteiro; 64,3 s, a biela da locomotiva passa pelo homem de cartola. O usuário pediu para não refazer. Regra nova em ESTILO §13 (itens 3 a 5).
- Personagens são cartões 2D (estilo do canal); a fumaça é de sprites.
