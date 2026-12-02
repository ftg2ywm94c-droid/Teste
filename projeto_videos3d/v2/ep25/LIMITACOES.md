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

## v3 (2026-12-02, pedido do usuário: "mergulho de câmera único na órbita")
- Entrada (42,05–43,22 s): a câmera do bunker anda até a tela do mapa e atravessa. A câmera da órbita é a mesma câmera, levada por uma transformação rígida (`toOrbit`). A tela vira janela para a Terra com uma cortina de cima para baixo em 0,3 s, e a troca de mundo cai no quadro 1297 sem salto.
- Saída (45,35–46,05 s): a câmera contorna o satélite num arco inclinado e entra pela lente do telescópio. A lente abre como uma íris e mostra o bunker; a câmera do bunker é a da órbita levada por `toBunker`, com escala 4. A troca cai no quadro 1382 sem salto.
- O telescópio (tubo, tampa e lente) e o feixe de luz da lente foram adicionados ao satélite (`world25.ts`). O DOF é por camada.
- A mira entre alvos agora usa slerp. Com isso caíram cinco viradas rápidas que já existiam na v1/v2 (1,8–2 s, 14,6 s, 15,2 s, 30 s e 55,2 s; até 83°/quadro), achadas numa varredura de giro quadro a quadro. O pico restante é de cerca de 7,8°/quadro aos 14,45 s.
- Swishes do som foram para 2,0 / 9,6 / 14,9 / 27,9 / 42,05 / 46,0 / 55,2 s (`audio.py`).
- QC aprovado (`qc_report_25.json`, 1845 quadros, 61,5 s). Pente fino §13 no MP4 final: 1 a cada 10 em 16 folhas de 360x640 e 1 a cada 1 nos quadros 1260–1307 e 1350–1397. Capa: quadro 720.
- v2 recuperável: `out/25_petrov_1080x1920_v2.mp4` e `frames/_v2/`.

## Limitações conhecidas
- Por volta de 45,2–45,5 s (quadros 1356–1365), dentro do círculo da lente, aparece no canto inferior direito a cabeça de um oficial do bunker cortada em diagonal, durante cerca de 10 quadros. É o plano de corte da janela da lente; é pequeno e some quando a íris abre.
- Ainda há viradas de até cerca de 7,8°/quadro (14,45 s), acima do limite de 5,5° da §13 para cenas de ação.
- A Terra vista da órbita é uma ilustração (textura NASA no traço toon), sem escala real de distância. O brilho no topo das nuvens é um sprite.
- Personagens são cartões 2D (estilo do canal).

## Lição (render)
- Três vezes um comentário `//` posto no meio da linha apagou o código depois dele: a Terra e o brilho sumiram da cena, e a atualização da lente da câmera parou de rodar. O lote L1 foi refeito. Os arquivos foram varridos atrás desse padrão; comentário agora vai sempre na própria linha.
