# Cachalote: final 1080x1920 (para pente fino; NÃO POSTAR sem ok do Bruno)

## ffprobe
```
width=1080  height=1920  r_frame_rate=30/1
duration=36.300000
```

- Render: Blender 5.2.6 LTS Cycles, 720x1280, 11 amostras + denoise, ampliado para 1080x1920 (Lanczos). Render por cena: as 7 cenas prontas (A, L, G1, G2, G3, C1, C2), 1089 quadros, nenhum faltando.
- Câmera numérica: PASSOU nos 3 mundos (testes/anim/camera_AL.md, camera_G.md, camera_C.md).
- Contato e autocolisão do personagem: ok em todos os quadros checados (testes/anim/check_*.md).
- Brilho (pixel × 0,5, canal máx < 0,06): pior quase-preto 2,8 % (24,5 s, garganta escurecendo). Abaixo de 11 %.
- Som: −14,2 LUFS no arquivo final, voz Mark sem aceleração (som/loudness.md).
- Legendas: 1–2 palavras, faixa inferior.

## Thumbs (render limpo, sem legenda)
| arquivo | tempo | beat |
|---|---|---|
| thumb-1.png | 1,70 s | abertura: a cabeça do cachalote sobe e a boca fecha sobre o nadador |
| thumb-2.png | 20,50 s | clímax interno: o corpo passando pela garganta em corte |
| thumb-3.png | 35,60 s | fechamento: a primeira câmara do estômago e a câmara do ácido |

2 dos 3 são do interior. Folha de 120 px: thumbs_120px.png (o nadador se identifica nas três). Folha segundo a segundo: contact_sheet.jpg.

## Desvios do storyboard
- A mandíbula fecha de 30° para 20° (não 30° → 0°), para a boca não atravessar o nadador.
- Deslocamentos de câmera menores que os do storyboard, para passar no teste de velocidade sem atravessar a garganta.

## Melhorias feitas por conta própria
- Corte anatômico da garganta, push-ins novos na garganta, mucosa lisa e úmida na boca, névoa, saliva, muco, bolhas e bolhas de ácido.
