# V27 "Vire à direita" (canal E se?, português; "história de ficção"): registro e limitações

## Entrega
- `v2/ep27/out/27_gps_1080x1920.mp4` (não vai para o git): 59,0 s, 1770 quadros, render nativo 1080x1920 (Remotion + three.js, composição `GpsShort`), 30 fps.
- Narração: `narracao/27_narracao.mp3` (Luciano, ElevenLabs eleven_v3, pt, sem mudar a velocidade). Aprovada pelo usuário ("Pode dar sequência").
- História de ficção, sem fato real. O GPS é genérico (sem marca), assim como o carro e a estrada.
- Efeitos: 12 SFX ElevenLabs (`assets/sfx_ia/gerar_27.py`, créditos em CREDITOS.md).
- Mundo: `teste_xavier/src/videos/gps/`. A câmera é uma só do quadro 0 ao fim (`f27.ts`, chaves no referencial do carro até 30 s e no da parada depois). O loop fecha na tela do GPS.
- Visual §14 (modelo para os próximos): carro modelado no Blender (`blender/carro27.py` → `public/gps/carro27.glb`), materiais PBR com HDRI, texturas de foto e vegetação por impostores (`blender/impostor27.py`). Só o personagem continua desenhado.

## Créditos de cenário (Poly Haven, CC0)
- Texturas: asphalt_02, rocky_trail, aerial_grass_rock, forrest_ground_01, brown_mud_leaves_01.
- HDRIs: narrow_moonlit_road, qwantani_night_puresky.
- Modelos (renderizados como impostores): grass_medium_01, grass_medium_02, fern_02, shrub_01, shrub_03, dead_tree_trunk, island_tree_02, tree_small_02, fir_tree_01, boulder_01.

## QC e pente fino final (2026-12-03)
- `qc_report_27.json`: aprovado em todas as checagens. 59,0 s, 1770 quadros, h264 1080x1920 30 fps, AAC 48 kHz, −13,9 LUFS, pico −1,5 dBTP, narração alinhada (atraso 0 ms, correlação 0,934), sem preto, sem congelamento.
- Pente fino §13 nos lotes brutos, conforme ficavam prontos, e de novo no MP4 final: 177 quadros (1 a cada 10) em 10 folhas.
- Simulação da câmera: giro máximo de 4°/quadro e nenhuma câmera dentro da carroceria.
- Achados do pente fino, já corrigidos e re-renderizados (detalhes no CHANGELOG v0.42):
  - o carro estava sem colunas;
  - a nuca aparecia em close;
  - aos 18,6 s, a câmera passava rente ao painel;
  - a revelação da estradinha (28–30 s) ficava escura.
- Capa: quadro do próprio vídeo (a tela "VIRE AGORA", sem sinal), com "VIRE AGORA / ONDE NÃO TEM RUA / VOCÊ VIRARIA?".

## Limitações conhecidas
- A estradinha de terra (28–30 s e 43–46 s) é legível, mas ainda é o trecho mais fraco: a terra batida se confunde com o cascalho do acostamento, e as árvores dos lados deixam sombras chapadas (impostores).
- Os bancos e o painel são primitivas com material liso: nas passagens por dentro do carro (8,3–8,9 s, 22,3 s, 40,4 s, 57,2 s), os encostos aparecem como blocos azul-escuros por alguns quadros.
- Aos 18,1 s a câmera passa rente ao retrovisor externo (3 a 4 quadros) e aos 22,1 s rente ao teto.
- Visto por trás e de longe (39–40 s, 57 s), o personagem mostra só a nuca na contraluz e as orelhas.
- O ambiente da nuvem reiniciou duas vezes durante o render, que foi retomado por lotes. Os quadros antigos estão em `v2/ep27/frames_v1/` (fora do git).
