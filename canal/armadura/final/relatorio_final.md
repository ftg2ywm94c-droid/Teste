# Armadura: final 1080x1920 (para pente fino; NÃO POSTAR sem ok do Bruno)

## ffprobe
```
codec_type=video  width=1080  height=1920  r_frame_rate=30/1
codec_type=audio
duration=32.500000
```

- Render: Blender 5.2.6 LTS Cycles, 720x1280, 11 amostras + denoise, ampliado para 1080x1920 (Lanczos). Render por cena: as 6 cenas prontas (E1, S1, S2, E2a, E2b, X), 975 quadros, nenhum faltando.
- Câmera numérica: PASSOU nos 4 mundos (testes/anim/camera_E1.md, camera_S.md, camera_E2.md, camera_X.md).
- Contato (check_contact) e corpo (check_corpo): PASSOU em todos os trechos (testes/anim/check_*.md).
- Brilho (pixel × 0,5, canal máx < 0,06): pior quase-preto 10,6 % (27,5 s, sombra dentro da fresta da axila). Abaixo de 11 %, mas é o ponto mais perto do limite.
- Som: −14,3 LUFS no arquivo final, voz Mark sem aceleração; 13 efeitos, nenhum repetido, pico de cada um no quadro da ação (som/loudness.md).
- Legendas: 64 blocos de 1–2 palavras, faixa inferior.

## Thumbs (render limpo, sem legenda)
| arquivo | tempo | beat |
|---|---|---|
| thumb-1.png | 2,45 s | abertura: a espada acerta o peitoral |
| thumb-2.png | 14,45 s | clímax interno: a placa afunda e o acolchoado comprime sobre as costelas |
| thumb-3.png | 30,45 s | fechamento: a ponta encosta na malha da axila em corte |

2 dos 3 são do interior. Folha de 120 px: thumbs_120px.png. Folha segundo a segundo: contact_sheet.jpg.

## Desvios do storyboard
- A entrada e a saída dos cortes são fusões, sem corte seco.
- Deslocamentos de câmera menores que os do storyboard (para passar no teste de velocidade sem atravessar nada).
- A malha sob o espaldar é textura (anéis de verdade não cabiam sem atravessar o gambeson com o braço levantado).
- A mão entra pelo eixo do antebraço; a ponta espera em frente à fresta enquanto o braço sobe.
