# Toupeira: rascunho 540x960 (aprovação 4), com a abertura do quintal (casa americana)

## ffprobe
```
codec_type=video  width=540  height=960  r_frame_rate=30/1
codec_type=audio
duration=31.200000
```

## Conferências
- Contato (tools/check_contact.py, tolerância 0,3 mm, a cada 3 quadros): **PASSOU** nos três trechos.
  - 0 a 5 s: `contato_abertura.md`.
  - 5 a 21 s: `contato_meio.md`. A câmera passa no mínimo a 183 mm do chão.
  - 21 a 31,2 s: `contato_D.md`.
- Humano em cena: nenhum (só a toupeira), então check_corpo não se aplica.
- Câmera numérica, teste de velocidade: **PASSOU** (`camera_teste.md`).
- Brilho (quadros com legenda, a cada 3):
  - quase-preto no pior quadro: 6,55 % (1,00 s, a descida pelo gramado);
  - média de quase-preto: 0,26 %;
  - quadro mais escuro: média 53/255 (1,00 s, gramado em sombra suave, legível).
  - Tudo abaixo do limite de 11 %.
- Loudness: mix final em −14,0 LUFS, voz Mark sem aceleração (`som/loudness.md`, com a lista de efeitos e os tempos).
- Render por cena: as 8 cenas estão prontas. Re-renderizadas com o quintal: 1, 2, 3, 4, o começo da 5 e o fim da 8 (6 e 7 sem mudança).
- Abertura nova (0 a 2 s): casa e quintal vistos de fora, a câmera desce num movimento Pico de 0,00 a 2,05 s até o montinho; o movimento seguinte (Freio longo) começa em 1,45 s, sobreposição de 0,6 s.
- Folha segundo a segundo: `folha_segundos.jpg`.

Falta (só depois do ok do Bruno): o final em 720x1280 ampliado para 1080x1920 e os 3 thumbs (3,90 s, 23,14 s e 28,10 s).
