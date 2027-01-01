# Arrepio: final 1080x1920 (para pente fino; NÃO POSTAR sem ok do Bruno)

## ffprobe
```
codec_type=video  width=1080  height=1920  r_frame_rate=30/1
codec_type=audio
duration=36.000000
```

- Render: Blender 5.2.6 LTS Cycles, 720x1280, 11 amostras + denoise, ampliado para 1080x1920 (Lanczos). Render por cena: A, B1, B2 e B3 prontas.
- Cena A refeita com pano simulado nas mangas e hesitação da mão (Seção 16): atraso da manga 2 quadros, hesitação 1,35–1,62 s (0,30 s) — testes/movimento_A.md. check_corpo 35/35, check_contact PASSOU, pano × corpo PASSOU (testes/check_A_pano.md, testes/pano_corpo_A.md).
- Contato e câmera das cenas B/C: testes/anim/check_BC_84_1080.md, camera_BC.md.
- Brilho: pior quase-preto 0,65 % (4,70 s), média 0,00 %, quadro mais escuro média 151/255. Abaixo de 11 %.
- Som: −13,9 LUFS integrado, voz Mark sem aceleração, sem música, efeitos abaixo da voz.

## Thumbs (render limpo, sem legenda)
| arquivo | tempo | beat |
|---|---|---|
| thumb-1.png | 22,80 s | clímax interno: músculo encurtado puxando o folículo, fio quase vertical, bolinha formada |
| thumb-2.png | 32,80 s | fechamento: onda de folículos contraídos com bolinhas |
| thumb-3.png | 4,40 s | abertura: pelo levantado com a bolinha na base (externo) |

2 interiores + 1 externo. Folha de 120 px: thumbs_120px.png (músculo e fio se identificam nas três).
Folha segundo a segundo: contact_sheet_final.jpg.
