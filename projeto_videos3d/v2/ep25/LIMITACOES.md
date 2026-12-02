# V25 "O alarme dos 5 mísseis" (canal E se?, português; "história de ficção · fatos reais"): registro e limitações

## Entrega
- `v2/ep25/out/25_petrov_1080x1920.mp4` (não vai para o git): 61,5 s, 1845 quadros, render nativo 1080x1920 (Remotion + three.js, composição `PetrovShort`), 30 fps.
- Narração: `narracao/25_narracao.mp3` (N2, ElevenLabs eleven_v3, pt, voz Luciano, sem mudar a velocidade), 56,8 s. Aprovada pelo usuário.
- Fatos e fontes: `roteiros/25_petrov.md`. Ficção: rosto, sala desenhada, gestos e o "você".
- Efeitos: 12 SFX ElevenLabs (`assets/sfx_ia/gerar_25.py`, créditos em CREDITOS.md).
- Texturas da Terra: Solar System Scope (CC BY 4.0, dados NASA), convertidas para o traço toon por `tools/terra_toon25.py`. O crédito vai nas descrições.

## QC e pente fino final (2026-12-02)
- `qc_report_25.json`: aprovado em todas as checagens. 61,5 s, 1845 quadros, h264 1080x1920 30 fps, AAC 48 kHz, −14,4 LUFS, pico −1,0 dBTP, narração alinhada (atraso 0 ms, correlação 0,947), sem preto, sem congelamento.
- Pente fino §13 no MP4 final: 185 quadros (1 a cada 10) em 19 folhas de 360x640, mais uma folha densa (1 a cada 2) nos quadros 282–301 e 834–853.
- Contato e atravessamento: o oficial fica atrás da mesa e as mãos param no tampo; o fone fica na beira da cabeça; o chefe e o oficial ficam atrás da mesa, sem atravessá-la.
- Capa: quadro 720 (24,0 s, oficial com o relógio depois da meia-noite), com "5 MÍSSEIS / VOCÊ LIGARIA? / 1983".

## v2 (2026-12-02, pedido do usuário: "quanto mais caprichado, melhor")
- As duas viradas rápidas da v1 mostravam só chão ou parede por 3 a 5 quadros: 9,6–9,8 s (quadros 288–290, a mira passava pelo operador 2, logo abaixo da câmera) e 28,0–28,4 s (quadros 840–846, rosto → radar em 0,3 s).
- Correção em `f25.ts` (AIM25 e um ponto a mais na câmera em 27,8 s): aos 9,6 s a mira vai do oficial ao operador 1, do outro lado da sala, e daí para a tela (passam o radar, o corrimão e os consoles). Aos 28 s a mira desliza do rosto até o radar por uma curva que passa na luminária da mesa, e a câmera recua um pouco.
- Só mudaram os quadros 266–313 e 712–893 (comparação numérica da câmera v1 × v2, quadro a quadro). Foram renderizados de novo e conferidos 1 a cada 2. O resto do vídeo é idêntico à v1 (diferença média de pixel ≤ 0,3, só da compressão).
- QC aprovado de novo (−14,4 LUFS, narração alinhada, correlação 0,947). Pente fino: as 19 folhas de 360x640 refeitas; as dos trechos novos foram conferidas.
- v1 recuperável: `out/25_petrov_1080x1920_v1.mp4` (local, fora do git), `frames/_v1/` (parte dos quadros antigos) e o `f25.ts` anterior no git (commit 02246f8).

## Limitações conhecidas
- 43,0–43,45 s e 45,75–46,2 s: a passagem do bunker para a órbita e de volta é uma fusão de dois planos através da tela do mapa, não uma câmera única.
- A Terra vista da órbita é uma ilustração (textura NASA no traço toon), sem escala real de distância. O brilho no topo das nuvens é um sprite.
- Personagens são cartões 2D (estilo do canal).

## Lição (render)
- Três vezes um comentário `//` posto no meio da linha apagou o código depois dele: a Terra e o brilho sumiram da cena, e a atualização da lente da câmera parou de rodar. O lote L1 foi refeito. Os arquivos foram varridos atrás desse padrão; comentário agora vai sempre na própria linha.
