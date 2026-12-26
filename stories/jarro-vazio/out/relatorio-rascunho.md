# O jarro vazio derrubou o rival: rascunho 540x960 (NÃO POSTAR)

HISTÓRIA DE FICÇÃO. Rascunho para o pente fino; prévia 1080x1920 só com ok do Bruno.

- Arquivo: `out/draft.mp4`, 540x960, h264 + aac, 30 fps, 45,78 s (1371 quadros)
- Voz: Luciano (FOhTvAmqIK234DPck9zT), velocidade 1.0, 120 palavras, 44,6 s (exceção de 45 s aprovada)
- Folhas: `out/sheet.jpg` (1 quadro/s) e `out/contatos-zoom.jpg` (zoom em pés, mãos e contatos)
- Render por cena: `tools/render_by_shot.sh stories/jarro-vazio draft --status` → 13 de 13 cenas prontas

## Checks
| teste | resultado |
|---|---|
| engine check (cabeça, rim, pés, câmera dos 13 beats) | PASS (pé plantado: máx. 0,00008 px) |
| check_contact (filme inteiro, passo 2) | 0 corpo×objeto, 0 corpo×corpo, 0 pés, 0 locomoção, 0 câmera |
| check_clipping | câmera 0, cabeças 0, pés 0 (folga mínima da câmera 0,22 m) |
| check_camspeed | PASS: 16 pares de picos, nenhum abaixo de 10 % (`out/camera.md`, câmera de cada beat com números) |
| loudness | −14,0 LUFS integrado, pico −1,7 dBTP; música 25 LU abaixo da voz, corta em 42,06 s (antes de "E o túnel...") |

Efeitos: 19 gerados no ElevenLabs (`sfx/lista.json`), um desenhado por beat, nenhum repetido; lista com timestamps em `out/efeitos.md`.

## Candidatos de thumbnail (extraídos em 1080x1920 junto da prévia/final)
- thumb-1 abertura ~1,0 s: Rafael diante do jarro, mão pedindo silêncio, Prefeito cochilando
- thumb-2 virada ~36,3 s: Rival caindo sentado no monte do túnel, rosto de susto, taça erguida
- thumb-3 clímax ~39,5 s: Rival preso sob o buraco, grade fechando (sombra das barras), pás largadas

## Pontos para o pente fino
- 20 s e 25 s: em duas viagens a câmera passa perto do Rafael (rosto grande na borda, sem atravessar nada)
- O sino agora só se ouve: o clímax fica no Rival preso no túnel, e a câmera viaja direto até a adega
