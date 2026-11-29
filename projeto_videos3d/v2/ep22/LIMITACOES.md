# V22 "O Exército Fantasma" (história real) — registro e limitações

## Entrega (2026-11-29)
- `v2/ep22/out/22_exercito_fantasma_1080x1920.mp4` (não vai para o git): 73,0 s, 2190 quadros, **render nativo 1080x1920** (Remotion + three.js, composição `FantasmaShort`), 30 fps, H.264 + AAC.
- QC 15/15 (`qc_report_22.json`): −14,2 LUFS integrado. Nenhum corte detectado dentro do vídeo (`scene>0,3`); a câmera é uma só (ESTILO §10).
- Capa: `thumbnails/22_exercito_fantasma_capa.jpg`, quadro 960 (32,0 s) do próprio vídeo + Poppins (`v2/ep22/capa.py 960`).
- Narração: `narracao/22_vozes/N2.mp3` (ElevenLabs eleven_v3, pt, sem mudar a velocidade). Versão 1 guardada (`N1.mp3`).

## Correções feitas depois do 1º render
- 35 s: a câmera atravessava a cabeça de um soldado e o tanque levantado. Nova chave em 36,2 s: recua e sobe por cima.
- 42–47 s: a câmera atravessava as paredes da barraca de rádio (tela só de lona). A barraca ganhou porta real na frente (entrada) e na lateral esquerda (saída, entre dois tanques da fileira). A saída pelo fundo foi testada e descartada: o tanque da fileira em x 42 tapava a tela.
- Quadros antigos dos lotes 3 e 4 guardados em `v2/ep22/frames/_antigos/` (recuperáveis).

## Limitações conhecidas
- 10,0–10,4 s: a câmera passa colada no cavalete do esboço, que cobre a tela por ~6 quadros (fica como passagem que revela o desenho).
- 45,4–45,9 s: o giro dentro da barraca para a porta lateral é rápido (~90° em 0,7 s).
- 52–58 s: o trecho do rio ("os alemães olharam pra lá") mostra só água, árvores e o brilho dos binóculos; é o trecho mais vazio do vídeo.
- O soldado do caminhão de som aparece pequeno.
- Loop: a pose da câmera do último quadro é a do quadro 0; a diferença média é 9,8/255 (água animada e leve tom de cor), contra 0,2 entre quadros vizinhos.
- Mistura: o "pior" ponto medido (54,2 s, "Os") é falso alarme. O Whisper marcou a palavra 0,27 s antes (confiança 0,19); a voz começa em 54,5 s. A legenda "Os" aparece 0,27 s antes da fala.

## Análise de física e câmera (pedido do usuário, 29/11/2026). Não refazer; vale para os próximos vídeos (ESTILO §11)
Conferido nos quadros (1 por segundo + recortes ampliados):
- Ponte (63–64 s): soldados com a vista de lado fixa no código (`side: true, mirror: false`), mas a câmera vê a ponte quase de frente; eles parecem andar de lado. Correção futura: `viewOf()` com a direção da marcha.
- Medalha (65–70 s): efeito solto 0,25 m na frente do cartão; com a paralaxe ela sai do peito. Correção futura: desenhar no cartão.
- Tanque levantado (28–31 s): flutua ~1 m acima das mãos; os soldados estão com as mãos na cabeça (`liftArms`), sem encostar. Correção futura: altura = topo das mãos e braços esticados para cima.
- Veteranos (65–69 s): chão na sombra (azul-violeta), personagens iluminados. Provável: o cartão não escurece com a sombra projetada.
- Câmera sem assunto: 14–15 s (grama), 24–25 s (campo vazio), 46–48 s (grama), 52–58 s (rio e árvores).
- Câmera raspando em objeto: cavalete (10 s) e parede da barraca de rádio (42 s).
- Certos: tanques com sombra do lado oposto ao sol de dia; sombras longas e do mesmo lado ao amanhecer (64–70 s); rodas do caminhão no chão; pés com sombra de contato; o operador de rádio com os pés no chão.
