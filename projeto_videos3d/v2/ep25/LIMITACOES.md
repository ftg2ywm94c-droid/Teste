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

## Limitações conhecidas
- 9,6–9,8 s (quadros 288–290) e 28,0–28,4 s (quadros 840–846): viradas rápidas de câmera, contínuas e sem corte. Por 3 a 5 quadros só aparece chão ou parede, até a câmera chegar ao assunto seguinte (o oficial e depois o radar).
- 43,0–43,45 s e 45,75–46,2 s: a passagem do bunker para a órbita e de volta é uma fusão de dois planos através da tela do mapa, não uma câmera única.
- A Terra vista da órbita é uma ilustração (textura NASA no traço toon), sem escala real de distância. O brilho no topo das nuvens é um sprite.
- Personagens são cartões 2D (estilo do canal).

## Lição (render)
- Três vezes um comentário `//` posto no meio da linha apagou o código depois dele: a Terra e o brilho sumiram da cena, e a atualização da lente da câmera parou de rodar. O lote L1 foi refeito. Os arquivos foram varridos atrás desse padrão; comentário agora vai sempre na própria linha.
