# V26 "O 13º andar" (canal E se?, português; "história de ficção"): registro e limitações

## Entrega
- `v2/ep26/out/26_elevador_13_1080x1920.mp4` (não vai para o git): 61,0 s, 1830 quadros, render nativo 1080x1920 (Remotion + three.js, composição `ElevadorShort`), 30 fps.
- Narração: `narracao/26_narracao.mp3` (N1, ElevenLabs eleven_v3, pt, sem mudar a velocidade). Aprovada pelo usuário ("Pode dar sequência").
- História de ficção. Não há fato histórico no roteiro (o painel sem 13º andar é um costume real de prédios, e o vídeo só o usa como cenário).
- Efeitos: 13 SFX ElevenLabs (`assets/sfx_ia/gerar_26.py`, créditos em CREDITOS.md).
- Mundo: `teste_xavier/src/videos/elevador/` (cabine que se move, poço, corredor do 13º, hall do 18º). A câmera é uma só do quadro 0 ao fim (`f26.ts`, chaves em coordenadas da cabine). O loop fecha na porta do 13º.

## QC e pente fino final (2026-12-02)
- `qc_report_26.json`: aprovado em todas as checagens. 61,0 s, 1830 quadros, h264 1080x1920 30 fps, AAC 48 kHz, −14,3 LUFS, pico −1,7 dBTP, narração alinhada (atraso 0 ms, correlação 0,957), sem preto, sem congelamento.
- Pente fino §13 no MP4 final: 183 quadros (1 a cada 10) em 16 folhas de 360x640. Mais uma folha densa (1 a cada 2) nos quadros 756–801 (corredor → cabine) e 1164–1209 (botão T → porta → visor de fora).
- Simulação da câmera antes do render: nenhum quadro fora dos espaços válidos. Giro máximo de 4,8°/quadro (2,1–2,7 s, 25,5 s e 48,3 s, todos em ação). O personagem em quadro nunca fica a menos de cerca de 0,95 m da câmera.
- Capa: quadro 1260 (42 s, você na cabine com a porta fechando), com "13º ANDAR / NÃO EXISTE / VOCÊ SAIRIA?".

## Limitações conhecidas
- Na descida (8–11 s) a câmera fica atrás do ombro: a cabeça aparece cortada na borda esquerda, de propósito, com o visor à direita.
- Aos 12 s e aos 14,3 s (quadros ~360 e ~430) a cabeça passa grande perto da lente por 3 a 5 quadros, quando a câmera desliza entre você e o painel.
- Aos 25,6 s (quadros 768–770) a virada do corredor mostra parede escura por 2 a 3 quadros, entre a porta lateral e o quadro.
- Aos 39,2–39,6 s (quadros 1176–1188) a câmera passa rente à borda da porta da cabine, saindo para ver o visor de fora.
- No loop, o visor de fora pisca a seta "▼" nos últimos quadros e o quadro 0 mostra só "13": diferença pequena no corte.
- O Whisper ouviu "com o lu" por volta de 24,4 s. A legenda segue o roteiro ("com luz saindo por baixo").
